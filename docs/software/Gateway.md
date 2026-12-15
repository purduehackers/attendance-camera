# Attendance on phack.sh

The new app has two processes under `p-attendance`. The Python worker owns
counts and calibration. Bun serves the static Astro build, validates Purdue
Hackers ID logins, and provides the API and WebSocket. The gateway talks
directly to the worker. A viewer leaving the page stops its stream and has
no effect on counting.

```mermaid
flowchart LR
    Pi["Pi · MediaMTX"] -->|"Tailscale IPv6 · RTSP over TCP"| Worker
    Browser["Organizer"] <-->|"HTTPS + WSS"| Caddy
    Caddy["Shared Caddy"] <-->|"127.0.0.1:18080"| Bun
    ID["Purdue Hackers ID"] <-->|"OIDC + PKCE"| Bun
    subgraph ph["phack.sh · p-attendance"]
        Bun["Bun · Astro, API, WebSocket"] <-->|"127.0.0.1:8000"| Worker["Python · ONNX, ByteTrack, counting"]
        Worker --> Counts[("Attendance SQLite")]
        Bun --> Sessions[("Session SQLite")]
    end
    Collector["Prometheus collector"] -->|"GET /metrics · Unix socket"| Bun
```

**Deployment on December 14.** Bun is enabled on loopback alongside the
[existing production transport](Transport.md). The diagram shows the intended
routes after cutover. Public DNS still points to Vercel. The worker still reads
the Pi's SSH tunnel when available. The Pi was offline at the last check.
The shared Caddy configuration and the Pi have not been changed.

Private Caddy tests on phack.sh exercised HTTPS, login redirection, API
denials and WebSocket streaming. The demo worker delivered 121 distinct JPEGs
at 29.7 fps in the last test. This measures transport with synthetic imagery.
The real camera, production callback and public HTTPS route still need a test
together. [Metrics](Metrics.md) covers both live exporters and scrape setup.

## What crosses each boundary

- The Pi sends H.264. The existing [worker](Server.md) processes the feed
  at up to 90 fps with the saved head calibration. Only this process writes
  `local/attendance.sqlite3`. The gateway has no model or counting state.
- Bun serves `/` and `/live` to authenticated organizers. The API forwards
  only the allowed status, preview, session, calibration and CSV routes with
  a separate worker credential. Mutations require the configured browser
  origin. Browser cookies stay at the gateway.
- Every viewer uses `/api/live`. Bun opens one long poll for the newest
  `/internal/frame` while viewers exist. Each binary message contains JSON
  metadata, a newline and its JPEG. Slow viewers skip packets. Workers never
  receive per-viewer connections for this path.
- The existing PH ID client uses scopes `openid profile roles` and callback
  `https://attendance.purduehackers.com/api/auth/callback/purduehackers`.
  Better Auth validates the signature, audience, nonce and login binding.
  The gateway checks issuer, expiry, authorized party, optional access-token
  hash and signed `organizer` or `admin` membership. The session lifetime is
  capped at one hour and the ID token's expiry. Role changes apply on the
  next login. Same-origin POST logout revokes local access and disconnects
  viewers. The provider stays independent.
- Better Auth uses a separate private SQLite database with an opaque user
  key, synthetic address and session state. Provider tokens are discarded.
  Production cookies are Secure, HttpOnly and SameSite=Lax. Auth callback
  paths are excluded from Caddy access logging.

## Reproduce the private service

From a checkout with Bun 1.4.0 and uv, build and test the app.

```sh
bun install --cwd web --frozen-lockfile
bun run --cwd web build
bun test web/tests
bun install --cwd gateway --frozen-lockfile --ignore-scripts
bun run --cwd gateway check
uv sync --locked
DEMO_WORKER_BIN="$PWD/.venv/bin/attendance-server" uv run scripts/test_gateway.py
```

