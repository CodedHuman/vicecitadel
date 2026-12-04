# Upstream selection

**MiniVI at `48379ce88dd3c9313b6b77580410c479feda5fd8`** is the starting point. It has a Series S path, 8 GB DXGI budget handling, and periodic memory and timing logs. The Git submodule pins the original source. G14 gameplay and performance still need hardware measurements. [Pinned upstream](https://github.com/Androtim/MiniVI/tree/48379ce88dd3c9313b6b77580410c479feda5fd8)

| Candidate | Evidence |
| --- | --- |
| MiniVI | Designed around 8 GB VRAM and 16–32 GB RAM. The 8 GB telemetry in #400 was collected on an RTX 4060 Ti. It motivated eviction and pool fixes but gives no G14 FPS estimate. [Repository](https://github.com/Androtim/MiniVI) · [Test evidence](https://github.com/Androtim/MiniVI/pull/400) |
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

## Startup memory and rendering

| Lead | What to measure |
| --- | --- |
| **Allocate textures on demand.** The preset caps eligible streamed mips at 1024 pixels and disables speculative 64 MiB texture blocks. The pinned pool can allocate up to 12 blocks ahead with raw defaults. Treat that as up to 768 MiB of speculative capacity, since the allocator can stop early under pressure. | DXGI local budget, shared GPU memory, and whether the cutscene renders. Tiles require D3D12 tiled resources tier 2. [Pinned pool](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-gpu/src/pool.rs) · [Pinned tiles](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-gpu/src/tiles.rs) |
| **Reduce startup allocation bursts.** The preset lowers the DirectStorage staging floor from 256 to 64 MiB and limits DirectStorage and pipeline workers to four. It keeps the pinned release's lazy CPU staging and post-upload release. | Process private commit, system commit headroom, and cold versus warm startup. Fewer workers can trade compile or load time for memory. [Pinned DirectStorage code](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-hle/src/modules/dstorage.rs) · [MiniVI #392](https://github.com/Androtim/MiniVI/pull/392) |
| **Cut submission and copy costs once memory stabilizes.** On a different fork, one RX 6600 8 GB Series S run reported about 130 ms/frame of preparation and over 7 GB of shared GPU usage before a device reset, with system commit headroom still available. MiniVI #415 batches barriers and removes waits and lock contention. | If the warmed cutscene remains slow with a stable memory budget, compare CPU preparation and copy-back times with and without #415 on the same route. [RX 6600 report](https://github.com/rorodev6/victory-megafork-amd/issues/6) · [MiniVI #415](https://github.com/Androtim/MiniVI/pull/415) |
| **Check shader and pipeline failures.** A separate RX 6600 report found persistent mesh shader translation failures. MiniVI #412 fixes specific alpha-tested foliage and lane handling on newer Radeon hosts. | If the cutscene stays black on a warm cache with memory headroom, capture the first shader or pipeline failure and any device removal code. Use that failure to choose a rendering fix. [RX 6600 report](https://github.com/felixwaschosenn/littlethings-build/blob/main/RELATORIO-RDNA2-20FPS.md) · [MiniVI #412](https://github.com/Androtim/MiniVI/pull/412) |

Windows Task Manager → **Performance → Memory → Committed** shows the system commit charge and limit. If the charge approaches the limit, check that the SSD hosting the system-managed page file has room to grow. That can prevent commitment failures, while paging can still cause stutter. If commit headroom remains but dedicated VRAM sits near its budget and shared GPU memory climbs, investigate texture residency and staging first. A device hang or reset also warrants checking the rendering logs. [Microsoft's page-file documentation](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/introduction-to-the-page-file)

The larger architectural target is eliminating duplicate copies of console memory where it is safe. VIctory-xmem tries that with patched RADV on Linux. The Windows D3D12 path would need its own approach. Start by finding which CPU mirrors and upload pools still retain the most committed bytes in a G14 trace. [VIctory-xmem design](https://github.com/lobomfz/VIctory-xmem)
