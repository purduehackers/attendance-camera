# Local development

Run commands at the repository root. The [project map](../../README.md#find-your-way-around) links each application to its source. Each app keeps its unit tests alongside its source. The two [integration tests](../../tests/integration/) use disposable services.

## Try the counter

Install [uv](https://docs.astral.sh/uv/) and run `make demo`. The workspace pins Python 3.12. Open [the demo](http://127.0.0.1:8000) and start a session to count synthetic crossings. It uses `local/demo.sqlite3` and needs no detector download or device. Stop with Ctrl+C.

## Build and test

For the full suite, install Make, Python 3.12, uv, Bun 1.4.0, stable Rust with rustfmt and Clippy, and `redis-server`. The transport test runs its own Redis on loopback. The gateway test stages the production dependency set in a temporary directory, then checks signed logins, session expiry, metrics and a stream from a demo worker.

```sh
make setup
make check
```

| Command | Scope |
| --- | --- |
| `make test-camera` | Render Pi templates and test profile changes with Python and Bash |
| `make test-worker` | Test capture, inference ordering, direction, persistence and API access with uv |
| `make test-gateway` | Build and test Astro, type-check the gateway and exercise its packaged release |
| `make test-transport` | Run Rust checks, build the binaries and test two relays with Redis |
| `make test-hardware` | Verify CAD exports with Python, independent of Fusion |
| `make dashboard` | Rebuild `apps/dashboard/built/` for both routes |
| `make build` | Rebuild the dashboard before compiling the Rust binaries |
| `make check-assets` | Detect stale or untracked dashboard output against the Git index |

The root lockfiles cover the [uv worker](../../apps/worker/pyproject.toml), [Bun workspaces](../../package.json) and [Cargo workspace](../../Cargo.toml). Regenerate the relevant lockfile from the root when changing dependencies. Commit the Astro output with its source because the Rust relay embeds it. CI compares a fresh build to the checked-in assets.

The [hardware guide](../../hardware/README.md) covers editing and validating the enclosure. To work on software without downloading the CAD history, use a partial clone with sparse checkout.

```sh
git clone --filter=blob:none --sparse https://github.com/purduehackers/attendance-camera.git
cd attendance-camera
git sparse-checkout set api apps deploy docs scripts tests
```

In a sparse checkout, run the individual software targets. Use `git sparse-checkout add hardware` before running the full suite.

## Local data

Keep device addresses, credentials, recordings, detector files and databases out of commits. The [Pi renderer](../../apps/camera/src/render_config.py) writes to ignored `apps/camera/build/config/`. Run the worker from the repository root so its relative model and database paths resolve under `local/`. See [verification](../verification.md) for the remaining checks on physical hardware.
