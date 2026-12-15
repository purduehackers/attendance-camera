# /// script
# requires-python = ">=3.12"
# dependencies = ["httpx>=0.28,<1", "websockets>=15,<17", "pyjwt[crypto]>=2.10,<3", "prometheus-client>=0.21,<1"]
# ///
"""Exercise the Bun gateway against a disposable signed issuer and worker."""
import asyncio
import base64
from contextlib import ExitStack
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import secrets
import sqlite3
import subprocess
import tempfile
import threading
import time
from urllib.parse import parse_qs, urlsplit, urlencode

import httpx
from prometheus_client.parser import text_string_to_metric_families
from websockets.asyncio.client import connect
from websockets.exceptions import InvalidStatus
from oidc_fixture import Identity
from worker_fixture import Backend, port, wait_ready


async def check(stack, directory):
    gateway, backend, issuer = port(), port(), port()
    caddy = os.environ.get("CADDY_BIN")
    origin = f"http://127.0.0.1:{port() if caddy else gateway}"
    Identity.issuer = f"http://127.0.0.1:{issuer}"
    token = secrets.token_urlsafe(32)
    Backend.expected_auth = "Basic " + base64.b64encode(f"organizer:{token}".encode()).decode()
    sock = Path(directory) / "m.sock"
    db = Path(directory) / "auth.db"
    for listen, handler in [(backend, Backend), (issuer, Identity)]:
        server = ThreadingHTTPServer(("127.0.0.1", listen), handler)
        if handler is Backend:
            stub = server
        threading.Thread(target=server.serve_forever, daemon=True).start()
        stack.callback(server.server_close)
        stack.callback(server.shutdown)
    env = {**os.environ, "ATTENDANCE_TOKEN": token, "PUBLIC_ORIGIN": origin,
           "PH_ID_CLIENT_ID": Identity.client_id, "PH_ID_CLIENT_SECRET": Identity.client_secret,
           "PH_ID_ISSUER": Identity.issuer, "GATEWAY_PORT": str(gateway),
           "ATTENDANCE_BACKEND": f"http://127.0.0.1:{backend}", "ATTENDANCE_AUTH_DB": str(db),
           "BETTER_AUTH_SECRET": secrets.token_urlsafe(40), "ATTENDANCE_METRICS_SOCKET": str(sock)}
    release = Path(directory) / "release"
    subprocess.run(["deploy/server/stage-gateway.sh", release], check=True)
    proc = stack.enter_context(subprocess.Popen(
        ["bun", "run", "apps/gateway/src/main.ts"], cwd=release, env=env
    ))
    stack.callback(proc.terminate)
    if caddy:
        # Exercise the same reverse_proxy route with an unprivileged local
        # listener. Disable the admin API and configuration persistence.
        config = Path(directory) / "Caddyfile"
        site = Path("deploy/server/attendance.caddyfile").read_text()
        site = site.replace("attendance.purduehackers.com", origin).replace(":18080", f":{gateway}")
        site = site.replace("import common", "bind 127.0.0.1")
        config.write_text("{\n admin off\n persist_config off\n auto_https off\n}\n" + site)
        proxy = stack.enter_context(subprocess.Popen([caddy, "run", "--config", str(config)]))
        stack.callback(proxy.terminate)

    async with (httpx.AsyncClient(base_url=origin, trust_env=False) as http,
                httpx.AsyncClient(transport=httpx.AsyncHTTPTransport(uds=str(sock)),
                                  base_url="http://localhost") as metrics):
        await wait_ready(http, origin)
        assert sock.stat().st_mode & 0o777 == 0o660
        assert (await metrics.get("/api/status")).status_code == 404
        assert (await http.get("/metrics")).status_code == 404
        login = await http.get("/login")
        assert login.status_code == 200 and "Purdue Hackers ID" in login.text
        for asset in Path("apps/dashboard/built/_astro").iterdir():
            if asset.is_file():
                response = await http.get("/_astro/" + asset.name)
                assert response.status_code == 200 and response.content == asset.read_bytes(), asset.name
        assert (await http.get("/live")).headers["location"] == "/login?next=live"
        assert (await http.get("/")).headers["location"] == "/login"
        assert (await http.get("/api/auth/get-session")).status_code == 404
        same = {"Origin": origin}
        write = "/api/session/end"
        assert (await http.post(write, headers=same)).status_code == 401

        async def scrape():
            res = await metrics.get("/metrics")
            assert res.status_code == 200 and "text/plain" in res.headers["content-type"]
            assert "fixture" not in res.text and "sensitive" not in res.text and token not in res.text
            return {s.name: s.value for m in text_string_to_metric_families(res.text) for s in m.samples}

        values = await scrape()
        assert values["attendance_worker_up"] == 1 and values["attendance_camera_frames_captured_total"] == 125
        assert values["attendance_camera_inference_seconds"] == 0.0205
        assert values["attendance_stream_frames_published_total"] == 0 and "attendance_session_occupancy" not in values
        Backend.fresh = False
        Backend.session = dict(occupancy=10, incoming=9, outgoing=2, needs_reconciliation=True)
        values = await scrape()
        assert values["attendance_session_occupancy"] == 10 and "attendance_camera_detections" not in values
        Backend.available = False
        values = await scrape()
        assert values["attendance_worker_up"] == 0 and "attendance_camera_fresh" not in values
        Backend.fresh = Backend.available = True

        def stream(site=origin):
            cookies = "; ".join(f"{k}={v}" for k,v in http.cookies.items())
            return connect(origin.replace("http:", "ws:") + "/api/live", origin=site,
                           additional_headers={"Cookie": cookies}, proxy=None)

        async def denied(site, code):
            try:
                async with stream(site):
                    raise AssertionError("Unauthorized viewer")
            except InvalidStatus as error:
                assert error.response.status_code == code

        await denied(origin, 401)
        callback = "/api/auth/callback/purduehackers"

        async def begin(scenario):
            start = await http.get("/api/auth/login?next=live")
            location = start.headers.get("location", "")
            assert location.startswith(Identity.issuer + "/authorize?"), (start.status_code, location[:40])
            query = parse_qs(urlsplit(location).query)
            assert query["redirect_uri"] == [origin + callback]
            assert set(query["scope"][0].split()) == {"openid","profile","roles"}
            assert query["code_challenge_method"] == ["S256"] and query["nonce"]
            return callback + "?" + urlencode(dict(code=Identity.code(query, scenario), state=query["state"][0]))

        async def signin(scenario):
            target = await begin(scenario)
            result = await http.get(target)
            assert result.status_code == 303 and result.headers["location"] == "/live", (scenario, result.headers.get("location"))
            assert (await http.get("/live")).status_code == 200
            assert (await http.get("/api/status")).json()["source"] == "fixture"
            return target

        for scenario in ("organizer", "wrong-signature", "wrong-audience", "wrong-issuer",
                         "wrong-nonce", "wrong-hash", "expired", "alumni", "missing-role", "member"):
            target = await begin(scenario)
            if scenario == "organizer":
                http.cookies.clear()  # a stolen redirect without the initiating browser
            result = await http.get(target)
            expected = "forbidden" if scenario in ("alumni", "member", "missing-role") else "failed"
            assert result.headers["location"] == f"/login?reason={expected}", scenario
            assert (await http.get("/api/status")).status_code == 401, scenario
        target = await signin("organizer")
        assert (await http.get(target)).headers["location"].startswith("/login?reason=")
        assert (await http.get("/internal/frame")).status_code == 404
        assert (await http.get("/api/status?hidden=1")).status_code == 404
        assert (await http.get("/api/sessions/12345678-1234-1234-1234-123456789abc/counts.csv")).status_code == 200
        assert (await http.post(write)).status_code == 403
        assert (await http.post(write, headers={"Origin":"https://example.org"})).status_code == 403
        assert (await http.put("/api/calibration", headers=same, json={})).status_code == 200
        # Bun can close the socket immediately after the rejection headers.
        async with http.stream("POST", write, headers=same, content=b"x"*16385) as oversized:
            assert oversized.status_code == 413
        assert Backend.mutations == 1
        await denied("https://example.org", 403)
        assert (await http.post("/api/auth/logout", headers={"Origin":"https://example.org"})).status_code == 403
        async with stream() as first, stream() as second:
            for ws in (first, second):
                packet = await asyncio.wait_for(ws.recv(), 3)
                data, jpg = packet.split(b"\n", 1)
                assert json.loads(data)["sequence"] and jpg == b"\xff\xd8fixture\xff\xd9"
            assert (await scrape())["attendance_stream_frames_published_total"] > 0
            old = dict(http.cookies)
            assert (await http.post("/api/auth/logout", headers=same)).headers["location"] == "/login"
            for ws in (first, second):
                await asyncio.wait_for(ws.wait_closed(), 4)
                assert ws.close_code == 1008
        http.cookies.update(old)
        await denied(origin, 401)
        http.cookies.clear()
        await signin("short-lived")
        async with stream() as ws:
            async with asyncio.timeout(6):
                while await ws.recv() != "expired":
                    pass
        assert (await http.get("/api/status")).status_code == 401
        await signin("admin")
        with sqlite3.connect(db) as con:
            assert con.execute('SELECT accessToken, refreshToken, idToken FROM account').fetchall() == [(None,None,None)]
        print("PASS signed roles, PKCE, session expiry, logout, API, live fan-out, private metrics")

        if binary := os.environ.get("DEMO_WORKER_BIN"):
            # Reuse the authenticated gateway and switch the fixture port to
            # the real worker. Demo mode and cwd isolate its database entirely.
            stub.shutdown()
            stub.server_close()
            config = Path(directory) / "demo.toml"
            config.write_text(f'port = {backend}\nfps = 30\nhost = "127.0.0.1"\n')
            demo_env = {**os.environ, "ATTENDANCE_TOKEN": token, "ATTENDANCE_CAMERA_URL": "",
                        "ATTENDANCE_HOST": "127.0.0.1"}
            demo = stack.enter_context(subprocess.Popen(
                [str(Path(binary).resolve()), "serve", "--demo", "--config", str(config)],
                cwd=directory, env=demo_env,
            ))
            stack.callback(demo.terminate)
            await wait_ready(http, env["ATTENDANCE_BACKEND"])
            state = (await http.get("/api/status")).json()
            assert state["mode"] == "demo" and state["fresh"]
            started = await http.post("/api/sessions", headers=same, json={"occupancy": 4})
            assert started.status_code == 201
            async with stream() as viewer:
                sequences = []
                async with asyncio.timeout(12):
                    while len(sequences) < 121:
                        data, jpg = (await viewer.recv()).split(b"\n", 1)
                        meta = json.loads(data)
                        assert "boxes" in meta and "calibration" in meta
                        assert jpg.startswith(b"\xff\xd8") and jpg.endswith(b"\xff\xd9") and len(jpg) > 1000
                        sequences.append(meta["sequence"])
                        if len(sequences) == 1:
                            first_at = time.monotonic()
                fps = (len(sequences) - 1) / (time.monotonic() - first_at)
                assert sequences == sorted(set(sequences))
                print(f"PASS Python demo to viewer: {len(sequences)} distinct JPEGs at {fps:.1f} fps")
            assert (await http.post("/api/session/end", headers=same)).status_code == 204
            counts = await http.get(f"/api/sessions/{started.json()['id']}/counts.csv")
            assert counts.status_code == 200 and "text/csv" in counts.headers["content-type"]
            assert (await scrape())["attendance_session_active"] == 0


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory, ExitStack() as stack:
        asyncio.run(check(stack, directory))
