# Overhead head detection

## December 14 live profile

The mounted camera uses [head-live.example.toml](../../apps/worker/config/head-live.example.toml)
and the existing dynamic wesjos YOLOv8n export. The file
`local/models/v8n-head-dynamic.onnx` has SHA-256
`8b78edd9332390bd3f45d8e3ad03e02e313a998900f3b00d60b449784f02fa97`.
The export command in the November benchmark below produces dynamic inputs.
The server needs ONNX Runtime only for inference.

The last live Pi configuration sends 1080p30 H.264 over RTSP. The PH server decodes to 1280×720 for
the live stream. The model takes a 224×126 image with one row of padding above
and below it for a single 224×128 pass. The detector retains scores of at
least 0.30 and dimensions of at least 12% of each axis, and suppresses overlapping
boxes at IoU 0.40. ByteTrack gives a new head an ID on its second observation.
On confirmation, the worker uses the matching first box from the preceding
frame to establish which side the track started on. A single unconfirmed
box cannot create a crossing.
Each confirmed track must clear both sides of a buffer spanning 14.72% of the
image height. Old tracks expire after half a second. The worker saves only
aggregate counts when a session is active. No model training was required.

The final mount puts the crossing line at y=0.5368, between x=0.21 and 0.86.
The operator went out first (up), then came in (down). The previous three-pass
model drew overlapping boxes on a single walker and sometimes picked up the
carried laptop. Replaying 70 sampled frames of that round trip through the revised
detector, tracker and counter produced one exit, one entrance and zero frames
with duplicate boxes. A second sequence contained a partial return to the
boundary and did not create a second crossing during the pause. These examples
were used for tuning. Partial heads can still be missed or extend onto the
shoulders near the image edges. Check more people, pairs and different lighting
before relying on occupancy estimates.

The initial 256×256 profile ran at 12 fps with 47.5 ms median inference.
A direct RTSP sample had 601 distinct images in 20 seconds. Although the camera
timestamps were uniformly spaced, one arrival gap reached 457 ms. The 30 fps
worker queues up to 16 decoded frames and uses video timestamps for tracking.
If this buffer fills, new frames displace the oldest. Viewers can fall behind
without throttling detection. In a 30-second production check the worker
decoded and processed 901 frames, skipped zero and reported median inference
plus tracking time of 20.0 ms. The bridge delivered 901 distinct packets.
This measures throughput. It does not establish counting accuracy. Briefly
leaning past both dashed lines and turning back can trigger two events.

