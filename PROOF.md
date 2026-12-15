# Proof of work

Verifiable artifacts behind the claim in the README: **GTA VI actually plays on Linux on an
RX 580** (Xbox Series S build via Old Wolf v0.3.5 under Heroic/GE-Proton on CachyOS).

## SHA-256 hashes

| Artifact | Size | SHA-256 |
|---|---|---|
| `victory.exe` (Old Wolf v0.3.5 prebuilt, from upstream) | 15 MB | `5233c4a8c659782ac9529ff884d6f624535226896ffd3fac6c6b5b5072ae8c55` |
| `game_scarlett_master.exe` (local Series S copy) | 120,181,760 bytes | `e95020b2fa4a721db3df59fdecf75621730ac559d8835252f6c3b658d5a08993` |
| `run-56.log` (best-config evidence log, uncompressed) | 5.9 MB | `1a232ab9be62d8170ff2d1a0e402d65fa7d9c1f38dfbef078dd762db0e09883d` |
| `run-56.log.gz` (same log, gzip -9, for issue attachment) | 635 KB | `cf349f8be07710f4d261bbd0cdbd62739be47bdeb0b61aa364607aa32288834e` |

During testing, local evidence backups of the run-56/run-55/run-65 logs were kept with a
`SHA256SUMS.txt` manifest (not published). The hashes above are the published reference:
anyone holding `run-56.log.gz` from issue #152 can confirm it is the exact log analyzed here.

## What run-56 proves, in its own log lines

Verbatim excerpts from `run-56.log` (ANSI color codes stripped; these lines contain no local
paths). Timestamps are the test machine's UTC log clock.

Patch verification - 36 applied patch sites (counted in log: `grep -c 'patch\s*0x'` = 36).
First site verbatim:

```
patch          0x28d0d60: [ff, c9, f7] -> [31, c0, c3]
```

fps-wave defaults (ground truth for which features were live - see README Methodology):

```
2026-12-15T05:07:17.131384Z  INFO victory_gpu::switch: fps-wave defaults ON (VICTORY_FPS_WAVE=0 to turn off): master=ON cpu=ON (28/28) gpu=ON (5/5) host=ON (3/3) | cpu=[page_map_aside, take_unlocked, port_guard, wide_wake, place_apart, place_lane, refresh_batch, watch_words, prelude_offline_batch, state_cache, simd_copy_back, submit_coalesce, guard_batch, heap_pass_lite, lazy_lists, keep_dedup, shadow_mru, emu_arena, desc_copy_batch, parallel_gather, reset_reuse, lockfree_pools, shadow_fast_locks, views_fast_key, pso_fast_wait, drop_noop_refresh, depth_twin_uav, cbv_dedup], gpu=[indirect_batch8, precise_barriers, placed_mirror, placed_title, pool_tight], host=[VICTORY_PATCH_SSE4A, VICTORY_UNWATCHED_CPU, VICTORY_FLIGHT_DEDUP]
```

Same-card frame generation active on the RX 580:

```
2026-12-15T05:07:21.585977Z  INFO victory_gpu::igpu_fg: same-card Frame Generation active adapter=Radeon (TM) RX 480 Graphics vendor=0x1002 multiplier=2 width=1280 height=720 flow="hierarchical" init_ms=3314
2026-12-15T05:07:26.592437Z  INFO victory_gpu::igpu_fg: same-card FG: 30.2 in-between frames a second, GPU 1.3 ms per in-between frame (flow 1.1, interpolate 0.2, present 0.0)
2026-12-15T05:07:26.592588Z  INFO victory_gpu::igpu_fg: same-card FG: 0.0 % of pixels fell back, 0 frames repeated
```

Shader cache population over the session:

```
2026-12-15T05:07:27.422929Z  INFO victory_gpu::queue: shaders from the cache and translated so far hits=7 misses=0
```

Counts over the whole run-56 log (parser: `tools/compare-logs.py`, health tuple):

- patch lines applied: **36**
- `first block with sound` lines (audio actually flowing): **26**
- error-pattern lines (`double free|device removed|panic|fatal`): **0**
- buffer views left null (max): **0**

Headline medians derived from this log are in the README (16.3 fps base matched bucket,
~32.2 presented with FG). Re-derive them yourself:

```bash
python3 tools/compare-logs.py run-56.log run-56.log   # sanity: baseline vs itself
python3 tools/compare-logs.py run-56.log <your-new-run.log>
```

## Full log

`run-56.log.gz` is attached to the upstream report issue
https://github.com/bymsec/victory-rx580/issues/152 (upload via GitHub web UI; verify its
SHA-256 against the table above). The full log necessarily contains local filesystem paths
from the test machine, as with other reports in that issue tracker (e.g. #104).

## Environment delivery was verified live

For tested runs, the `victory.exe` child's `/proc/<pid>/environ` was inspected to confirm the
intended `VICTORY_*` variables actually reached the runtime (e.g. run-95 read back
`VICTORY_WIDE_THREADS=4`, `VICTORY_OUTPUT=1280x720`, `VICTORY_UPSCALER=6`,
`VICTORY_IGPU_FG=2`). Method note: the fps-wave log line must also agree with the intended
flags before any A/B result is trusted.
