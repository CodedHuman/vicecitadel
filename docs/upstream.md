# Upstream selection

**MiniVI at `ab8e3372b8cef19d68c2661f42a737faa9450052`** is the current pin. The build adds a local patch for selectable tiled-texture heap size. The previous `d1940b4` pin with the stage-2 relay is the G14 comparison point. [Pinned upstream](https://github.com/Androtim/MiniVI/tree/ab8e3372b8cef19d68c2661f42a737faa9450052)

| Candidate | Evidence |
| --- | --- |
| MiniVI | Designed around 8 GB VRAM and 16–32 GB RAM. The 8 GB telemetry in #400 was collected on an RTX 4060 Ti. It motivated eviction and pool fixes but gives no G14 FPS estimate. [Repository](https://github.com/Androtim/MiniVI) · [Test evidence](https://github.com/Androtim/MiniVI/pull/400) |
| LucVIa | The maintainer reports 15.6–18.7 rendered FPS in the Series S prologue on an 8 GB RX 6600, Ryzen 5 5600, and 16 GB RAM with FSR 3.1.6. This is the closest hardware and scene comparison found. Its measurements use low quality settings and a different renderer configuration. [Pinned benchmark](https://github.com/Lkxex/LucVIa/tree/752ba0d32df1c3c8300791365ccbcfc1aa8369f6#prologue-benchmark) |
| victory-low-end | Its RX 7600 8 GB test reported roughly 1.5 GB less VRAM from clamp-buffer allocation and reuse changes. A separate RX 6600 report addressed device removal when the driver aperture segment filled. MiniVI already includes the core aperture back-off and landed-list recycling in #404. [Measurements](https://github.com/caiocpl/victory-low-end#measured) · [RX 6600 test](https://github.com/caiocpl/victory-low-end/pull/2) |
| Jaxe AMD | Its AMD branch has an 8–12 GB preset with a 768 MiB card-buffer budget and aggressive submission joining. The preset provides a tuning reference. I found no comparable prologue frame-time measurements in its source. [8–12 GB preset](https://github.com/eikkapine/jaxe/blob/090239801000e1c7356fddbe09a3b9bac0939a20/presets/4_Safe_Mode_8GB_12GB_VRAM.bat) |
| ApexVI | Its RTX 4050 Laptop run reported 6.35–7.5 FPS with the submission thread as the bottleneck. Its mip and staging work is relevant if G14 traces show the same costs. [Benchmarks](https://github.com/KevinPratap/ApexVI#where-it-stands-2026-11-27) |
| Vesper | Radeon-first and useful as a reference for submit-thread and memory work. Its published results are on a 16 GB RX 9070 XT, and the project explicitly excludes 8 GB and Series S configurations. [Requirements and benchmarks](https://github.com/monte-alt/vesper#current-scope--requirements) |

## Pull requests in the pin

| Pull request | Relevance to the G14 |
| --- | --- |
| [MiniVI #392](https://github.com/Androtim/MiniVI/pull/392) | Lazy CPU staging commits and release of CPU texture copies after GPU uploads retire. Helps target system RAM pressure. |
| [MiniVI #400](https://github.com/Androtim/MiniVI/pull/400) | Lazy depth twins and changes to pool reuse and eviction under VRAM pressure. |
| [MiniVI #404](https://github.com/Androtim/MiniVI/pull/404) | Bounded streaming windows from SandBar and command-list recycling under aperture pressure from victory-low-end. Also carries an interpolation optimization from VIctory-Ultra. |
| [MiniVI #409](https://github.com/Androtim/MiniVI/pull/409) | Corrects white surfaces, stale reflections, and character skinning regressions observed after earlier RT-off changes. |
| [MiniVI #393](https://github.com/Androtim/MiniVI/pull/393) and [#408](https://github.com/Androtim/MiniVI/pull/408) | Fewer descriptor writes, GPU readback waits, and repeated command-list scans. #408 incorporates work from VIctory-9070XT and ReVIctory. |
| [MiniVI #415](https://github.com/Androtim/MiniVI/pull/415) | Batches and deduplicates barriers, skips GPU drains between joined submissions when no wait is required, and removes pipeline-name lock contention. It incorporates work from ReVIctory and VIctory-xmem. |
| [MiniVI #412](https://github.com/Androtim/MiniVI/pull/412) | Corrects helper-lane and wave32-on-wave64 shader lowering with a shader-cache key change. Its reported artifact is missing or stippled alpha-tested geometry on RDNA 3/4. The G14's indoor lighting is a separate check. |
| [MiniVI #414](https://github.com/Androtim/MiniVI/pull/414) and [#417](https://github.com/Androtim/MiniVI/pull/417) | Retries Windows' execution-speed throttling opt-out and applies render submission and helper priorities on systems with uniform CPU cores, including Ryzen 6000. #414 also enables triple buffering and updates the swapchain's tearing handling. |
| [MiniVI #418](https://github.com/Androtim/MiniVI/pull/418) | Splits title-memory allocations above 256 MiB into 64 MiB Windows sections to cut stalls while Windows walks mapped views. This changes how memory is mapped and reclaimed. The title still sees the same page pool. |
| [MiniVI #422](https://github.com/Androtim/MiniVI/pull/422) and [#423](https://github.com/Androtim/MiniVI/pull/423) | Cap long-session growth of cached descriptor views, evict idle ones, and correctly refresh descriptor records that cross a watched-page boundary. |

## Startup memory and rendering

| Lead | What to measure |
| --- | --- |
| **Allocate textures on demand.** The preset caps eligible streamed mips at 1024 pixels and disables speculative 64 MiB texture blocks. The pinned pool can allocate up to 12 blocks ahead with raw defaults. Treat that as up to 768 MiB of speculative capacity, since the allocator can stop early under pressure. | DXGI local budget, shared GPU memory, and whether the cutscene renders. Tiles require D3D12 tiled resources tier 2. [Pinned pool](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-gpu/src/pool.rs) · [Pinned tiles](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-gpu/src/tiles.rs) |
| **Reduce startup allocation bursts.** The preset lowers the DirectStorage staging floor from 256 to 64 MiB and limits DirectStorage and pipeline workers to four. It keeps the pinned release's lazy CPU staging and post-upload release. | Process private commit, system commit headroom, and cold versus warm startup. Fewer workers can trade compile or load time for memory. [Pinned DirectStorage code](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-hle/src/modules/dstorage.rs) · [MiniVI #392](https://github.com/Androtim/MiniVI/pull/392) |
| **Cut submission and copy costs once memory stabilizes.** The speed preset joins up to four compatible parts, groups card-side change checks, and lets buffers as small as 1 MiB use the existing card-side budget. One RX 6600 8 GB Series S run on another fork reported about 130 ms/frame of CPU preparation and over 7 GB of shared GPU usage before a device reset. | Compare CPU preparation, copy-back time and shared memory. The card buffer cap stays at 512 MiB with the startup profile, though the set of buffers using it changes. [RX 6600 report](https://github.com/rorodev6/victory-megafork-amd/issues/6) · [Pinned shadow buffer code](https://github.com/Androtim/MiniVI/blob/e2cbc10bc51bdf66a4ee596c4dd86969056c04d1/crates/victory-gpu/src/shadow.rs) |
| **Check lighting on the same frame.** The RT-off estimate uses light visible on screen, which can leave the prison cell's interior dark. A small diffuse floor can lift silhouettes. The specular estimate replaces sky fallback on reflections whose rays miss. | Compare faces, wall shadows, shiny surfaces and frame time from the same camera angle. [Pinned ambient renderer](https://github.com/Androtim/MiniVI/blob/e2cbc10bc51bdf66a4ee596c4dd86969056c04d1/crates/victory-gpu/src/ambient.rs) |

When the texture queue reports a large gap between mapped levels and pool heap size, smaller heaps may release unused space sooner. The pool already reuses free tiles, and a heap returns to the driver when fully empty except for a single spare. The local patch adds 16 and 32 MiB options without changing mip eligibility. This is a separate allocator from the regular texture blocks made smaller by LucVIa. [Tile heap allocator](https://github.com/Androtim/MiniVI/blob/ab8e3372b8cef19d68c2661f42a737faa9450052/crates/victory-gpu/src/tiles.rs) · [D3D12 residency](https://learn.microsoft.com/en-us/windows/win32/direct3d12/residency)

The other memory lead from victory-low-end changes clamp buffers and card-copy allocations that the RX 7600 inflated at exactly 64 KiB. It reported around 1.5 GB less VRAM on a different route. Compare allocation size and committed bytes on the 6700S before porting the change. LucVIa's current script disables sparse file-backed physical pages, so its stable benchmark provides no evidence for turning that feature on. [victory-low-end changes](https://github.com/caiocpl/victory-low-end/commit/738b5f9cc39e2fb17dcf92494efc1ef430f03ba3) · [LucVIa profile](https://github.com/Lkxex/LucVIa/blob/752ba0d32df1c3c8300791365ccbcfc1aa8369f6/scripts/play-lucvia.ps1)

Windows Task Manager → **Performance → Memory → Committed** shows the system commit charge and limit. If the charge approaches the limit, check that the SSD hosting the system-managed page file has room to grow. That can prevent commitment failures, while paging can still cause stutter. If commit headroom remains but dedicated VRAM sits near its budget and shared GPU memory climbs, investigate texture residency and staging first. A device hang or reset also warrants checking the rendering logs. [Microsoft's page-file documentation](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/introduction-to-the-page-file)

The larger architectural target is eliminating duplicate copies of console memory where it is safe. VIctory-xmem tries that with patched RADV on Linux. The Windows D3D12 path would need its own approach. Start by finding which CPU mirrors and upload pools still retain the most committed bytes in a G14 trace. [VIctory-xmem design](https://github.com/lobomfz/VIctory-xmem)

### LucVIa comparison

For a direct comparison, run this in a fresh PowerShell terminal from the parent directory where you want the separate LucVIa checkout. Its native runner and the Americas Launcher installation can coexist. The command uses Series S and leaves frame generation off. Replace the example title path with your local one.

```powershell
git clone --filter=blob:none --no-checkout https://github.com/Lkxex/LucVIa.git
Set-Location LucVIa
git checkout --detach 752ba0d32df1c3c8300791365ccbcfc1aa8369f6
cargo build --locked --release --bin victory
if ($LASTEXITCODE -ne 0) { throw "LucVIa build failed" }
$env:VICTORY_HOME = Join-Path $env:LOCALAPPDATA 'LucVIa-G14-test'
.\scripts\play-lucvia.ps1 -Exe 'D:\Title\title.exe' -Console series-s -DataDir $env:VICTORY_HOME
```

Compare the same prologue route after each runtime has warmed its own cache. Record render scale and quality differences with each result. The upstream 15.6–18.7 figure includes upscaling and comes from a desktop RX 6600.

The ViceCitadel overlap test uses the existing stage-2 relay and card-side buffer copies. It keeps MiniVI's 256-list throttle and aperture back-off. LucVIa uses a 512-list throttle and a separate copy queue. Enable that queue in ViceCitadel only after testing the relay on the graphics queue. MiniVI's `-Amd` script normally leaves both switches out. [Pinned LucVIa settings](https://github.com/Lkxex/LucVIa/blob/752ba0d32df1c3c8300791365ccbcfc1aa8369f6/scripts/play-lucvia.ps1) · [MiniVI AMD script](https://github.com/Androtim/MiniVI/blob/d1940b40d9ed91326f780015617b628cebf28c21/scripts/play-minivi.ps1)

If the warmed run spends most of its time copying GPU writes back even with the copy queue, LucVIa's narrower copy-back ranges are the next code to evaluate. If overflow into shared GPU memory triggers aperture back-off first, compare its 8 MiB texture blocks and texture caps against MiniVI's 64 MiB blocks. The LucVIa benchmark changes residency, rendering quality and readback together, so it gives no per-change estimate. [LucVIa texture pool changes](https://github.com/Lkxex/LucVIa/commit/dfbcb37)
