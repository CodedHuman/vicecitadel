# ViceCitadel

A Windows baseline for testing GTA VI compatibility-layer performance on the 2022 ASUS ROG Zephyrus G14 with a Radeon RX 6700S or RX 6800S and 8 GB VRAM. The [upstream evaluation](docs/upstream.md) records the pinned MiniVI revision and the pull requests it includes. ViceCitadel contains the benchmark tooling and a source reference. Supply a title build and files you are authorized to use separately.

## Build and run

On Windows 11, use Git, Python 3.10+, Rustup, and Visual Studio Build Tools with the C++ desktop workload and Windows SDK. Run from the ViceCitadel checkout in PowerShell.

```powershell
cargo +stable-x86_64-pc-windows-msvc build --release --workspace
if ($LASTEXITCODE -ne 0) { throw "ViceCitadel build failed" }
py -3 scripts/g14.py run --title 'D:\Title\title.exe'
```

The launcher requests the Series S profile at 720p internal resolution, capped at 30 FPS, with ray tracing, DLSS, and frame generation off. MiniVI selects the hardware adapter with the most dedicated memory. If necessary, pass `--adapter 6700S` or `--adapter 6800S` and check the adapter reported in the log.

## Compare memory profiles

| Profile | Change from baseline |
| --- | --- |
| `baseline` | MiniVI's automatic DXGI memory budgeting and pinned upstream defaults |
| `streaming-1024` | On-demand tiled texture residency, including eligible large 2D textures, with the largest staged mip capped at 1024 pixels. Check for texture pop-in, black surfaces, and blurred detail. |
| `buffer-768` | Cap the card-resident buffer cache at 768 MiB vs. MiniVI's 1024 MiB low-VRAM default in this mode. Check for increased CPU preparation, uploads, or stutter. |
| `startup-low-memory` | Apply the G14 startup preset's texture, staging and worker limits to the terminal runner. Use this to investigate an early out-of-memory crash. |
| `prologue-speed` | Startup settings plus submission batching and the smaller card-buffer placement threshold. |
| `prologue-lighting` | Startup settings plus the indoor diffuse floor and reflection estimate. |
| `prologue-reference` | Startup, speed, and lighting settings together. |
| `prologue-overlap` | Same rendering and memory settings as `prologue-reference`, with overlapping submission and copy-back. Add `--copy-queue` for the second test below. |
| `prologue-split` | Same settings as `prologue-overlap --copy-queue`, with command-list sending on a separate thread. |

Select a profile with `--profile`. Every launch gets a fresh settings home. The reference and overlap runs share a shader cache and all profiles share title data and saves. Other profiles each warm their own shader cache. Files default to `%LOCALAPPDATA%\ViceCitadel`. Use `--state D:\ViceCitadel` if that drive has more room for caches. Keep the title files outside the repository.

Warm each profile once. Then run the same save and outdoor route for at least three minutes per profile while plugged in, with the same GPU mode, AMD driver, and power profile. Keep the game in the foreground and leave the in-game settings alone. Exit normally and use the log path printed by MiniVI.

```powershell
py -3 scripts/g14.py summarize 'D:\ViceCitadel\runs\…\logs\minivi-play-….log'
```

