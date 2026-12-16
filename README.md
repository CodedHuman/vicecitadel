# ViceCitadel

## Vodka for the 2022 Zephyrus G14

The Windows build targets the RX 6700S with 8 GB of VRAM. It uses [Vodka v0.7.6](https://github.com/skuza-oss/vodka/tree/0f331e0875b1fec4acfb663a098a4d4bd7bc0fdc) and the existing Vodka launcher. Supply your own authorized title files. No additional environment overrides are needed.

If upgrading from the first G14 build, keep the previous executable and choose a distinct filename for the new one. The new build isolates streamed geometry, shortens idle tile retention under pressure and uses draw history to reduce startup work. Keep the existing cache. The first visit to a new area may still hitch.

1. Open [ViceCitadel Vodka G14](https://github.com/CodedHuman/vicecitadel/actions/workflows/vodka.yml). Download the **ViceCitadel-Vodka-G14** artifact from the latest successful build and extract it.
2. Close the game. With the stock **0.7.6** installation, copy the extracted `vodka.exe` as **`vicecitadel-g14.exe`** alongside the installed `vodka.exe`. Leave the original in place. Both use the same 0.7.6 shader replacements and locally installed runtimes. If using a separate directory, keep the bundled `shader-replace` next to the new core and make your installed FSR and XeSS runtime folders available there.
3. In the Vodka launcher, choose **Settings → Folders → VODKA core** and select `vicecitadel-g14.exe`. Keep the same Data and Cache paths. To switch back, select the original `vodka.exe`.
4. Keep the Series S profile and your preferred FSR mode. Start with the settings you intend to use throughout the session. On a tight memory budget, edits that require a renderer reset show **next start** in F10. XeSS frame generation changes also need a restart when its proxy swap chain is active.
5. Confirm the build prefix in `launcher.log` matches the ID in `BUILD.txt`. The included `inspect_log.py` reads the final session locally. Run `py -3 inspect_log.py "path\to\launcher.log"` to see the memory pools and any live title resets.

For a local build, install Git, Rustup, Visual Studio C++ x64 Build Tools and the Windows SDK with DXC. In PowerShell at the repository root run `.\vodka\build.ps1 -Test`. Rustup uses the pinned project's toolchain. Output goes under `target\ViceCitadel-<patch hash>`. The script leaves installed games, saves, runtime files and caches alone.

See [the memory policy and patch design](docs/vodka-g14.md) for upstream contributions and validation limits.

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
