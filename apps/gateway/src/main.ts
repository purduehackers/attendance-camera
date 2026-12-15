import type { ServerWebSocket } from "bun";
import { join } from "node:path";
import { login, origin, redirect, session } from "./auth";
import { proxy, worker } from "./worker";
import { serveMetrics, stream } from "./metrics";

const built = join(import.meta.dir, "../../dashboard/built");
const websocketOrigin = origin.replace(/^http/, "ws");
const pages = new Map([
  ["/", "index.html"],
  ["/live", "live/index.html"],
  ["/live/", "live/index.html"],
]);
const assets = /^\/_astro\/[A-Za-z0-9_.-]+\.(js|css|woff2|svg|png)$/;
const viewers = new Set<ServerWebSocket<{ cookie: string; expires: number }>>();
let streaming = false;

function expire(ws: ServerWebSocket<{ cookie: string; expires: number }>) {
  if (!viewers.delete(ws)) return;
  ws.sendText("expired");
  ws.close(1008);
}

// One demand-driven long poll regardless of viewer count. Never queue a
// history of frames for a stalled tab or mix boxes with a different JPEG.
async function pump() {
  if (streaming) return;
  streaming = true;
  let last = 0;
  try {
    while (viewers.size) {
      try {
        const frame = await worker("/internal/frame?wait=1&after=" + last);
        if (frame.status === 204) continue;
        if (!frame.ok || Number(frame.headers.get("content-length")) > 1048576) {
          if (frame.status !== 503) stream.disconnects++;
          await frame.body?.cancel();
          await Bun.sleep(250);
          continue;
        }
        const packet = new Uint8Array(await frame.arrayBuffer());
        const end = packet.indexOf(10);
        if (
          end < 1 ||
          end > 16384 ||
          packet.length > 1048576 ||
          packet[end + 1] !== 255 ||
          packet[end + 2] !== 216 ||
          packet.at(-2) !== 255 ||
          packet.at(-1) !== 217
        )
          throw Error("Invalid frame");
        const meta = JSON.parse(new TextDecoder().decode(packet.subarray(0, end)));
        if (!Number.isSafeInteger(meta.sequence) || !Number.isSafeInteger(meta.captured))
          throw Error("Invalid timing");
        last = meta.sequence;
        if (Math.abs(Date.now() - meta.captured) > 2000) continue;
        let published = false;
        for (const ws of viewers) {
          if (ws.data.expires <= Date.now()) {
            expire(ws);
            continue;
          }
          if (ws.getBufferedAmount() === 0 && ws.sendBinary(packet) !== 0) published = true;
        }
        if (published) {
          stream.frames++;
          stream.bytes += packet.length;
        }
      } catch {
        stream.disconnects++;
        await Bun.sleep(400);
      }
    }
  } finally {
    streaming = false;
  }
}

async function checkViewers() {
  for (const ws of viewers) {
    const current = await session(new Headers({ cookie: ws.data.cookie })).catch(() => null);
    if (!current || ws.data.expires <= Date.now()) expire(ws);
  }
}
setInterval(checkViewers, 3000);

function secure(response: Response) {
  response.headers.set("cache-control", "no-store");
  response.headers.set("x-content-type-options", "nosniff");
  response.headers.set("referrer-policy", "same-origin");
  response.headers.set(
    "content-security-policy",
    `default-src 'self'; connect-src 'self' ${websocketOrigin}; script-src 'self'; style-src 'self'; style-src-attr 'unsafe-inline'; img-src 'self' blob:; frame-ancestors 'none'; base-uri 'none'; object-src 'none'; form-action 'self'`,
  );
  return response;
}

async function route(req: Request, url: URL) {
  const path = url.pathname;
  const read = req.method === "GET" || req.method === "HEAD";
  const live = path === "/live" || path === "/live/";
  if (read && path === "/healthz") return new Response("ok");
  if (read && assets.test(path)) return new Response(Bun.file(join(built, path)));
  if (
    (!read || path === "/api/live") &&
    (req.headers.get("origin") !== origin || req.headers.get("sec-fetch-site") === "cross-site")
  )
    return new Response(null, { status: 403 });
  if (path.startsWith("/api/auth/")) {
    const response = await login(req, url);
    if (path === "/api/auth/logout" && req.method === "POST") await checkViewers();
    return response;
  }
  if (read && path === "/login") return new Response(Bun.file(join(built, "login/index.html")));
  const page = pages.get(path);
  if (!page && !path.startsWith("/api/") && path !== "/readyz")
    return new Response(null, { status: 404 });
  const auth = await session(req.headers);
  if (!auth)
    return page
      ? redirect(live ? "/login?next=live" : "/login")
      : Response.json({ detail: "Sign in with Purdue Hackers ID." }, { status: 401 });
  if (page && read) return new Response(Bun.file(join(built, page)));
  if (path === "/api/live" && req.method === "GET") {
    if (
      server.upgrade(req, {
        data: { cookie: req.headers.get("cookie") ?? "", expires: auth.session.expiresAt.getTime() },
      })
    )
      return;
    return new Response(null, { status: 426 });
  }
  return proxy(req, url);
}

const server = Bun.serve({
  hostname: "127.0.0.1",
  port: Number(process.env.GATEWAY_PORT ?? 18080),
  maxRequestBodySize: 16384,
  development: false,
  async fetch(req): Promise<Response | undefined> {
    const response = await route(req, new URL(req.url));
    return response && secure(response);
  },
  error: () => secure(new Response("Service unavailable", { status: 503 })),
  websocket: {
    data: {} as { cookie: string; expires: number },
    backpressureLimit: 1048576,
    closeOnBackpressureLimit: true,
    maxPayloadLength: 128,
    open(ws) {
      viewers.add(ws);
      void pump();
    },
    close(ws) {
      viewers.delete(ws);
    },
    message(ws) {
      ws.close(1008);
    },
  },
});
if (process.env.ATTENDANCE_METRICS_SOCKET) serveMetrics(process.env.ATTENDANCE_METRICS_SOCKET);
