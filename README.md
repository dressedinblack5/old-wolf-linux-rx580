# Old Wolf on Linux — RX 580 Benchmark Analysis

Benchmark analysis of GTA VI (Xbox Series S build) running on Linux through
[Old Wolf](https://github.com/bymsec/victory-rx580) (v0.3.5) on an AMD Radeon RX 580 8 GB.
Companion documents: [RESULTS.md](RESULTS.md) (full A/B table) and [PROOF.md](PROOF.md)
(hashes and log excerpts). No game files or binaries are distributed.

| Field | Detail |
|---|---|
| Platform | Linux — CachyOS, kernel `7.3.8-1-cachyos` |
| Runtime | Old Wolf v0.3.5 (`victory.exe`) under Heroic + GE-Proton-latest + umu 1.4.3, ntsync |
| Reference run | run-56 (best configuration; see Configuration under test) |
| Test date | 2026-12-15 |
| Upstream | https://github.com/bymsec/victory-rx580 |

## Executive summary

- **Result:** GTA VI is playable on Linux on this hardware — 16.3 fps base rate
  (matched-scene median), 16.5 fps after warm-up, at 1280x720 output with the title's
  2/3 internal scale (~853x480 render target).
- **Frame generation:** same-card frame generation (FG) raises the presented rate to
  ~32.2 fps at a cost of 1.4 ms GPU time per generated frame. It does not change the
  base rate, CPU preparation time, or input latency.
- **Bottleneck:** CPU-side command translation and submission, not GPU execution
  (GPU time ≈ 0.1 ms/frame; see CPU bottleneck breakdown).
- **Alternatives tested:** ~35 one-variable alternatives (runs 57-95) plus later
  batches (runs 104-147) were measured against reference configurations. Only
  fps-neutral quality/sync features were adopted (ambient floor 0.30, ANISO=16,
  table content dedup); all are documented with numbers in RESULTS.md.

## Test environment

| Component | Specification |
|---|---|
| GPU | AMD Radeon RX 580 8 GB (Polaris 10, device `0x67df`) |
| CPU | AMD Ryzen 5 4600G (6 cores / 12 threads) |
| Memory | 16 GB RAM + 15 GB zram (below upstream's 32 GB recommendation; still runs) |
| Operating system | CachyOS (`7.3.8-1-cachyos`, CPU governor `performance`) |
| Runtime stack | Heroic + GE-Proton-latest + umu 1.4.3 + ntsync (`WINENTSYNC=1`, esync/fsync off) |
| Display | 1280x720, windowed |
| Upstream build | Old Wolf v0.3.5 prebuilt, SHA-256 `5233c4a8c659782ac9529ff884d6f624535226896ffd3fac6c6b5b5072ae8c55` |
| Game binary | SHA-256 `e95020b2fa4a721db3df59fdecf75621730ac559d8835252f6c3b658d5a08993`, 120,181,760 bytes |
| Binary patch | `VICTORY_PATCH`: 36/36 sites byte-verified against this binary |

## Configuration under test

Reference configuration (full export list: `tools/best-env.sh`):

| Variable | Value | Notes |
|---|---|---|
| `VICTORY_OUTPUT` | `1280x720` | Output resolution |
| `VICTORY_UPSCALER` | `6` | Title's own 2/3 scale; internal render ~853x480 |
| `VICTORY_IGPU_FG` / `_DEVICE` | `2` / `same` | Same-card frame generation |
| `VICTORY_THIN_THREADS` | `2` | Translation workers |
| `VICTORY_LAND_THREADS` | `1` | Landing workers |
| `VICTORY_JOIN_PARTS` | `16` | Submission join window |
| `VICTORY_TEXTURE_MAX` | `256` | Largest texture size (L0) |
| `VICTORY_CARD_BUFFERS_MB` | `1024` | Card buffer budget |
| `VICTORY_RELAY` / `VICTORY_CARD_STEPS` | `2` / `2` | Relay/copies profile |
| `VICTORY_SKIP_MOVIES` | `1` | Presentation movies skipped |
| `VICTORY_PANEL` | `0` | On-screen panel disabled |
| `VICTORY_XMA_PRIORITY` / `VICTORY_XMA_REFILL` | `1` / `1` | Audio on, prioritised |
| `VICTORY_AMBIENT_FLOOR` | `0.30` | Ambient light floor (shadow readability) |
| `VICTORY_ANISO` | `16` | Minimum anisotropy for material samplers |
| `VICTORY_TABLE_CONTENT_DEDUP` | `1` | Content-addressed descriptor-table reuse |

No `VICTORY_RENDER_SCALE` is set (1.0 and 0.85 were both measured worse; see RESULTS.md).

## Methodology

1. **Sampling.** Per-frame metrics were taken from the runtime log. Frame-rate samples
   with at least 1,000 draws/frame were collected; run-to-run comparisons use the
   matched bucket of 1,500-2,500 draws/frame to compare like scenes.
2. **Statistics.** Reported figures are medians over bucket samples unless marked
   post-burst. Base frame rate and FG-presented frame rate are always reported
   separately.
3. **Warm-up exclusion.** The first ~2 minutes are dominated by shader/pipeline cache
   population (cache hits rise 7 → 2431; first binds are concentrated in minutes 0-2)
   and were excluded from decisions. Post-burst figures (`t >= 2 min`) are reported
   alongside full-run medians.
4. **Repeatability.** The reference configuration was re-run unchanged (run-65,
   run-78) to bound scene variance. Differences within ±1-2 fps are treated as noise;
   a configuration change is adopted only on a matched/post-burst win.
5. **Configuration verification.** The `fps-wave defaults` log line was treated as
   ground truth for which features were live (many `=1` environment tests are no-ops
   because the feature is already on by default), and the live process environment
   (`/proc/<pid>/environ`) was read back to confirm variable delivery.
6. **Tooling.** All tables were produced with `tools/compare-logs.py`
   (`compare-logs.py baseline.log candidate.log`): matched-bucket medians plus FG
   pacing, present-time percentiles, submit work, translation calls, mesh/indirect
   counts, texture flips, cache state, and fps-wave flags.
7. **Bench v2 protocol (runs 104+).** Frozen save snapshot restored per run;
   polling stops at >=30 post-warmup world samples (60 s warmup excluded)
   and >=180 s elapsed; a short scripted input route runs once the world is
   live; each run archives a metadata sidecar (binary SHA-256, env diff,
   source git rev/diff hash, memory minimum). Runs with MemAvailable
   minimum <=512 MB or non-ok exit status are invalid.
8. **Decision rules.** Primary metric is the warmup-excluded matched-bucket
   FPS median (parse2) with its bootstrap CI; all-world FPS is secondary
   (scene-draws covariate reported alongside). A lever is kept only if its
   delta exceeds max(0.5 fps, 2x control-pair sigma ~ 1.7 fps bucket), flips
   per world do not worsen, gate lines/environ verify activation, and — for
   quality levers — the change is visually confirmed. Winners get a
   confirmatory interleaved pair before syncing where practical.
9. **V2 baseline pair (frozen best, runs 137/140).** Bucket FPS 15.2
   (CI 14.1-16.6, n=8) and 16.4 (CI 15.1-16.9, n=11) — overlapping, sigma
   ~0.85 fps; all-world medians differ more (13.8 vs 16.9) because routed
   scenes differ (median draws 2,843 vs 1,499).

## Results

Reference run (run-56), matched bucket, medians:

| Metric | Value |
|---|---:|
| Base frame rate | 16.3 fps |
| Frame time | 61.5 ms |
| Frame preparation | 41.1 ms |
| — of which copies | 17.1 ms |
| — of which copying back | 14.8 ms |
| — of which heap passes | 3.7 ms |
| GPU execution | 0.1 ms |
| Present wait | 15.8 ms |
| Thin translation (all threads) | 110.7 ms |
| Texture flips | 104 total (2.54/world sample) |
| Presented rate (base + same-card FG) | ~32.2 fps |

Post-burst (`t >= 2 min`): 16.5 fps, 60.5 ms frame, preparation 41.0 ms, copies 17.1 ms.

### Frame generation (same-card)

| Metric | Value |
|---|---:|
| In-between frames generated | 15.9 /s |
| GPU cost per generated frame | 1.4 ms (~2.2% of GPU time per second) |
| Pacing, average (median) | 30.8 ms |
| Pacing, worst (median) | 89.4 ms |
| Pixel fallback rate (median) | 0.9% |
| Repeated frames (median) | 0.0% |

Frame generation inserts presented frames only; it does not improve the base rate,
CPU preparation, or responsiveness.

### CPU bottleneck breakdown

| Component | Median | Notes |
|---|---:|---|
| Thin translation (all threads) | 110.7 ms | 18,918 calls, 247 pieces, 2 workers |
| Submit preparation (work) | 41.8 ms | 15.8 ms of this time is present wait |
| Frame preparation (per frame) | 41.1 ms | Copies 17.1 ms, copyback 14.8 ms, heap 3.7 ms |
| Texture refresh (all threads) | 4.9 ms | p90 12.3 ms |
| GPU execution | 0.1 ms | Card is idle behind the CPU for most of the frame |

Components overlap (all-thread translation vs. per-frame preparation) and are not
additive. Two further findings from the audit: texture "flip" re-uploads concentrate
on two addresses (`0x893dfe000` ×43, `0x893000000` ×28), and placed-UAV mirroring
saturates at its 16,384 counter with every logged address `0x0`. Unknown
pipeline-creation slots `0x1c8`/`0x218` return `E_NOTIMPL`; the title proceeds without
those pipelines. Full audit detail is in RESULTS.md.

## Variance and limitations

- **Single system, single game build** (hashes above). Results will differ with more
  RAM (upstream recommends 32 GB + pagefile on Windows), a faster CPU, or a newer
  runtime build.
- **Scene dependence.** The matched bucket reduces but does not eliminate variance:
  unchanged-configuration reruns measured 14.3 fps (run-65, matched) and 14.6 fps
  post-burst (run-78) against the 16.3 / 16.5 fps reference.
- **Warm-up.** The first minutes (shader-cache population, ~3 fps) are not
  representative and are excluded above; a cold start needs sustained play to reach
  the reported figures.
- **Not measured.** Input latency, power/thermals, and quantitative visual quality.
  Visual correctness was assessed during interactive sessions only.
- **Memory.** At `TEXTURE_MAX=256` the VRAM census (budget median 7,639 MB, in use
  6,202 MB, zero over-line) indicates memory capacity is not the limiter in this
  configuration.

## Companion documents

- [RESULTS.md](RESULTS.md) — every A/B run (57-147): change, verdict, key numbers;
  plus the never-retry list (crashes/black-screen configurations), recorder
  and output-clamp infra notes.
- [PROOF.md](PROOF.md) — SHA-256 hashes and verbatim run-56 log excerpts.
- `tools/compare-logs.py` — matched-bucket log comparison used for all tables above.
- `tools/parse2.py` — bench-v2 parser (60 s warmup exclusion, IQR/bootstrap CI,
  all-world medians) used for runs 104+.
- `tools/best-env.sh` — reference-configuration environment exports (paths are
  placeholders to adapt).

## Disclaimer

Measurements and configuration notes only. No game files, no executables, no modified
binaries are distributed. You need your own legally owned copy of the game, same as
upstream requires.
