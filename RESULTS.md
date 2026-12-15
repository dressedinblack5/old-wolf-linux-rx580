# Results: one-variable A/Bs against best config (run-56)

Baseline for every row is the run-56 best config (see README). Numbers are matched-bucket
(1500-2500 draws) medians unless marked post-burst (`t>=2min`). "Rejected" = did not beat
run-56 and was not synced to persistent config. Source-built patches were staged separately,
tested, and fully reverted when rejected; the proven prebuilt binary was never overwritten.

## Baseline and drift

| Run | What | Numbers |
|---|---|---|
| run-56 | Best config baseline | fps 16.3, frame 61.5 ms, prep 41.1, copies 17.1, GPU 0.1, copyback 14.8, heap 3.7, present wait 15.8, thin 110.7, flips 104 (2.54/world); FG 15.9 in-between/s @ 1.4 ms GPU (~32.2 presented fps). Post-burst: fps 16.5, frame 60.5, prep 41.0, copies 17.1 |
| run-65 | Best config rerun (drift check) | matched fps 14.3, frame 69.8, prep 46.9, copies 21.7, flips 200 - same config, heavier scene mix; +-1-2 fps is noise |
| run-78 | Best config verification | post-burst fps 14.6, frame 68.5, prep 44.2, copies 19.6, flips 128 |
| run-87 | Fresh-start launch after save-progression reset (settings/cache kept) | FG active, 36 patch lines, no crash; progression dirs moved to a dated local archive, not deleted |

## Rejected levers (env, on proven prebuilt)

| Run | Change vs best | Verdict | Key numbers |
|---|---|---|---|
| 57 | `VICTORY_HEAP_PASS_LITE=1` | rejected | inconclusive/slightly worse; feature already ON via fps-wave |
| 58 | `VICTORY_SUBMIT_FRAMES=0` | rejected | submit work improved but present wait worsened 15.8 -> 50.8 ms |
| 59 | `VICTORY_INDIRECT_BATCH8=1` | rejected | no-op (already ON); worse sample |
| 60/61 | `ENABLE_VKSUMI=1` (Goverlay color-grading layer) | rejected | layer proven attached (environ + mapped lib + attached log line); telemetry did not beat run-56; not default-enabled |
| 62 | `VICTORY_JOIN_LISTS=96` | rejected | fps 14.7, flips 7.06/world; joining lists did not help |
| 63 | `VICTORY_THIN_THREADS=3` | rejected | no matched win recorded; not synced |
| 64 | `VICTORY_MESH_PACKED=1` | rejected | fps 13.3, copyback 23.9 |
| 66 | `VICTORY_EMU_INDEXED=1` | rejected | mesh counts smoother (indexed 629, corner 0, flushes 35.5) but fps 14.2, FG worst worse, flips higher |
| 67 | `VICTORY_TEX_PACE=1` | rejected | fps 13.8, texture-refresh p90 30.6 ms |
| 68 | `VICTORY_PIPELINE_WORKERS=12` | rejected | workers proven =12 in log; fps 14.5, flips 3.24/world |
| 69 | `VICTORY_HEAP_RECHECK=0` | rejected | flips suppressed to 0 but user-visible missing/glitch textures; fps 12.9, prep 54.4 |
| 70 | `VICTORY_INDIRECT_BATCH8=0` | rejected | truly off (wave `gpu_off` lists it) but worse: fps 14.4, flips 12.5/world |
| 71 | `VICTORY_RENDER_SCALE=1.0` | rejected | fps 13.9, flips 4.81/world |
| 72 | `VICTORY_HEAP_PASS_LITE=0` | rejected | fps 13.3, flips 7.94/world |
| 74 | `VICTORY_WINDOW_IDLE_MS=2000` | rejected | post-burst fps 14.8 vs 16.5 |
| 75 | `VICTORY_NONLASTING_WAIT_MS=16` | rejected | fps 12.9, flips 3.19/world |
| 77 | `VICTORY_TEXPAR=1` | rejected | heap passes 49.8 ms, fps 9.6 |
| 81 | `VICTORY_PSO_FAST_WAIT=0` | rejected | fps 14.5, flips 8.59/world, FG overall worst 166.3 ms |
| 82 | `VICTORY_CPU_PROFILE=1` | rejected | fps 12.4, prep 62.7, flips 5.44/world |
| 83 | `VICTORY_WIDE_THREADS=4` (short) | inconclusive | bucket n=3, burst-poisoned sample; superseded by run-95 proper retest |
| 86 | `VICTORY_JOIN_PARTS=8` | rejected | fps 14.5, prep 47.1, present wait 19.6, flips 3.67/world |
| 88 | `VICTORY_RENDER_SCALE=0.85` | aborted | partial sample, worse trend; superseded by run-89 |
| 89 | `VICTORY_RENDER_SCALE=0.85` | rejected | post-burst fps 13.9, flips 4.86/world |
| 90 | `VICTORY_AMBIENT_SETTLE=600,6` | rejected | post-burst fps 15.1, flips worse/sample |
| 91 | `VICTORY_AMBIENT_SHADE=0.5,0.6` | rejected | post-burst fps 14.5, flips worse/sample |
| 95 | `VICTORY_WIDE_THREADS=4` (proper, 88 world samples) | rejected | fps 14.1 vs 16.3, prep 47.0 vs 41.1, copies 20.9 vs 17.1, present p95 107.5 vs 93.1, thin 131.2 vs 110.7; flips/world 2.27 vs 2.54 was the only non-worse metric. Extra wide worker = more contention on a saturated CPU |

