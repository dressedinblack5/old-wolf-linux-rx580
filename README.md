# Old Wolf on Linux — RX 580 results

Linux results for Old Wolf ([bymsec/victory-rx580](https://github.com/bymsec/victory-rx580)): GTA VI running on an RX 580 under Heroic/GE-Proton — benchmarks, best config, proof, rejected levers.

**GTA VI actually plays on Linux on an RX 580.** The Xbox Series S version of GTA VI, running through Old Wolf v0.3.5 under Heroic + GE-Proton on CachyOS, on an RX 580 8 GB + Ryzen 5 4600G with only 16 GB RAM — 16.3 fps base (matched bucket) and ~32 presented fps with same-card frame generation at 1280x720 output, title 2/3 scale. This repository contains the benchmarks behind that result, a CPU-bottleneck audit, and roughly 35 rejected one-variable levers (runs 56-95) so others can reproduce the setup without repeating the detours. Text, one Python tool and one shell env file only — no game files, no binaries.

Upstream: https://github.com/bymsec/victory-rx580

## Contents

- [Hardware and stack](#hardware-and-stack)
- [Dependencies](#dependencies)
- [Setup](#setup-reproduce-the-playable-linux-setup)
- [Headline numbers](#headline-numbers-best-config-run-56)
- [Best config](#best-config)
- [Methodology](#methodology)
- [Bottleneck in one paragraph](#bottleneck-in-one-paragraph)
- [Files](#files)

## Hardware and stack

| Component | Value |
|---|---|
| GPU | AMD Radeon RX 580 8 GB (Polaris 10, device `0x67df`) |
| CPU | AMD Ryzen 5 4600G (6 cores / 12 threads) |
| RAM | 16 GB + 15 GB zram (below upstream's 32 GB recommendation; still runs) |
| OS | CachyOS (`7.3.8-1-cachyos`, governor `performance`) |
| Runtime stack | Heroic + GE-Proton-latest + umu 1.4.3 + ntsync (`WINENTSYNC=1`, esync/fsync off) |
| Upstream build | Old Wolf v0.3.5 prebuilt, SHA-256 `5233c4a8c659782ac9529ff884d6f624535226896ffd3fac6c6b5b5072ae8c55` |
| Game binary | SHA-256 `e95020b2fa4a721db3df59fdecf75621730ac559d8835252f6c3b658d5a08993`, 120,181,760 bytes |
| Patch | `VICTORY_PATCH`: 36/36 sites byte-verified on this binary |

## Dependencies

Everything needed to reproduce the playable Linux setup. None of it is provided by this repo
(no game files, no binaries):

| Dependency | Why / notes |
|---|---|
| Linux x86_64 (tested: CachyOS, kernel `7.3.8-1-cachyos`) | ntsync + GE-Proton tested here; any modern distro with ntsync should behave the same |
| AMD GPU with working Vulkan (tested: RX 580 8 GB) | D3D12 goes through VKD3D in GE-Proton; best env sets `VKD3D_CONFIG=no_upload_hvv` |
| Heroic Games Launcher + GE-Proton-latest + umu-run | How the game is actually launched here (see Setup) |
| ntsync kernel module (`ls -l /dev/ntsync`) | Best sync behavior in this stack; export `WINENTSYNC=1 WINEESYNC=0 WINEFSYNC=0` |
| Your own Xbox Series S copy of GTA VI | Must contain `game_scarlett_master.exe`. No game files are included or ever will be (upstream rule) |
| Old Wolf v0.3.5 `victory.exe` + `patch.txt` + `skip.txt` from upstream | https://github.com/bymsec/victory-rx580 - verify `victory.exe` SHA-256 against the Hardware table |
| RAM: 16 GB + zram swap worked here | Upstream Windows recommendation is 32 GB + SSD pagefile (game commits ~32 GB). Expect heavy commit (~20-23 GB) |
| Python 3 (standard library only) | Only for `tools/compare-logs.py` |
| Optional: MangoHud, Goverlay layers | Not in best config: MangoHud disabled here; Goverlay layers are env-gated, preserved and tested individually - see RESULTS.md |

## Setup (reproduce the playable Linux setup)

1. Install Heroic. Add **GE-Proton-latest** as a Proton build and create a Wine prefix for the game.
2. Place your Series S game folder in the prefix library location. Confirm `game_scarlett_master.exe` exists.
3. Create a launcher directory containing upstream `victory.exe`, `patch.txt`, `skip.txt`, plus empty
   `cache/`, `data/` and `logs/` directories. Verify the `victory.exe` SHA-256 (Hardware table).
4. Export the best environment: adapt and source `tools/best-env.sh` (fix `OLDWOLF_DIR` and the
   Windows-side prefix path in `W()`), including `WINENTSYNC=1 WINEESYNC=0 WINEFSYNC=0`,
   `VICTORY_PATCH="$(cat patch.txt)"`, and `VICTORY_LOG_FILE` pointing at a fresh log.
5. Launch via a generated `.bat` (name it e.g. `run-next.bat`, regenerate it when the log number changes) that runs:

   ```
   victory.exe run --console series-s "C:\...\game_scarlett_master.exe" --execute > "logs\run-N.log" 2>&1
   ```

   executed with `umu-run`. **Always use a fresh numeric log per run - never overwrite a baseline log.**
   Note: we bypass the OldWolf.exe GUI launcher (Windows/.NET) and run `victory.exe` directly under Proton.
6. Expect the first 10-20 minutes to be slow (~3 fps) while shader/pipeline caches populate. That is normal;
   judge performance only on post-burst samples (see Methodology).
7. Verify success in your log: 36 `patch 0x...` lines, a `same-card Frame Generation active` line,
   `first block with sound` lines (audio flowing), and cache `hits=` climbing. Then compare runs:

   ```bash
   python3 tools/compare-logs.py <baseline.log> <your-new.log>
   ```

   Hashes and verbatim proof excerpts from the reference log: `PROOF.md`.

## Headline numbers (best config, run-56)

Matched bucket = samples with 1500-2500 draws/frame, medians. See Methodology.

| Metric | run-56 |
|---|---|
| Base fps | 16.3 |
| Frame time | 61.5 ms |
| Preparing (prep) | 41.1 ms |
| Copies | 17.1 ms |
| On GPU | 0.1 ms |
| Copying back | 14.8 ms |
| Heap passes | 3.7 ms |
| Present wait | 15.8 ms |
| Thin translation (all threads) | 110.7 ms |
| Texture flips | 104 total, 2.54/world |
| Same-card FG in-between | 15.9/s at 1.4 ms GPU each |
| Presented fps (base + FG) | ~32.2 |

Post-burst (`t>=2min`, beyond shader-cache population): 16.5 fps, 60.5 ms frame, prep 41.0, copies 17.1.

Variance note: same-config reruns vary with scene - run-65 matched 14.3 fps, run-78 post-burst 14.6 fps.
Treat +-1-2 fps as noise. Early samples (<2 min) are cache-burst poisoned and were excluded from
decisions. Base fps and presented (FG) fps are always reported separately: same-card FG adds
presented frames at ~1.4 ms GPU each but does not improve base fps, prep, or input latency.

## Best config

Key values (full export list in `tools/best-env.sh`):

| Variable | Value |
|---|---|
| `VICTORY_OUTPUT` | `1280x720` |
| `VICTORY_UPSCALER` | `6` (title's own 2/3 scale; internal render ~853x480) |
| `VICTORY_IGPU_FG` / `_DEVICE` | `2` / `same` |
| `VICTORY_THIN_THREADS` | `2` |
| `VICTORY_LAND_THREADS` | `1` |
| `VICTORY_JOIN_PARTS` | `16` |
| `VICTORY_TEXTURE_MAX` | `256` |
| `VICTORY_CARD_BUFFERS_MB` | `1024` |
| `VICTORY_RELAY` / `VICTORY_CARD_STEPS` | `2` / `2` |
| `VICTORY_SKIP_MOVIES` | `1` |
| `VICTORY_PANEL` | `0` |
| `VICTORY_XMA_PRIORITY` / `VICTORY_XMA_REFILL` | `1` / `1` (audio on) |

No `VICTORY_RENDER_SCALE` (1.0 and 0.85 both tested worse; see RESULTS.md).

## Methodology

- One variable at a time from the best config; persistent defaults change only on a matched/post-burst win ("best telemetry wins").
- Comparison tool: `tools/compare-logs.py baseline.log candidate.log` - medians over the matched bucket (1500-2500 draws), plus FG pacing, present percentiles, submit work, thin calls, mesh/indirect counts, texture flips, cache state, and fps-wave flags.
- The `fps-wave defaults` log line is ground truth for which features are live. Many `=1` env tests turned out to be no-ops because the feature is already ON by default; every candidate log was checked against its wave line before judging.
- Live process environment (`/proc/<pid>/environ` of the `victory.exe` child) was verified for env-delivery on tested runs.
- Early minutes are dominated by first-bind/shader-cache population (cache hits 7 -> 2431, first binds concentrated in minutes 0-2). Post-burst samples decide.

## Bottleneck in one paragraph

The card is not the bottleneck: GPU time is ~0.1 ms/frame while CPU translation/submission dominates.
Thin translation costs 110.7 ms all-thread median (18,918 calls, 247 pieces with 2 workers);
submit preparation works 41.8 ms with 15.8 ms present wait; copies 17.1 ms, copyback 14.8 ms,
heap passes 3.7 ms. Texture "flip" re-uploads concentrate on two addresses
(`0x893dfe000` x43, `0x893000000` x28 in run-56). Placed-UAV mirroring saturates at counter 16384
with every logged address `0x0`. Unknown pipeline-creation slots `0x1c8`/`0x218` return `E_NOTIMPL`
and the title proceeds without those pipelines. First-bind burst: 3151 binds, concentrated in the
first 3 minutes, then collapses. Full detail in RESULTS.md.

## Files

- `RESULTS.md` - every A/B run (57-95): change, verdict, key numbers; plus never-retry-dangerous list.
- `PROOF.md` - SHA-256 hashes and verbatim run-56 log excerpts (proof of work).
- `tools/compare-logs.py` - matched-bucket log comparison (used for all numbers above).
- `tools/best-env.sh` - best-config environment exports (paths are placeholders to adapt).

## Disclaimer

Results and configuration notes only. No game files, no executables, no modified binaries.
You need your own legally owned copy of the game, same as upstream requires.
