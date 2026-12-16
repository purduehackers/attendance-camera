# Overhead head detection

## HD camera profile and earlier live checks

The mounted camera uses the [live profile](../../apps/worker/config/head-live.example.toml)
and the dynamic wesjos YOLOv8n weights. The source file
`local/models/v8n-head-dynamic.onnx` has SHA-256
`8b78edd9332390bd3f45d8e3ad03e02e313a998900f3b00d60b449784f02fa97`.
The export command in the November benchmark below produces dynamic inputs.
The server uses the [optimized graph](#skipping-unused-box-calculations).
ONNX Runtime handles inference in both modes.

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

The current [worker profile](../../apps/worker/config/head-live.example.toml)
scales a 640×480 frame directly to 128×96. Each dimension divides by five,
so no cropping or padding is necessary. This halves the model input area
from 192×128. It preserves the original preview and maps head boxes back to
that frame. The model, detection threshold, minimum head size, tracker and
crossing configuration stay the same. HD keeps its 224×128 input.

The primary inference job uses six ONNX threads. The worker calls the detector
directly when there is only one job. This eliminates a queue handoff on
each frame. The capture thread, bounded buffer and viewer remain independent.
The benchmark sweeps on phack.sh included different numbers of concurrent
frames, ONNX threads, thread spin times, CPU affinity and static shapes.
With the scheduler free to use either socket, five threads gave a good
balance of latency and CPU use. Keeping six threads on six physical cores
sharing the same socket improved the longer replay. The
[phack.sh CPU settings](Server.md#models-and-performance) apply to the
worker only.

### Skipping unused box calculations

The [exporter](../../apps/worker/scripts/gate_head.py) verifies the pinned
graph and weights, then runs classification before box regression. At each
scale, a maximum class logit below −2 means every probability is below
0.12. The worker accepts thresholds of 0.15 or higher. That scale can
skip box regression. A frame with no score at or above 0.15 skips box
decoding too. Coordinates below 0.15 are unspecified in this export.
The sparse export gathers only locations with a score of at least 0.15
in any batch member, decodes their box distances and scatters the results
back in the original order. It preserves every score. The live threshold
stays at 0.30. The weights, precision, framing and tracking stay the same.

The worker also checks whether the area shared by all candidate boxes
exceeds half the area of their enclosing rectangle. If so, every pair
exceeds the suppression threshold and a unique top score wins. Ties,
separate heads and ambiguous overlaps use the normal Supervision NMS path.

Build once on a development machine with the pinned source available.
The script refuses to overwrite files. With the source above and ONNX
1.23.2, the SHA-256 of the deployed file is
`480133e114a965f05082bf535bb82bee711a2520c09f49064a1e55b75455f448`.

```sh
uv run --no-project --with onnx==1.23.2 python apps/worker/scripts/gate_head.py --sparse \
  local/models/v8n-head-dynamic.onnx local/models/v8n-head-sparse.onnx
uv run --with onnx==1.23.2 python apps/worker/scripts/verify_head_export.py \
  local/models/v8n-head-dynamic.onnx local/models/v8n-head-sparse.onnx
sed 's/v8n-head-dynamic.onnx/v8n-head-sparse.onnx/' \
  apps/worker/config/head-live.example.toml > local/test-sparse.toml
uv run python apps/worker/scripts/benchmark_quality.py local/head-evaluation/frames \
  --annotations local/head-evaluation/annotations.json --config local/test-sparse.toml \
  --baseline apps/worker/config/head-live.example.toml --require-identical
```

Check each target host and thread count on identical inputs. After verifying
the export, change only `model_path` in the private worker configuration to
`local/models/v8n-head-sparse.onnx`. Preserve the original model for rollback.
The worker needs no ONNX export dependencies. Omit `--sparse` to rebuild
the preceding `v8n-head-gated.onnx` version.

### Quiet server replays

On December 15 we alternated the preceding worker and the new worker on
phack.sh. Each run used 6,750 identical H.264 inputs at 640×480 and 90 fps,
the service's CPU affinity, an active JPEG viewer and a temporary database.
Delay starts at scheduled packet delivery and includes decoding, queueing,
detection, tracking and counting. The Pi and browser were outside this test.

| Worker, 75 seconds each | Median | p95 | Inputs under 10 ms | Switches to parallel |
| --- | ---: | ---: | ---: | ---: |
| Previous | 7.420 ms | 17.457 ms | 90.43% | 3 |
| Sparse, staged | 6.740 ms | 8.124 ms | 99.02% | 2 |
| Previous | 7.355 ms | 9.453 ms | 95.63% | 2 |
| Sparse, installed | 6.735 ms | 8.183 ms | 98.93% | 2 |

The four runs had identical input and result hashes and zero skipped
frames. Across 13,500 inputs per version, 93.03% finished in under 10 ms
before the update and 98.98% after. This percentage varies with host
load. In two earlier quiet runs the previous worker achieved 96.49% and
96.30%. The installed worker's p99 was 10.468 ms and the maximum was
84.197 ms. It used 2.86 CPU cores on average.

The previous worker spent at least two seconds in parallel even after a
brief slowdown. The updated worker spent 41 and 44 frames in parallel
across two switches per run. The staged worker kept all 2,160
frames in a separate 24-second test with a 450 ms delivery stall. Its last
second returned to 6.8 ms median. The 1080p30 replay processed all 360 frames
at 14.255 ms median and 16.835 ms p95.

With one and six threads, the sparse export reproduced all raw scores and
1,948 eligible boxes on 360 server inputs. The worker matched the previous
boxes, scores, tracking centers and counts on the 763-frame suite below.
This checks equivalence on the test set. Accuracy on new footage remains
unmeasured.

### Slow frames on the shared server

Use `--trace local/replay.csv` with a single replay configuration and a
new filename. The benchmark keeps timings in memory and writes one row
per processed frame at the end. The CSV has no camera images. Check
`skipped` in the JSON as well. A skipped input still counts against the
percentage under 10 ms.

Each row records the scheduled packet time, delivery and decode, conversion
and queueing, the model call, and the remaining time through ordered tracking
and counting. The final stage includes any wait for earlier results.
`caller_cpu_ms` covers just the calling thread. The other ONNX threads
also consume CPU. Use the CSV's `mode` for the detector that ran on each
frame. The JSON's `fallback_active_frames` measures state after each result
and includes the primary call that triggered a switch.

In a 65-second 90 fps replay with switching disabled, 117 of 5,850 inputs
took at least 10 ms. Queueing accounted for the largest increase on 89,
detection on 27 and a late wake-up on one. Of those 117, 97 were due
during or near five short CPU bursts from another service. Its peak demand
reached 18–22 logical CPUs on a 24-CPU host. To correlate traces with
host load we sampled service CPU counters about every 20 ms, grouped
samples above five CPUs within 60 ms of each other, and included the
15 ms before and 180 ms after each burst to cover sampling and recovery.
These windows help diagnose interference. Every input stays in the score.

The previous schedule could extend an isolated stall by two seconds
after two nearby slowdowns. In one trace, all 190 calls during that
parallel interval missed 10 ms. The [recovery policy](Server.md#models-and-performance)
now increases the wait only after a failed retry. It preserves the
ordered queue, detector, thresholds, tracking and counting.

We also tested [pinning each primary thread](Server.md#models-and-performance)
to a distinct physical core. These 75-second tests used the sparse FP32
model, 640×480 input at 90 fps, motion and a JPEG viewer. CPU load varied.

| Schedule | CPU bursts | Median | p99 | Late inputs | Under 10 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Previous | 3 | 6.775 ms | 14.056 ms | 96 | 98.58% |
| Faster recovery | 5 | 6.802 ms | 15.572 ms | 104 | 98.46% |
| Pinned, CPUs 0–10 even | 2 | 6.781 ms | 9.507 ms | 55 | 99.19% |
| Pinned, CPUs 12–22 even | 3 | 6.869 ms | 10.232 ms | 77 | 98.86% |
| Faster recovery | 3 | 6.774 ms | 10.197 ms | 73 | 98.92% |
| Pinned, CPUs 0–10 even | 5 | 6.798 ms | 12.554 ms | 80 | 98.81% |
| Pinned, CPUs 0–10 even | 2 | 6.804 ms | 9.303 ms | 33 | 99.51% |

With the selected placement, 20,082 of 20,250 frames (99.17%) met the
target across three trials. Of 168 late frames, 106 overlapped the burst
windows. The share under 10 ms fell below 99% during the five-burst trial.
In earlier tests with a second service using several CPUs for seconds at
a time, faster recovery reached 95.05%. An intermediate policy that kept
the two-second hold reached 86.55% and 88.37% under heavier contention.
These are shared-host observations. A quiet average cannot guarantee the
deadline when other services are busy.

All eleven tuning replays, including the loaded trials, processed every
input and matched both hashes. The selected configuration matched all
763 comparison frames and the preceding 1080p30 replay's outputs (360
frames, 14.343 ms median). A forced switch exercised all four parallel
threads with the full six-CPU mask and returned to the primary detector.

**Post-deployment verification.** Two more replays of the installed
worker reached 98.31% and 98.43% under 10 ms. The pooled median was
6.819 ms, p95 was 8.713 ms and p99 was 10.336 ms. All 13,500 frames
were processed and the input and result hashes matched the trials.
Only 24 of 220 late frames ran in parallel. Of the 196 late primary
frames, the largest extra delay was in detection for 147, conversion
and queueing for 45, delivery and decoding for three and the remaining
ordered processing for one. These comparisons use typical stage times
of 5.1, 0.3, 1.0 and 0.5 ms respectively.

Of the 220 late frames, 64 overlapped the short CPU bursts described
above. Another workload overlapped 80 of the first run's 114 misses.
These are timing correlations. The server has no reserved cores. Across
all five trials on the selected CPU placement the share under 10 ms was
98.85%, with two trials above 99%. Treat the target as unmet.

### Shared server load

The December 15 evening tests found all 24 logical CPUs busy on phack.sh.
At 90 fps, a single slow call can make later frames queue up. The worker
now [switches schedules](Server.md#models-and-performance) when this
persists. Under contention it runs up to four single-threaded calls on
different frames. It preserves capture order for tracking and counting.
The CPU affinity and half-second capture buffer stayed the same.

| Evening replay with motion and a JPEG viewer | Analyzed / input | Median delay | p95 delay | Mean CPU cores |
| --- | ---: | ---: | ---: | ---: |
| Previous six-thread worker, VGA90, 25 s | 950 / 2,250 | 536.6 ms | 574.0 ms | 3.00 |
| Adaptive worker, VGA90, 24 s | 2,160 / 2,160 | 50.5 ms | 126.4 ms | 3.41 |
| Adaptive worker, VGA90, 450 ms stall, 24 s | 2,160 / 2,160 | 51.8 ms | 212.5 ms | 3.41 |
| Adaptive worker, 1080p30, 12 s | 360 / 360 | 93.9 ms | 118.9 ms | 2.88 |
| Installed adaptive worker, VGA90, 75 s | 6,750 / 6,750 | 47.8 ms | 73.2 ms | 3.40 |

The installed worker analyzed 89.95 fps including the final 32.8 ms drain.
Median detection plus tracking took 35.4 ms. The slowest server delay was
148.9 ms. The viewer received 5,609 previews while counting kept every
frame. No frame finished within 10 ms during this run. All tests used
an isolated worker and temporary database with the Pi offline.

With four fixed jobs, two nine-second runs of the original model had
median delays of 51.8 and 52.4 ms. The optimized graph gave 44.1 and
48.9 ms. Most of the gain over the overloaded six-thread worker came
from avoiding the queue. Other schedules had higher tail latency or
lost frames. Passing `--threads` or `--jobs` to the replay disables
automatic switching for fixed comparisons.

On phack.sh both thread counts reproduced the original boxes, scores,
tracking centers and counts exactly on 763 frames. The set includes 12
resized stills, 300 H.264 frames at three resolutions, 270 frames of
simulated crossings, 90 with two opposing heads and 91 near the edges.
The two 24-second replays also produced identical output hashes with
and without the stall. On the development Mac, changing thread counts
shifted some coordinates by up to 0.00019 pixels without changing any
matches or events. These checks all reuse the same six stills.

### Earlier December 15 latency measurements

Delay starts at scheduled H.264 delivery and ends after tracking and counting.
It includes decoding, image conversion and queue time. The API's
`inference_ms` includes only detection and tracking. Neither measures time
at the sensor, across the Pi network, or from the server to a browser.

| Replay on phack.sh with a JPEG viewer | Analyzed / input | Median delay | p95 delay | Mean CPU cores |
| --- | ---: | ---: | ---: | ---: |
| Previous VGA90, four jobs × one thread, 16 s | 1,440 / 1,440 | 33.9 ms | 37.9 ms | 3.34 |
| VGA90, one job × five threads, 60 s | 5,400 / 5,400 | 8.7 ms | 9.8 ms | 3.31 |
| VGA90, five threads unpinned, 75 s | 6,750 / 6,750 | 8.6 ms | 10.5 ms | 3.30 |
| VGA90, six threads on one socket, 90 s | 8,100 / 8,100 | 7.6 ms | 9.1 ms | 3.24 |
| Post-deployment VGA90, 75 s | 6,750 / 6,750 | 7.6 ms | 9.1 ms | 3.24 |
| Six threads with a 450 ms stall, 19 s | 1,710 / 1,710 | 7.6 ms | 165.4 ms | 3.19 |
| 1080p30, six threads on one socket, 12 s | 360 / 360 | 16.2 ms | 20.3 ms | 2.37 |

The 90-second replay produced 8,100 JPEG previews in an isolated process
with a temporary database. Detection and tracking took 6.4 ms at the median.
The slowest frame took 73.8 ms from scheduled delivery through counting.
On the run with a stall, latency peaked at 462.3 ms and returned to 7.0 ms
in the last second. These are measurements on a shared host, with occasional
delays longer than the 11.1 ms frame interval.

The post-deployment run used the installed files and private settings in an
isolated process under the same CPU affinity. All 6,750 frames were analyzed
and encoded for the viewer. Of all inputs, **97.91%** completed counting in
under 10 ms and **98.81%** within one frame interval. The worst delay was
66.2 ms. The Pi remained offline for these tests.

### Quality checks

We scored both profiles on the same six manually labeled stills and on
identical H.264 packets from those stills with horizontal motion and noise.
A match requires at least 0.5 intersection over union (IoU). A misplaced
box can produce both a missed label and an unmatched prediction.

| Server replay | Matches / labeled heads | Unmatched predictions | Mean IoU of matches |
| --- | ---: | ---: | ---: |
| VGA stills, previous profile | 3 / 4 | 1 | 0.830 |
| VGA stills, current profile | 4 / 4 | 0 | 0.841 |
| VGA motion, previous profile | 87 / 120 | 21 | 0.782 |
| VGA motion, current profile | 120 / 120 | 0 | 0.848 |
| HD motion, both profiles | 40 / 40 | 0 | 0.846 |

The motion samples repeat the same subjects. Results vary with the encoder
and platform. The Mac matched 119 of 120 on the new profile. A separate
local test shifted the central head up and back down over 9, 18, 36 and
72 frames per leg. Both profiles counted one exit then one entry each
time. These tests guide tuning. Check real crossings, partial heads, pairs,
framing and direction after the Pi comes online.

### Previous 192×128 profile

The preceding dynamic model uses 192×128 for a 640×480 feed. The 4:3
image occupies 171×128 pixels, with 10 pixels of left padding and 11
on the right. The worker removes a whole 32-pixel block of unused padding
without cropping the picture. HD stays at 224×128. At 90 fps a new frame
arrives every 11.1 ms.

On December 15 the earlier 192×128 profile processed 5,400/5,400 frames on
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

**Earlier implementation.** Four single-threaded jobs shared the model.
At most five results are outstanding. A 46-frame capture buffer absorbs
short bursts and evicts oldest frames if overloaded. Only the ordered
consumer updates tracking, counts, SQLite and preview metadata. Inference
time measures detection plus tracking for that image, excluding queue time.
The authenticated status API exposes `fps_limit`, `source_fps`,
`inference_jobs` and `inference_threads`. The source rate is stream metadata.
Use changes in the frame counters to measure actual throughput.

Before trimming the padding, the production implementation processed
5,400/5,400 frames with 38.0 ms median delay, 42.6 ms p95 and 3.72 CPU cores
on average. The last three results drained in 30 ms. The same worker
processed 300/300 at 1080p30 with a 450 ms stall. A post-deployment isolated
VGA90 replay using the original configuration and a 450 ms stall processed
3,600/3,600 in 40.03 s. All replays used temporary databases.

A separate authenticated WebSocket test through the private Bun and Caddy
path received 1,801 packets at 89.8 fps. Five intermediate previews were
skipped and the worker reported zero analysis skips. A slow viewer may miss
previews while counting continues. This measurement excludes public internet
delivery and browser rendering.

Benchmark the current worker with the model and the original stills available.
For the same CPU placement on phack.sh, run the benchmark in a shell started
with `taskset -c 0,2,4,6,8,10 bash` after verifying the socket layout.
Compare the median and p95 delay alongside `input_under_10ms_pct` and
`input_within_frame_interval_pct`. Both percentages use every input frame
as the denominator, including any skipped frames. The second uses the
source frame interval, which is 11.1 ms at 90 fps. Compare
`packets_sha256` and `results_sha256` across runs of the same duration
to check the input bytes and the outputs supplied to the counter.
Use the sparse profile created above or the installed `local/server.toml`.

```sh
benchmark_attendance_vga() {
  OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 uv run python apps/worker/scripts/benchmark_pipeline.py \
    local/head-evaluation/frames --width 640 --height 480 --fps 90 --motion "$@"
}
benchmark_attendance_vga --config local/test-sparse.toml --seconds 75
benchmark_attendance_vga --config local/test-sparse.toml --seconds 75 --trace local/replay.csv
benchmark_attendance_vga --config local/test-sparse.toml --seconds 24 --burst-ms 450
benchmark_attendance_vga --config local/test-sparse.toml --jobs 1 --threads 4 5 6 --seconds 15

# Optional comparison against a saved pre-tuning profile on identical packets.
uv run python apps/worker/scripts/benchmark_quality.py local/head-evaluation/frames \
  --annotations local/head-evaluation/annotations.json --config local/test-sparse.toml \
  --baseline local/previous.toml --require-identical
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