## Rejected levers (source-built patches, staged binaries, all reverted)

| Run | Patch | Verdict | Key numbers |
|---|---|---|---|
| 76 | `VICTORY_THIN_CHUNK=4096` (thin hand-over chunk 1024 -> 4096) | rejected | pieces median down 247.0 -> 193.6 but matched fps 12.4, flips 184 |
| 79 | `VICTORY_THIN_CHUNK=256` | rejected | fps 13.9, flips 3.47/world; more hand-overs did not help |
| 80 | Texture recheck interval `[4,12,40,120,400] -> [16,48,120,400]` | rejected | fps 14.3, flips 98 (6.12/world) vs best 2.54/world |
| 85 | `VICTORY_RECHECK_DEBOUNCE=1` (defer aliased mismatches with looks<2 by 48 frames) | rejected | fps 14.6 (post-burst 15.1), flips 76 (4.47/world) |
| 92 | `VICTORY_PLACED_UAV_MIRROR=1` (placed-texture fallback to `texture_at` for unordered placed textures) | rejected | gate proven in environ but not-mirrored warnings unchanged: 15 lines, counter max 16384, every logged address `0x0`; fps 14.1, flips 6.75/world. Address fallback cannot fix address-0 views - needs owner-resource lookup |
| 94 | `VICTORY_VIEW_KEEP_FRAMES=256` (retain ListViews longer, default 64) | rejected | post-burst fps 14.9 vs 16.5, heap 7.2 vs 3.7, flips 10.0/world vs 2.54 |

## Quality-tune test (skip-file `@tune`)

| Run | Change | Verdict | Key numbers |
|---|---|---|---|
| 93 | `@lod_scale=0.75` appended to skip file | rejected | tune proven applied (`constant_written=true`) but work went UP: post-burst fps 11.4 vs 16.5, draws median 3453 vs 1882, prep 55.8 vs 41.0, copies 25.7 vs 17.1. Lower lod_scale increased drawn work in this scene - opposite of the naive expectation |

`patch.txt` exposes 36 image offsets; only three are documented live tunes
(`@small_cull`, `@lod_scale`, `@veh_cut`). The persistent skip file carries no `@tune` lines.

## Never retry blindly (crashes / broken visuals observed)

