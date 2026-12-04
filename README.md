# ViceCitadel

A Windows baseline for testing GTA VI compatibility-layer performance on the 2022 ASUS ROG Zephyrus G14 with a Radeon RX 6700S or RX 6800S and 8 GB VRAM. The [upstream evaluation](docs/upstream.md) records the pinned MiniVI revision and the pull requests it includes. ViceCitadel contains the benchmark tooling and a source reference. Supply a title build and files you are authorized to use separately.

## Build and run

On Windows 11, use Git, Python 3.10+, Rustup, and Visual Studio Build Tools with the C++ desktop workload and Windows SDK. Run from the ViceCitadel checkout in PowerShell.

```powershell
git submodule update --init
Push-Location upstream/minivi
try {
    cargo build --locked --release --bin MiniVI --target-dir target
    if ($LASTEXITCODE -ne 0) { throw "MiniVI build failed" }
} finally {
    Pop-Location
}
py -3 scripts/g14.py run --title 'D:\Title\title.exe'
```

The launcher requests the Series S profile at 720p internal resolution, capped at 30 FPS, with ray tracing, DLSS, and frame generation off. MiniVI selects the hardware adapter with the most dedicated memory. If necessary, pass `--adapter 6700S` or `--adapter 6800S` and check the adapter reported in the log.

## Compare memory profiles

| Profile | Change from baseline |
| --- | --- |
| `baseline` | MiniVI's automatic DXGI memory budgeting and pinned upstream defaults |
| `streaming-1024` | On-demand tiled texture residency, including eligible large 2D textures, with the largest staged mip capped at 1024 pixels. Check for texture pop-in, black surfaces, and blurred detail. |
| `buffer-768` | Cap the card-resident buffer cache at 768 MiB vs. MiniVI's 1024 MiB low-VRAM default in this mode. Check for increased CPU preparation, uploads, or stutter. |

Add `--profile streaming-1024` or `--profile buffer-768` to the run command. Every launch gets a fresh settings home, each profile warms its own shader cache, and the profiles share title data and saves. Files default to `%LOCALAPPDATA%\ViceCitadel`. Use `--state D:\ViceCitadel` if that drive has more room for caches. Keep the title files outside the repository.

Warm each profile once. Then run the same save and outdoor route for at least three minutes per profile while plugged in, with the same GPU mode, AMD driver, and power profile. Keep the game in the foreground and leave the in-game settings alone. Exit normally and use the log path printed by MiniVI.

```powershell
py -3 scripts/g14.py summarize 'D:\ViceCitadel\runs\…\logs\minivi-play-….log'
```

The summary samples private commit, resident process RAM, dedicated and shared GPU memory, DXGI budget pressure, FPS, and CPU preparation time. It discards boot, menus, and the first 15 seconds after MiniVI detects sustained gameplay. Its peaks are sampled, and its frame-time values are upstream window averages. A [PresentMon](https://github.com/GameTechDev/PresentMon) capture of the same route can show per-frame tail latency. Compare image quality and check for stalls, crashes, and driver resets before adopting a memory-saving profile.

## Americas Launcher

In Americas Launcher, open **Settings → Custom Runners**, enter
`https://github.com/CodedHuman/vicecitadel` (without `.git`), and save it.
Select that runner and use **Update Source → Build**, or **Install / Update**
if the launcher combines the two. The build checks out the pinned MiniVI source
and installs its native executable at `target\release\victory.exe`. Then set
your game executable in the launcher, choose **Xbox Series S** for the G14,
and select **Launch Game**.

The launcher calls MiniVI's native `run` command. Settings entered as environment
variables under the runner's **Launch Options** apply to that run. For a first
G14 run, leave ray tracing and frame generation off and add these options:

```text
VICTORY_NO_WATCHDOG=0
VICTORY_LOG=info
```

Use the launcher's log for this run. To collect comparable memory and pacing
samples across the three ViceCitadel benchmark profiles, use the Python
benchmark command above. Keep the title files outside the runner checkout.

[Americas Launcher's custom runner configuration](https://github.com/isaac-btw/AmericasLauncher/blob/48d5a68/src/AmericasLauncher/Data/runners.json)
