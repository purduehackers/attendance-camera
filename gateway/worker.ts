import { required } from "./auth";

const backend = process.env.ATTENDANCE_BACKEND ?? "http://127.0.0.1:8000";
if (!/^http:\/\/127\.0\.0\.1:\d+$/.test(backend)) throw Error("Worker must use loopback");
const authorization =
  "Basic " + Buffer.from("organizer:" + required("ATTENDANCE_TOKEN", 32)).toString("base64");

export function worker(path: string, method = "GET", body?: ArrayBuffer) {
  return fetch(backend + path, {
    method,
    body,
    headers: { authorization, "content-type": "application/json" },
    redirect: "error",
    signal: AbortSignal.timeout(2000),
  });
}

const allowed = new Set([
  "GET /api/status",
  "GET /api/sessions",
  "GET /api/preview.jpg",
  "GET /readyz",
  "POST /api/sessions",
  "POST /api/session/end",
  "POST /api/session/reconcile",
  "PUT /api/calibration",
]);
const csv = /^\/api\/sessions\/[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}\/counts\.csv$/;

export async function proxy(req: Request, url: URL) {
  const { pathname } = url;
  if (
    url.search ||
    !(allowed.has(req.method + " " + pathname) || (req.method === "GET" && csv.test(pathname)))
  )
    return new Response(null, { status: 404 });
  try {
    const body = req.method === "GET" ? undefined : await req.arrayBuffer();
    if (body && body.byteLength > 16384) return new Response(null, { status: 413 });
    const reply = await worker(pathname, req.method, body);
    const headers = new Headers();
    for (const key of ["content-type", "content-disposition"]) {
      const value = reply.headers.get(key);
      if (value) headers.set(key, value);
    }
    if (reply.status === 401) throw Error("Worker credentials");
    return new Response(reply.status === 204 ? null : reply.body, { status: reply.status, headers });
  } catch {
    return Response.json({ detail: "Attendance worker unavailable." }, { status: 503 });
  }
}