- `VICTORY_CARD_ALL=1`, `VICTORY_CARD_BUFFERS_OVER_LINE=1` - double-free/realloc crash.
- `VICTORY_GUARD_LATER=1` - black screen.
- `VICTORY_PORT_DESCRIPTORS=1` - dark world, fallback writer reported.
- `VICTORY_FRAME_VIEW_CACHE` / `TABLE_CONTENT_DEDUP` / `VIEWS_FAST_KEY` standalone env trio crashed in early testing - note some view features are already ON in the current build via fps-wave; do not toggle blindly.
- Kind-7 FidelityFX upscaler at 720p output: slower/crash-prone on RX 580 in this stack; title kind-6 2/3 stays best.

## Micro-stutter / texture audit (run-56 unless noted)

- Present windows: p50 median 57.2 ms, p95 93.1, p99 102.7, longest 114.0; over-100 ms sum 300 across 54 windows.
- Submit: work median 41.8 ms (p90 59.2, max 428.3); present wait median 15.8 (p90 38.1, max 1081.7).
- Texture flips: 104, concentrated `0x893dfe000` x43 and `0x893000000` x28 (17 unique addresses).
- Not-mirrored placed UAV: counter saturates at 16384 (`times_max`), all logged addresses `0x0` - writes through those views are lost (code path returns null with "writes through it are lost").
- Unknown pipeline creation: slots `0x1c8` and `0x218`, 29 log lines in run-56, call counter max 16384; title proceeds without those pipelines. Dispatch dropped without host pipeline: only 1.
- Null-view census max 0 in best run - not the primary suspect.
- VRAM census: budget median 7639 MB, in use 6202 MB, shared 4108 MB, over-line 0, alive textures median 84,278 / 2922 MB - memory pressure is not the limiter at TEXTURE_MAX=256.
- Log-watcher overhead checked and dismissed: replaying the same parsers over the full 20,506-line run-56 log took 61 ms total.

## Frame generation (same-card, measured)

- `VICTORY_IGPU_FG=2`, device `same`: adapter `Radeon (TM) RX 480 Graphics`, 1280x720, hierarchical flow.
- Run-56: 15.9 in-between frames/s at 1.4 ms GPU each (~22 ms/s, ~2.2% GPU) -> ~32.2 presented fps from 16.3 base.
- FG pacing: avg median 30.8 ms, worst median 89.4 ms, fallback 0.9%, repeated 0.0%.
- FG does not improve base fps, CPU prep, or input latency. It only inserts presented frames.
- Title frame interval is 33.333 ms (setting 30 fps, display 60, divisor 2). Not binding at ~16 fps base; it would cap/sim-step at 30 fps if base ever exceeded 30.

## Resolution / upscaler notes

- Output modes available: 1280x720, 1664x936, 1920x1080, 2560x1440, 3840x2160. Minimum output is 720p.
- Kind-6 (title's own) 2/3 scale is the default and the fastest. `VICTORY_RENDER_SCALE` below 2/3 is clamped by `max(2/3, scale)` - it cannot lower the largest render; 1.0 tested worse (run-71).
- Kind-7 FidelityFX scale 0.5 is unsafe (jitter phase 0 division in source); FSR at 720p output was slower/crash-prone historically on RX 580 here.

## Goverlay (preserved knowledge, not in best config)

`~/.config/goverlay/goverlay.conf` enables UI modules (vkBasalt, ReShade, vkSumi, OptiScaler,
DlssEnabler, HelixSR, LsfgVk, Mako, Afmf, PostProcessing, Upscalers, FrameGeneration), and implicit
Vulkan layer libraries are installed behind env gates (`AFMF_ENABLE=1`, `ENABLE_VKBASALT=1`,
`ENABLE_LSFGVK=1`, `ENABLE_MAKO=1`, `ENABLE_MAKO_SPATIAL_SCALING=1`, `VKNEMU=1`, `ENABLE_VKSUMI=1`).
Best config exports none of those gates. Only `ENABLE_VKSUMI=1` was proven attached (runs 60/61)
and it did not beat best telemetry. OptiScaler/HelixSR/ReShade/DlssEnabler are DLL/file mods and
are absent from the game directory (no `WINEDLLOVERRIDES` wired).
