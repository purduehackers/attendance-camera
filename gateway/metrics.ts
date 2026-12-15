import { chmodSync } from "node:fs";
import { Counter, Gauge, Registry } from "prom-client";
import { worker } from "./worker";

export const stream = { frames: 0, bytes: 0, disconnects: 0 };
type Status = {
  fresh: boolean;
  calibrated: boolean;
  frame_age_seconds: number | null;
  captured_frames: number;
  processed_frames: number;
  skipped_frames: number;
  inference_ms: number | null;
  detections: number;
  session: null | {
    occupancy: number;
    incoming: number;
    outgoing: number;
    needs_reconciliation: boolean;
  };
};

function validStatus(data: Status): boolean {
  const count = (n: number) => Number.isSafeInteger(n) && n >= 0;
  const duration = (n: number | null) => n === null || (Number.isFinite(n) && n >= 0);
  const session = data.session;
  return (
    typeof data.fresh === "boolean" &&
    typeof data.calibrated === "boolean" &&
    [data.captured_frames, data.processed_frames, data.skipped_frames, data.detections].every(count) &&
    duration(data.inference_ms) &&
    duration(data.frame_age_seconds) &&
    (session === null ||
      (typeof session?.needs_reconciliation === "boolean" &&
        [session.occupancy, session.incoming, session.outgoing].every(count)))
  );
}

async function metrics() {
  const registry = new Registry();
  function add(key: string, help: string, value: number | boolean) {
    const config = { name: "attendance_" + key, help, registers: [registry] };
    if (key.endsWith("_total")) new Counter(config).inc(Number(value));
    else new Gauge(config).set(Number(value));
  }
  add("stream_frames_published_total", "Live frames sent to at least one viewer.", stream.frames);
  add("stream_bytes_published_total", "Live packet bytes before fan-out.", stream.bytes);
  add("stream_disconnects_total", "Unexpected failures fetching live frames.", stream.disconnects);
  let s: Status | undefined;
  try {
    const response = await worker("/api/status");
    if (response.ok) {
      const data = (await response.json()) as Status;
      if (validStatus(data)) s = data;
    } else await response.body?.cancel();
  } catch {
    /* Keep the gateway metrics available through a worker outage. */
  }
  add("worker_up", "Whether the worker returned valid status.", Boolean(s));
  if (s) {
    add("camera_fresh", "Worker has a recent camera frame.", s.fresh);
    add("camera_calibrated", "A counting boundary is saved.", s.calibrated);
    add("camera_frames_captured_total", "Frames decoded by the worker.", s.captured_frames);
    add("camera_frames_processed_total", "Frames analyzed by the worker.", s.processed_frames);
    add("camera_frames_skipped_total", "Decoded frames skipped before analysis.", s.skipped_frames);
    if (s.frame_age_seconds != null)
      add("camera_frame_age_seconds", "Age of the latest processed frame.", s.frame_age_seconds);
    if (s.fresh) {
      add("camera_detections", "Boxes in the latest fresh frame.", s.detections);
      if (s.inference_ms != null)
        add("camera_inference_seconds", "Detection and tracking time.", s.inference_ms / 1000);
    }
    add("session_active", "An attendance session is open.", Boolean(s.session));
    if (s.session) {
      add("session_occupancy", "Current occupancy estimate.", s.session.occupancy);
      add("session_entrances", "Entrances in the current session.", s.session.incoming);
      add("session_exits", "Exits in the current session.", s.session.outgoing);
      add(
        "session_needs_reconciliation",
        "The session needs a manual headcount.",
        s.session.needs_reconciliation,
      );
    }
  }
  return new Response(await registry.metrics(), {
    headers: { "content-type": registry.contentType, "cache-control": "no-store" },
  });
}

export function serveMetrics(unix: string) {
  if (!unix.startsWith("/")) throw Error("Expected an absolute metrics socket path");
  Bun.serve({
    unix,
    development: false,
    fetch: (req) =>
      req.method === "GET" && new URL(req.url).pathname === "/metrics"
        ? metrics()
        : new Response(null, { status: 404 }),
  });
  chmodSync(unix, 0o660);
}