Use the [live page](https://attendance.purduehackers.com/live)
to check alignment after moving the camera. Save a new boundary in the dashboard
when necessary. SQLite stores the single-pass profile under `calibration_head`.

## Higher-rate server replay

On December 14 the PH worker ceiling increased to 60 fps and four ONNX
threads. The input supplies the actual frame rate. ByteTrack uses the reported
source rate up to the processing ceiling, falling back to 30 for unknown rates.
The queue holds 31 decoded frames at this ceiling. Encoders take a snapshot
of the frame and its metadata and release the counting lock before JPEG work.

The following tests ran in isolation on phack.sh. Six stills were encoded as
repeating H.264 in memory, paced at the requested rate. Each test stalled
delivery for 450 ms halfway through and then released the accumulated frames.
The worker ran the same model, tracker, counter, SQLite writes and on-demand
JPEG code used by the deployed service.

| Replay input | Seconds | Decoded | Analyzed | Skipped | Median inference + tracking |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1920×1080 at 30 fps | 15 | 450 | 450 | 0 | 14.1 ms |
| 1280×720 at 46 fps | 20 | 920 | 920 | 0 | 13.8 ms |
| 640×360 at 58 fps | 20 | 1,160 | 1,160 | 0 | 13.9 ms |
| 1280×720 at 60 fps | 25 | 1,500 | 1,500 | 0 | 14.2 ms |

A separate uninterrupted 720p60 replay delivered 901 consecutive packets at
60.0 fps to an authenticated local WebSocket client through Bun and private
Caddy. These tests exclude the physical camera, network to the Pi, public
delivery and browser rendering. Repeated stills do not measure moving-scene
compression, sensor timing, or crossing accuracy. Verify the [capture profile](Install.md#higher-frame-rates)
with people walking through the doorway before changing attendance procedures.

To reproduce the worker benchmark, supply a directory containing
`frame-*.png` inputs and install the configured model first.

```sh
uv run python apps/worker/scripts/benchmark_pipeline.py local/head-evaluation/frames \
  --width 1280 --fps 60 --seconds 25 --threads 4 --burst-ms 450
```

## VGA at 90 fps

The deployed dynamic model uses 192×128 for a 640×480 feed. The 4:3
image occupies 171×128 pixels, with 10 pixels of left padding and 11
on the right. The worker removes a whole 32-pixel block of unused padding
without cropping the picture. HD stays at 224×128. At 90 fps a new frame
arrives every 11.1 ms.

On December 15 the final VGA profile processed 5,400/5,400 frames on
phack.sh in 60.03 s, with 33.0 ms median delay, 36.3 ms p95, and 3.24
CPU cores on average. An additional replay with a 450 ms delivery stall
processed 2,250/2,250. Both tests used paced synthetic motion and a viewer.

On six center-cropped stills, the original 224-wide tensor missed two partial
heads. The narrower tensor produced one detection for each of the four
visible heads and none on the other two images. Four concurrent jobs gave
the same coordinates and scores as serial inference across 48 replays.
HD predictions on all six frames were unchanged. The examples were used
for tuning. A real 4:3 sensor mode can show more of the doorway than this
crop, so check the detection boxes and calibration on live video.

### Earlier 224×128 measurements

The isolated benchmark raised the sampling ceiling to 90 only in the replay
process. Six stills were center-cropped to 4:3, panned and given deterministic
noise before H.264 encoding at a measured 8.14 Mbps. The two-second loop
was decoded in real time with a synthetic attendance session, one ordered
ByteTrack instance and a viewer continuously requesting JPEGs.

| Inference schedule | Duration | Frames processed / decoded | Skipped | Median delay | 95th percentile delay |
| --- | ---: | ---: | ---: | ---: | ---: |
| One frame at a time, four threads | 25 s | 1,765 / 2,250 | 485 | 522 ms | 528 ms |
| Four frames concurrently, one thread each | 60 s | 5,400 / 5,400 | 0 | 38 ms | 43 ms |
| Same parallel schedule, 450 ms delivery stall | 40 s | 3,600 / 3,600 | 0 | 38 ms | 287 ms |

Delay runs from the frame's scheduled presentation to the end of tracking
and counting, including queue time. In the uninterrupted parallel run,
5,397 frames had finished at the minute mark. The last three finished within
34 ms. The worker consumed an average of 3.74 CPU cores. The single-frame
schedule sustained 68.9 fps including its backlog. The initial prototype overlapped
ONNX calls only inside the replay process. The production implementation
now runs this schedule in the worker and the benchmark imports it directly. The test checks that timestamps
advance strictly and that every decoded frame is accounted for.

**Worker implementation.** Four single-threaded jobs share the model.
At most five results are outstanding. A 46-frame capture buffer absorbs
short bursts and evicts oldest frames if overloaded. Only the ordered
consumer updates tracking, counts, SQLite and preview metadata. Inference
time measures detection plus tracking for that image, excluding queue time.
The authenticated status API exposes `fps_limit`, `source_fps`,
`inference_jobs` and `inference_threads`. The source rate is stream metadata.
Use changes in the frame counters to measure actual throughput.

Before trimming the padding, the production implementation processed
5,400/5,400 frames with 38.0 ms median delay, 42.6 ms p95 and 3.72 CPU cores
on average. The final three results drained in 30 ms. The same worker
processed 300/300 at 1080p30 with a 450 ms stall. A post-deployment isolated
VGA90 replay using the original configuration and a 450 ms stall processed
3,600/3,600 in 40.03 s. All replays used temporary databases.

A separate authenticated WebSocket test through the private Bun and Caddy
path received 1,801 packets at 89.8 fps. Five intermediate previews were
skipped and the worker reported zero analysis skips. A slow viewer may miss
previews while counting continues. This measurement excludes public internet
delivery and browser rendering.

Benchmark the current worker with the model and the original stills available.

```sh
benchmark_attendance_vga() {
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 uv run python apps/worker/scripts/benchmark_pipeline.py \
    local/head-evaluation/frames --width 640 --height 480 --fps 90 --motion "$@"
}
benchmark_attendance_vga --jobs 1 --threads 4 --seconds 25
benchmark_attendance_vga --jobs 4 --threads 1 --seconds 60
benchmark_attendance_vga --jobs 4 --threads 1 --seconds 40 --burst-ms 450
```

The Pi stayed offline. The [camera vendor's mode table](https://www.waveshare.com/wiki/RPi_Camera_%28G%29)
lists VGA at up to 90 fps. Check the installed driver with
`rpicam-hello --list-cameras` before planning a switch. The current Pi
configuration is still 1080p30. Use the [VGA switch](Install.md#higher-frame-rates)
to test the driver and verify the resulting RTSP rate. Check the field of
view, exposure and counting accuracy on real crossings.

## November 15 experiment (historical)

The following results, timings and rollback notes refer to the previous
`head_ensemble` setup. The original stills remain a separate development set.

## What was actually evaluated

Six user-supplied browser screenshots were cropped to the video rectangle
`[102, 238, 2918, 1822]`, yielding 2816×1584 frames with no browser chrome.
They contain four visible physical heads, one empty scene, and one person whose
head is out of frame. Heads displayed on the carried laptop are negatives.

These are **development examples used to select models, padding, rotations,
thresholds, and size filters**. No weights were trained or fine-tuned on them.
They are not a held-out test set, and their result is not an attendance-accuracy
estimate. Several pictures are near-duplicates of the same person/scene.

| Screenshot | Visible physical heads | Final detections | Model score |
| --- | ---: | ---: | ---: |
| 1 | 0 | 0 | — |
| 2 | 0 | 0 | — |
| 3 | 1 | 1 | 0.592 |
| 4 | 1 | 1 | 0.766 |
| 5 | 1 | 1 | 0.460 |
| 6 | 1 | 1 | 0.797 |

Against manually drawn approximate visible-head reference boxes, all four match
at IoU >= 0.5, with mean matched IoU 0.877 and zero extra boxes. The references
have not been independently reviewed. Scores are model outputs, not calibrated
probabilities of correctness. Warm median three-pass inference on the development
Mac's Apple M2 CPU was about 140 ms/frame; this is not a hacker-server benchmark.

Initial unmodified full-frame head models missed several of the large, clipped
heads. Some detected the head rendered on the laptop instead. We tested YOLO11n,
YOLOv8n, YOLOv8s, DeepGHS nano/small, plus a YOLOX-S person baseline. Rotation and
extra padding materially improved the selected nano models on these examples.

## Models and processing

1. [DeepGHS real head detector](https://huggingface.co/deepghs/real_head_detection),
   `head_detect_v0_n/model.onnx`, revision
   `24823ff906fe4daceec1413b3af8d3f36d9060f0`. Run at 0° and 180°.
2. [wesjos YOLO head detector](https://huggingface.co/wesjos/YOLO-head-detection),
   `v8n-head.pt`, revision `563f0f1fe4b3020fb109ced1648e5bbf6f7a554b`.
   Export to raw single-class YOLOv8 ONNX and run at 0°.

Each view fits the image's longer side into 416 pixels on a centered 640×640
canvas (scale 0.65). Both models expect RGB float32 / 255 and output `(1,5,N)`
center/size boxes with one head score. The adapter reverses padding and rotation,
clips to the original image, keeps scores >= 0.4 and boxes at least 12% of both
image dimensions, then applies IoU 0.45 NMS across all views. The existing tracker
gets the resulting pixel boxes; the counter gets tracked normalized centers.

The **size filter is specific to this close overhead mounting position**. It
rejects the small screen image in these samples, not arbitrary screens/reflections.
It can miss smaller heads farther away, shorter people, and edge-clipped heads.
Change it only against independently labeled recordings. Two people touching,
hoods, hats, different hair, motion blur, darkness, and door occlusion are untested.

The wesjos model card declares AGPL-3.0. The DeepGHS card does not give an explicit
weight license; its weights remain downloaded local assets and are not committed
or represented as Apache-2.0. Source revisions and SHA-256 checks are pinned in
`apps/worker/scripts/prepare_head_models.py`; the export manifest records local ONNX hashes.

## Doorway and direction

The cyan box is a **manually placed fixed passage reference**, not a learned
door-leaf prediction. The physical doors swing; they should not move the counting
boundary. Yellow marks the proposed crossing line and its confirmation buffer.
The sample config places the line around y=0.28 of the camera image.

This geometry is provisional. `inside="positive"` is a placeholder, and the
service does not treat a TOML default as saved calibration. A saved SQLite
calibration for the **same detector backend** takes precedence over TOML. Person
and head calibrations are stored separately: the first switch to heads blocks
counting until its boundary is explicitly saved, while preserving the old person
calibration for rollback. Review it in the dashboard after changing
camera position or switching from body centers to head centers. Stills cannot
establish travel direction, tracker stability, duplicate counts, or missed passes.

Before an attendance session, record a controlled 1–2 minute test from the final
mount: several full walks each way, a pause, a reversal, two people together, and
door opening/closing. Compare complete crossing events against manual counts.
Heads need to remain visible on both sides of the buffer; these frames clip heads
at the image edges, so mounting/framing may limit accuracy regardless of the model.

## Reproduce the still evaluation

Prepare weights on a development machine; the server does not need PyTorch:

```sh
uv venv local/model-eval --python 3.12
uv pip install --python local/model-eval/bin/python \
  ultralytics==8.4.213 onnx==1.23.2 onnxruntime==1.32.0
local/model-eval/bin/python apps/worker/scripts/prepare_head_models.py
uv run python apps/worker/scripts/evaluate_stills.py \
  --config apps/worker/config/head-server.example.toml \
  --input local/head-evaluation/frames \
  --output local/head-evaluation/onnx \
  --annotations local/head-evaluation/annotations.json
```

The supplied screenshots, manual annotations, model sweeps, images, and reports
are under ignored `local/head-evaluation/`. They are not committed. The evaluator
can run without annotations to render other explicitly provided stills. It refuses
to score a supplied annotation set missing an image rather than assuming it empty.
It exports images only when explicitly run; the live worker still retains only its
current in-memory JPEG and aggregate counts, with no image or detection history.

## Install on p-attendance

### Deployed server benchmark

The Xeon X5650 server reproduced all four reference heads and zero extra boxes
on the six supplied examples. At the deployed 416-pixel input, mean matched IoU
was 0.871 and median inference was 989 ms/frame. This remains a development-set
result. The worker used about 206 MiB shortly after starting, within its existing
2 GiB service cap. The 640-pixel version took roughly 2.4 seconds/frame.

8-bit experiments lost heads and were **not enabled**. The selected smaller
full-precision graph retained the six-frame result. Its secondary model is the
same pinned YOLOv8n checkpoint exported with dynamic spatial dimensions:

```sh
local/model-eval/bin/python apps/worker/scripts/prepare_head_models.py --dynamic --input-size 512
```

The export's 512-pixel example shape is dynamic; production inference uses 416.
The deployed secondary ONNX SHA-256 is
`8b78edd9332390bd3f45d8e3ad03e02e313a998900f3b00d60b449784f02fa97`.
The primary SHA-256 is unchanged. Production artifact hashes are recorded in
`local/models/head-models-dynamic-manifest.json`.

The server's previous source, config and a SQLite snapshot are preserved under
`local/head-backups/20261115T215502Z/`. `local/head-release-deployment.json` records
the installed file hashes and backup location. Neither credentials nor the camera
transport nor the public dashboard deployment were changed.

One frame per second may miss fast crossings. The installation is useful for
preview and further testing; do not infer validated counting accuracy from it.
The preferred 4+ fps rate has not been achieved on this server under measured load.

### Reinstallation and rollback

Use the existing `/proj/attendance/attendance-camera` checkout and
`attendance-server.service`; no new public service or infrastructure is needed.
The new Python files require no production dependency changes.

1. Check the server's current checkout and active session before updating. Back up
   the existing source and private `local/server.toml` for rollback.
2. Copy the changed Python source plus `deepghs-n.onnx`, `v8n-head-dynamic.onnx`, and
   `head-models-dynamic-manifest.json` into the project account's `local/models`. Verify
   the transferred artifacts against the manifest hashes.
3. Benchmark the head detector as `p-attendance` on that server. Target at least
   4 processed fps; do not assume the development Mac's speed transfers to Xeon.
   Inference must also fit the existing 2 GiB service cap. If it cannot keep up,
   revisit model/input size against independent examples before relying on counts.
4. Merge the detector/model/head settings from `apps/worker/config/head-server-cpu.example.toml`
   into private `local/server.toml`, preserving database, credentials, camera
   transport, allowed hosts, and existing service ports. Do not overwrite server.env.
5. Restart the existing worker, verify fresh status and an annotated preview through
   the existing authenticated dashboard, then calibrate and run the controlled test.
   Switching detectors invalidates previously validated center geometry and needs
   a new calibration check even if SQLite already contains a saved boundary.
6. Roll back by restoring the prior source/config and restarting the same worker.

SSH signing recovered before deployment. Live camera operation and counting
validation remain pending because the video source is disconnected.
