# Attendance dashboard

The Rust relay and Bun gateway serve the same Astro pages behind Purdue Hackers ID.
The overview at `/` combines the live camera, recent activity, count controls,
session charts and CSV downloads. `/live` opens the same monitor by itself.
The private Python dashboard on loopback remains available for diagnostics.

## Development

```bash
cd ../..  # From apps/dashboard to the repository root
bun install --frozen-lockfile --ignore-scripts
make test-gateway
```

Commit `built/` with source changes. The Rust binary embeds these files so
production needs no JavaScript runtime. CI rebuilds the dashboard and rejects
stale output. Rebuild the relay after changing the assets. Run
`make test-transport` from the project root
to test authentication and live delivery with temporary local services.

## Using the page

- The viewer connects over WebSocket. Snapshots are labeled while reconnecting.
  Hiding the tab closes the socket and clears the current image. Input and Model
  use changes in server frame counters. View measures browser rendering speed.
- Without a session, the activity feed shows transient crossing indicators. A
  repeated indicator can represent multiple crossings. Starting a session uses
  an observed baseline and switches to the worker's aggregate count changes.
- Activity with seconds shows when the browser observed a change. Older rows
  are grouped by minute. The chart uses the starting count, minute totals from
  the session CSV and the latest estimate. Peak uses those same samples and can
  miss a short peak within one minute. Records do not identify unique attendees.
- Change the counting region in Camera settings with the drag handles or numeric
  fields. Check direction before saving. Recheck occupancy after changing a
  boundary or recovering from an interruption.
- All event times use Indianapolis time. The account menu stores only the
  selected appearance on this browser.

The overview uses self-hosted Geist from Fontsource and Lucide SVG icons. The
sign-in page uses the Purdue Hackers Glider from the [component registry](https://components.purduehackers.com).
See [transport](../../docs/software/Transport.md) for service details.