The summary samples private commit, resident process RAM, dedicated and shared GPU memory, DXGI budget pressure, FPS, and CPU preparation time. By default it skips the first 15 seconds after MiniVI detects sustained gameplay and excludes frame-rate windows below 200 draws per frame. Its peaks are sampled, and its frame-time values are upstream window averages. A [PresentMon](https://github.com/GameTechDev/PresentMon) capture of the same route can show per-frame tail latency. Compare image quality and check for stalls, crashes, and driver resets before adopting a memory-saving profile.

## Americas Launcher

In Americas Launcher, open **Settings → Custom Runners**, enter
`https://github.com/CodedHuman/vicecitadel` (without `.git`), and save it.
Select that runner and use **Update Source → Build**, or **Install / Update**
if the launcher combines the two. The build checks out the pinned MiniVI source
and installs its native executable at `target\release\victory.exe`. Then set
your game executable in the launcher, choose **Xbox Series S** for the G14,
and select **Launch Game**.

Americas Launcher calls MiniVI's native `run` command, which skips the `play`
command's memory and rendering defaults. For the G14, copy the
[low-memory preset](profiles/americas-g14-low-memory.txt) into the runner's
**Launch Options → Environment variables**. Use **Xbox Series S**, and leave
extra launch arguments empty. The preset works with the existing ViceCitadel
executable. Keep your current settings somewhere if you want to compare them.
Check that the log names your Radeon RX 6700S or RX 6800S. If it picks the
integrated GPU, set `VICTORY_ADAPTER` to the matching model suffix.

### Prologue speed and lighting

1. Save a copy of your working `target\release\victory.exe` before rebuilding.
   Use **Update Source → Build** to pick up the new submission and shader fixes.
   Run the prison scene once to warm the shader cache for this build.
2. Keep the low-memory preset and append the
   [speed settings](profiles/americas-g14-prologue-speed.txt) in **Launch Options**.
   Compare the same part of the prison after the cache warms, with frame generation
   and ray tracing off. Remove the speed settings if shared GPU memory or stalls rise.
3. For dark faces or bright sky-colored reflections indoors, test the
   [lighting settings](profiles/americas-g14-prologue-lighting.txt) on their own.
   `VICTORY_AMBIENT_FLOOR` lifts indirect light in shadowed areas, and
   `VICTORY_AMBIENT_SPECULAR` changes how missed reflections are filled.

### Overlap submission and copy-back

1. Use **Update Source → Build** to get the Windows submission-thread priority
   fix. Run your current settings once so you have a reference on the new build.
   You can also try steps 2 and 3 on the previous `e2cbc10` build.
2. Save a copy of your working environment variables, then append the
   [overlap settings](profiles/americas-g14-prologue-overlap.txt). Run the same
   section of the prison for 60 seconds after the cache warms. The relay lets a
   worker merge GPU writes while the CPU prepares the next submission. Its
   first test keeps copy-back on the graphics queue.
3. If the first test runs cleanly, change `VICTORY_RELAY_COPY=0` to
   `VICTORY_RELAY_COPY=1` and repeat. The second test moves readback to the copy
   queue when the driver supports it. Restore your saved environment variables
   if geometry flickers again, audio stalls, or shared GPU memory climbs.

Save `game.log` from each run before starting the next. Compare FPS, CPU
preparation, submission waits for the GPU, copy-back time and volume, and peak shared GPU memory.
`relay_started` confirms the worker ran. `copy_queue_fallback` reports that
the runner tried the copy queue and had to fall back. Aperture pressure events
show when the driver memory limit forced early retirement of GPU work.

If the log still shows many draws dropped for missing pipelines after a warm
run, close the game and run `victory.exe warm --used --jobs 2` using the same
executable path, cache directory, and shader settings as the launcher. From
PowerShell, the executable is `& .\target\release\victory.exe` in the custom
runner checkout. Keep `VICTORY_CACHE_DIR` in sync if you set a custom cache
path. The warmer can build only pipelines the runner has recorded in that
cache.

### Prologue texture pacing

Keep the working relay, memory, and lighting settings. In **Launch Options →
Environment variables** append the
[texture time budget](profiles/americas-g14-prologue-texture-budget.txt).
The current executable already supports it. It starts with a 12 ms per-frame
budget for the optional texture queue's upload loops. The existing catch-up
logic can raise it when memory has room, and required texture bakes keep
their own budgets. Some surfaces can take longer to appear when streaming.

Compare after the same part of the prison has visually settled. Use
`summarize game.log --warmup 60` to check FPS and CPU preparation, and keep
the startup summary to check peak shared GPU memory and minimum commit headroom.
`median_sample_gpu_wait_ms` is time the submitter spent waiting, which can be
near zero while the GPU has work queued.

### Memory build

Use **Update Source → Build** and run the same prison section with your
working settings. The new build splits large title-memory pools on Windows
and caps growth of cached descriptor views. It reports section splitting as
`VICTORY_SECTION_MB` in the log.

If you tried the 16 MiB heap experiment, remove `VICTORY_TILE_HEAP_MB` from
**Launch Options → Environment variables** and restart the game. This restores
the 64 MiB default on that executable. **Update Source → Build** installs
the runner with the experiment removed.

### Texture queue and frame pacing

Save a copy of your current `target\release\victory.exe`, then use **Update Source → Build**. Keep your current Series S, relay, and graphics settings. The updated runner includes upstream fixes for incomplete texture uploads, occlusion flicker and indoor lighting, plus faster lookup of pending texture descriptors. It retains the same ordering for texture uploads. The first launch may rebuild shaders and pipelines.

After a warm-up run, capture the same prison route on both executables, including the same turn toward the characters and the transition out of the cell. Use `py -3 scripts/g14.py summarize game.log --warmup 60` on each saved log. Compare rendered frame times, the texture queue’s due-lock hold time, CPU preparation, and shared GPU memory. Check character lighting, geometry flicker, texture pop-in, and audio in motion. PresentMon or PIX can show per-frame tail latency and GPU activity on the same route.

The summary’s queue hold and aggregate wait fields report milliseconds per five-second log window. Aggregate wait adds time across worker threads and can exceed five seconds. Compare it alongside rendered FPS and frame times. See the [RX 6700S trace analysis](docs/upstream.md#what-the-rx-6700s-traces-say) for the initial measurements.

### Opening cutscene and submission changes

Use **Update Source → Build**, then launch with your existing Series S settings. The log starts with `runner build` so a new executable is easy to identify. Check the opening scene from the same starting point. One launch with a partially warmed cache helps exercise the opening pipeline fix. A repeat on the same settings separates it from the steady-state run.

The new summary reports the largest opening-window loss of draws to missing pipelines and a graphics queue idle estimate. The queue estimate comes from MiniVI’s fence clock. It includes only intervals observed after queued work drained and can miss short idle gaps. Use the frame rate, submission-lock wait, and GPU queue estimate together.

If the opening is stable, compare `prologue-overlap --copy-queue` with `prologue-split` on a warm run. In Americas Launcher, first set `VICTORY_RELAY_COPY=1` and `VICTORY_SEND_OWN=1` with your current relay settings, then add `VICTORY_SUBMIT_SPLIT=1` for the second run. `split_sender_started` confirms the second run activated it. Compare audio, flicker, shared GPU memory, and frame times. The split sender is opt-in.

### Startup crashes and logging

After a crash, copy the launcher's game log before the next run overwrites it.
From the updated ViceCitadel checkout, include startup samples in the summary:

```powershell
py -3 scripts/g14.py summarize "$env:LOCALAPPDATA\AmericasLauncher\logs\game.log" --include-startup
```

For a different launcher log location, pass your saved copy. The summary may
have no samples if the crash occurs before MiniVI's first report. The exact
failure line and exit code are useful in either case. See the
[startup investigation notes](docs/upstream.md#startup-memory-and-rendering)
for interpreting the results and the LucVIa comparison.

[Americas Launcher's custom runner configuration](https://github.com/isaac-btw/AmericasLauncher/blob/48d5a68/src/AmericasLauncher/Data/runners.json)
