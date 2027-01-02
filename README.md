# ViceCitadel

## G14 Build 8 · Vodka Continued 1.1.5 Legacy

For Windows on the 2022 Zephyrus G14 with RX 6700S, 8 GB VRAM and 16 GB RAM. Supply your own authorized title files. This is a custom Legacy core. Native bypasses the G14 GPU changes.

1. Close both programs. Keep a working copy of [Build 7](https://github.com/CodedHuman/vicecitadel/actions/runs/51524646689/artifacts/17744368880), its folder, saves and `launcher-config.json`. Check Settings → Launcher → Folders and look beside the launcher or in `%APPDATA%\app.skuza.vodka`. A copy of the program folder can still share saves and settings.
2. Extract [Continued 1.1.5](https://git.gtahub.st/ClemEsBot1/vodka-continued/releases/tag/vodka-continued-1.1.5) (`vodka-continued-win64.zip`, checked against SHA256SUMS.txt) over a copy of the working installation. Keep its runtime libraries and license files. Open `vodka-continued-launcher.exe`. Select **Settings → Graphics → Renderer → Legacy**. Close the launcher.
3. Extract [Build 8](https://github.com/CodedHuman/vicecitadel/actions/runs/52917992565/artifacts/18313965204) separately. Keep a backup of the stock `vodka-continued.exe`. Copy the archive's `vodka.exe` into the new folder **as** `vodka-continued.exe` and use the matching `shader-replace` files. Clear any old custom executable or shader override pointing back to Build 7. Keep Data and Cache and allow preparation if requested. A launcher repair or update can replace this core.
4. Reopen the Continued launcher. Keep your existing 1080p FSR and XeSS 2× settings initially. Check the log or BUILD.txt for `9772dd0-c978c88-f3dfd224602d`. No new environment variables. If the log shows another build, check the executable selection and renderer before drawing conclusions.
5. Run `py -3 inspect_log.py "path\to\launcher.log"` from the extracted archive. For the session comparison run `py -3 tools/session_windows.py --xess-active "path\to\launcher.log"` from this repository. Omit the flag when XeSS generation is off.

To build locally run `.\vodka\build.ps1 -Test` from the repository in PowerShell with Git, Rustup, Visual Studio C++ x64 Build Tools, Windows SDK and DXC. Output is under `target\ViceCitadel-*`. See [memory policy, source and tests](docs/vodka-g14.md).

## Legacy MiniVI runner

A Windows baseline for testing GTA VI compatibility-layer performance on the 2022 ASUS ROG Zephyrus G14 with a Radeon RX 6700S or RX 6800S and 8 GB VRAM. The [upstream evaluation](docs/upstream.md) records the pinned MiniVI revision and the pull requests it includes. ViceCitadel contains the benchmark tooling and a source reference. Supply a title build and files you are authorized to use separately.

### Run in Americas Launcher

1. In **Settings → Custom Runners**, add `https://github.com/CodedHuman/vicecitadel` and select it.
2. Use **Update Source → Build** or **Install / Update**. The build applies the runtime patch to the pinned MiniVI source and installs `target\release\victory.exe`.
3. Select your game executable and **Xbox Series S**, then choose **Launch Game**.

If you already have a working configuration, keep it and remove `VICTORY_SUBMIT_SPLIT=1` if you added it for the previous comparison. On a fresh launcher setup, use the [G14 low-memory preset](profiles/americas-g14-low-memory.txt) in **Launch Options → Environment variables** and leave extra launch arguments empty. Check that the log names your RX 6700S or RX 6800S. If it picks the integrated GPU, set `VICTORY_ADAPTER` to the matching model suffix.

The current runner binds ambient stencil directly from the scene depth texture, commits large readback snapshots as ranges are written, and uses the existing worker pool to copy snapshots in batches. These changes apply automatically. The [three-run follow-up](docs/upstream.md#three-run-follow-up) records the measurements and pull requests behind the changes.

### Run from PowerShell

On Windows 11, use Git, Python 3.10+, Rustup, and Visual Studio Build Tools with the C++ desktop workload and Windows SDK. Run from the ViceCitadel checkout in PowerShell.

```powershell
cargo +stable-x86_64-pc-windows-msvc build --release --workspace
if ($LASTEXITCODE -ne 0) { throw "ViceCitadel build failed" }
py -3 scripts/g14.py run --title 'D:\Title\title.exe'
```

The launcher requests the Series S profile at 720p internal resolution, capped at 30 FPS, with ray tracing, DLSS, and frame generation off. MiniVI selects the hardware adapter with the most dedicated memory. If necessary, pass `--adapter 6700S` or `--adapter 6800S` and check the adapter reported in the log.

The terminal runner lists its benchmark profiles under `py -3 scripts/g14.py run --help`. Its state defaults to `%LOCALAPPDATA%\ViceCitadel`. Use `--state D:\ViceCitadel` to move caches and saves to a different drive. Keep title files outside the checkout.

### Read a run log

The launch starts with `runner build`, which identifies the patched executable. Save a copy of `game.log` before starting another run. In PowerShell, from the updated ViceCitadel checkout, summarize the opening and warmed gameplay separately.

```powershell
$gameLog = "$env:LOCALAPPDATA\AmericasLauncher\logs\game.log"
py -3 scripts/g14.py summarize $gameLog --include-startup
py -3 scripts/g14.py summarize $gameLog --warmup 60
```

Pass the saved file if your launcher uses another log location. The warmed summary excludes low-draw windows from FPS and frame timings. Memory extrema still include sampled pauses and menus. The summary reports peak opening pipeline drops, scene stencil use, CPU preparation and copy-back time, and how much of the live sparse snapshot memory is committed. A startup crash before MiniVI's first sample may leave only the failure line and exit code.

The GPU wait field measures the submission thread's blocking time. The graphics queue idle estimate uses observed intervals after queued work drains. Use a [PresentMon](https://github.com/GameTechDev/PresentMon) capture for per-present frame times and tail latency. See the [trace analysis](docs/upstream.md#what-the-rx-6700s-traces-say) for details.

[Americas Launcher custom runner configuration](https://github.com/isaac-btw/AmericasLauncher/blob/48d5a68/src/AmericasLauncher/Data/runners.json)