Set `CADDY_BIN=$(command -v caddy)` on the last command to exercise the proxy
as well. The test uses temporary ports, test issuer keys and temporary databases.
It deliberately rejects non-organizers, invalid signatures, mismatched claims,
replays and cross-origin requests. It also checks logout, expiry and metrics
through a worker outage.

On phack.sh run as `p-attendance` from `~/attendance-camera`. The host uses
the Linux x64 baseline Bun executable in `local/bin/bun`. Prepare a private
`local/gateway.env` from [the example](../../install/gateway.env.example).
Reuse the worker token and existing PH ID application credentials. Keep the
Better Auth secret stable. Leave Redis and Pi credentials out of the file.

```sh
umask 077
install -d -m700 local/gateway-auth local/gateway-app/gateway local/gateway-app/web
install -d -m750 "$HOME/sockets"
chmod 600 local/gateway.env
cp gateway/*.ts gateway/package.json gateway/bun.lock local/gateway-app/gateway/
cp -R web/built local/gateway-app/web/
local/bin/bun install --cwd local/gateway-app/gateway --frozen-lockfile --production --ignore-scripts
install -Dm600 install/attendance-gateway.service "$HOME/.config/systemd/user/attendance-gateway.service"
systemctl --user daemon-reload
systemctl --user enable --now attendance-gateway
curl -fsS http://127.0.0.1:18080/healthz
curl -fsS --unix-socket "$HOME/sockets/attendance-gateway.sock" http://localhost/metrics
```

For updates, stage a fresh application directory and keep the previous one
for rollback. Restart only `attendance-gateway`. Its environment, session DB
and the worker database live outside the application directory.

## Cutover and rollback

1. Install the [dual-address Pi configuration](Install.md#direct-ipv6-rtsp)
   during an idle window. Keep the SSH tunnel available. From phack.sh verify
   `ip -6 route get "$CAMERA_TAILSCALE_IPV6"` shows `tailscale0`. Test direct
   TCP video before changing the worker's environment.

   ```sh
   export CAMERA_TAILSCALE_IPV6
   .venv/bin/python - <<'PY'
   import av, os
   url = f"rtsp://[{os.environ['CAMERA_TAILSCALE_IPV6']}]:8554/cam"
   with av.open(url, timeout=(5, 5), options={"rtsp_transport":"tcp"}) as video:
       frames = video.decode(video=0)
       first = next(frames)
       print(first.width, first.height, video.streams.video[0].average_rate)
       for _ in range(89):
           next(frames)
   PY
   ```

2. When there's no open attendance session, save a private copy of
   `local/server.env`, set only `ATTENDANCE_CAMERA_URL` to the verified bracketed
   IPv6 RTSP URL and restart `attendance-server`. Check freshness, calibration
   and the capture and processing rates. Restore the old environment and
   restart if direct RTSP fails. Leave the calibration and SQLite files intact.
3. Append [the Caddy site](../../install/attendance.caddyfile) to the existing
   `/etc/caddy/Caddyfile.d/p-attendance.caddyfile` while retaining
   `attendance.phack.sh`. Validate the combined configuration with
   `caddy adapt --config /etc/caddy/Caddyfile >/dev/null`. An authorized
   operator runs `sudo /usr/bin/systemctl reload caddy.service`. Test with
   `curl --resolve attendance.purduehackers.com:443:127.0.0.1 https://attendance.purduehackers.com/healthz`
   on the server. Test sign-in, logout, viewer access, controls and live
   video from a browser with a temporary DNS override to phack.sh.
4. Save the current DNS target and switch only after the routed site works.
   Keep the legacy relay, bridge and tunnel during verification. Existing
   organizers sign in again. Switch the collector to `attendance-gateway.sock`
   before stopping the old bridge. Watch rates and a real walk in both
   directions. Retire the old transport only after verification.
5. To roll back, restore the previous DNS record and ensure the legacy bridge
   and tunnel are running. Revert the Caddy site and reload. Restore the
   worker's prior camera URL if needed. Keep the current attendance database.
