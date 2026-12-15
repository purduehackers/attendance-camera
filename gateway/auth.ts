import { AsyncLocalStorage } from "node:async_hooks";
import { createHash, createHmac } from "node:crypto";
import { Database } from "bun:sqlite";
import { betterAuth, type BetterAuthOptions } from "better-auth";
import { getMigrations } from "better-auth/db/migration";
import { genericOAuth } from "better-auth/plugins/generic-oauth";
import { decodeJwt } from "jose";

export function required(key: string, min = 1) {
  const value = process.env[key];
  if (!value || value.length < min) throw Error("Missing or invalid " + key);
  return value;
}

export const origin = required("PUBLIC_ORIGIN");
const production = origin === "https://attendance.purduehackers.com";
const local = /^http:\/\/127\.0\.0\.1:\d+$/;
if (!production && !local.test(origin)) throw Error("Unexpected public origin");
const ph = "https://id.purduehackers.com/api/auth";
const issuer = process.env.PH_ID_ISSUER ?? ph;
if (issuer !== ph && (production || !local.test(issuer))) throw Error("Unexpected issuer");
const secret = required("BETTER_AUTH_SECRET", 32);
const clientId = required("PH_ID_CLIENT_ID");
const provider = "purduehackers";
const callback = "/api/auth/callback/" + provider;
const db = new Database(required("ATTENDANCE_AUTH_DB"), { create: true });
db.exec("PRAGMA journal_mode=WAL; PRAGMA foreign_keys=ON; PRAGMA busy_timeout=3000");
type Grant = { expires?: number; denied?: boolean };
const grant = new AsyncLocalStorage<Grant>();

const options = {
  baseURL: origin,
  secret,
  database: db,
  telemetry: { enabled: false },
  logger: { disabled: true },
  trustedOrigins: [origin],
  advanced: {
    cookiePrefix: "attendance",
    useSecureCookies: production,
    ipAddress: { disableIpTracking: true },
  },
  session: { expiresIn: 3600, disableSessionRefresh: true, cookieCache: { enabled: false } },
  account: { accountLinking: { enabled: false }, updateAccountOnSignIn: false },
  databaseHooks: {
    account: {
      create: {
        before: async (account) => ({
          data: { ...account, accessToken: null, refreshToken: null, idToken: null },
        }),
      },
    },
    session: {
      create: {
        before: async (session) => {
          const end = grant.getStore()?.expires;
          if (!end || end <= Date.now()) return false as const;
          return {
            data: {
              ...session,
              userAgent: null,
              ipAddress: null,
              expiresAt: new Date(Math.min(end, session.expiresAt.getTime())),
            },
          };
        },
      },
    },
  },
  plugins: [
    genericOAuth({
      config: [
        {
          providerId: provider,
          clientId,
          clientSecret: required("PH_ID_CLIENT_SECRET"),
          discoveryUrl: issuer + "/.well-known/openid-configuration",
          scopes: ["openid", "profile", "roles"],
          pkce: true,
          authentication: "basic",
          requireIdTokenVerification: true,
          disableProviderLogout: true,
          // Better Auth verifies the discovery JWKS, audience and per-login nonce
          // before invoking this callback. Never accept an unsigned userinfo role.
          async getUserInfo(tokens) {
            const flow = grant.getStore();
            if (!flow || !tokens.idToken || !tokens.accessToken) return null;
            const p = decodeJwt(tokens.idToken);
            if (
              p.iss !== issuer ||
              !p.sub ||
              !p.nonce ||
              !p.exp ||
              p.exp * 1000 <= Date.now() ||
              (p.azp !== undefined && p.azp !== clientId) ||
              (Array.isArray(p.aud) && p.aud.length > 1 && p.azp !== clientId)
            )
              return null;
            if (p.at_hash !== undefined) {
              const hash = createHash("sha512").update(tokens.accessToken).digest().subarray(0, 32);
              if (p.at_hash !== hash.toString("base64url")) return null;
            }
            if (
              !Array.isArray(p.roles) ||
              !p.roles.some((role) => role === "organizer" || role === "admin")
            ) {
              flow.denied = true;
              return null;
            }
            flow.expires = p.exp * 1000;
            // Our registered scopes do not include email. Give the local adapter
            // a stable, non-contactable key without asking PH ID for profile data.
            const id = createHmac("sha256", secret).update(p.sub).digest("hex");
            return {
              id,
              sub: id,
              name: "Organizer",
              email: id + "@attendance.invalid",
              emailVerified: true,
            };
          },
        },
      ],
    }),
  ],
} satisfies BetterAuthOptions;

await (await getMigrations(options)).runMigrations();
// The SQLite adapter stores ISO-8601 text. Keep old PKCE challenges and
// sessions from accumulating even when nobody revisits an expired login.
function prune() {
  const now = new Date().toISOString();
  db.run("DELETE FROM verification WHERE expiresAt <= ?", [now]);
  db.run("DELETE FROM session WHERE expiresAt <= ?", [now]);
}
prune();
setInterval(prune, 15 * 60_000);
const auth = betterAuth(options);
export const session = (headers: Headers) => auth.api.getSession({ headers });

export function redirect(path: string, from?: Response) {
  const headers = new Headers({ location: path });
  for (const cookie of from?.headers.getSetCookie() ?? []) headers.append("set-cookie", cookie);
  return new Response(null, { status: 303, headers });
}

let windowStart = 0,
  attempts = 0;
export async function login(req: Request, url: URL) {
  const headers = new Headers();
  headers.set("cookie", req.headers.get("cookie") ?? "");
  try {
    if (url.pathname === "/api/auth/login" && req.method === "GET") {
      if (Date.now() - windowStart >= 60_000) {
        windowStart = Date.now();
        attempts = 0;
      }
      if (++attempts > 60) return new Response(null, { status: 429 });
      const result = await auth.api.signInSocial({
        headers,
        asResponse: true,
        body: {
          provider,
          callbackURL: url.searchParams.get("next") === "live" ? "/live" : "/",
          errorCallbackURL: "/login?reason=failed",
          disableRedirect: true,
        },
      });
      const target = new URL((await result.json()).url);
      if (target.origin !== new URL(issuer).origin) throw Error("Wrong provider");
      return redirect(target.href, result);
    }
    if (url.pathname === callback && req.method === "GET") {
      const query = url.searchParams;
      if (
        !query.get("code") ||
        !query.get("state") ||
        (query.has("iss") && query.get("iss") !== issuer)
      )
        return redirect("/login?reason=failed");
      const scope: Grant = {};
      const result = await grant.run(scope, () =>
        auth.handler(new Request(origin + callback + url.search, { headers })),
      );
      if (scope.denied) return redirect("/login?reason=forbidden", result);
      const target = new URL(result.headers.get("location") ?? "/login", origin);
      if (!scope.expires || target.origin !== origin || !["/", "/live"].includes(target.pathname))
        return redirect("/login?reason=failed", result);
      return redirect(target.pathname, result);
    }
    if (url.pathname === "/api/auth/logout" && req.method === "POST") {
      headers.set("origin", origin);
      return redirect("/login", await auth.api.signOut({ headers, asResponse: true }));
    }
    return new Response(null, { status: 404 });
  } catch {
    return redirect(url.pathname === callback ? "/login?reason=failed" : "/login?reason=unavailable");
  }
}
