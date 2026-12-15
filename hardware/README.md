# Doorframe camera

Start with the [v29 assembly guide](docs/hardware/v29/README.md) and [print notes](cad/v29/PRINT-NOTES.md). The camera pod fits between two adjustable hooks and points down at the threshold. Two concealed screws hold it to the chassis. Match the chassis, pod and camera cap to the same revision.

| Task | Files |
| --- | --- |
| Edit the housing | [Fusion archive](cad/v29/attendance-camera-v29.f3d) · [STEP assembly](cad/v29/attendance-camera-v29.step) |
| Prepare a print | [A1 Mini plates](cad/v29/slicer/A1-Speed/README.md) · [H2D chassis](cad/v29/slicer/01/attendance-v29-01-H2D.3mf) · [H2D cover](cad/v29/slicer/02/attendance-v29-02-H2D.3mf) |
| Find individual parts | [All projects](cad/v29/slicer/) · [STL parts](cad/v29/stl/) · [Multicolor parts](cad/v29/multicolor/) |
| Check placement | [Attachment options](docs/hardware/v29/attachment-options.md) · [Reference measurements](docs/references/README.md) |
| Review a revision | [CAD history](cad/README.md) · [v29 validation](cad/v29/README.md) · [Assembly history](docs/hardware/) |

## Build photos

| [First prototype](photos/prototype.jpg) | [Installed enclosure](photos/mounted.jpg) |
| --- | --- |
| ![Ventilated prototype with two long hooks](photos/prototype.jpg) | ![Finished case above the door closer](photos/mounted.jpg) |
| **[Camera pod](photos/camera-pod.jpg)** | **[Clamps](photos/clamps.jpg)** |
| ![View up at the lens from the logo side](photos/camera-pod.jpg) | ![Reverse view of the lens between the two clamps](photos/clamps.jpg) |

Photos from Ray’s [prototype post](https://discord.com/channels/772576325897945119/1569452414040412160/1569720281575202831) and [December build post](https://discord.com/channels/772576325897945119/1052236377338683514/1580400512329715733) in Purdue Hackers Discord. The photos document the physical builds. Use the files above for revision-specific dimensions.

## Validate an export

Run `make test-hardware` from the repository root. It checks archived manifests and mesh or project hashes without starting Fusion. Keep generated toolpaths and scratch reports under ignored `hardware/output/`.

The revision archives and packaging scripts use paths relative to this directory. Run commands in the [CAD guide](cad/README.md) after `cd hardware`. The historic Fusion scripts can modify the active document, so work on a copy.
