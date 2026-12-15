# Documentation

This directory has the documentation for `attendance-camera`.

## Getting started

Start with the [enclosure and build photos](../hardware/README.md), then [install the camera feed](software/Install.md). For a software-only demo, see [local development](software/LocalDevelopment.md).

![Attendance camera assembly](../hardware/cad/v29/assembly.png)

## Project status

The server accepts up to 90 fps. The last live feed used 1080p30. See [switching to VGA90](software/Install.md#higher-frame-rates) and [deployment status](software/Deployment-status.md). The current hardware is the [v29 flat-back magnetic prototype](../hardware/docs/hardware/v29/README.md): side-by-side Pi and battery, a separate downward camera pod beneath the hooks, flush magnetic covers, posts joined to the side walls and rear battery-strap slots. Eight installed black prints and two yellow material regions are prepared across seven H2D Pro/A1 Mini projects. Two concealed M3 screws secure the camera pod so the case can print flat on its back, with zero generated supports around its magnet posts. The full set uses about 1.67 g of support material. Boards and structural connections use screws and heat-set inserts.

The [attendance server](software/Server.md) consumes the feed, detects people locally, counts directional crossings and stores aggregate occupancy data. Its organizer dashboard includes calibration, corrections and CSV export. Accuracy on the installed overhead fisheye view still needs physical validation.

Ray reported loose snaps, incorrect frame dimensions and other fit problems in earlier prototypes. The current CAD incorporates subsequent feedback; physical fit, magnet/insert retention, strap grip and load testing remain outstanding. Battery runtime has not been measured, and the 4–8 hour target remains unverified.

- [Verification status](./verification.md)
- [CAD scripts and revision history](../hardware/cad/README.md)
- [Sources and reference measurements](../hardware/docs/references/README.md)
