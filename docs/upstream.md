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

[MiniVI #412](https://github.com/Androtim/MiniVI/pull/412) is a follow-up candidate if the G14 shows stippled foliage or alpha-test artifacts. Its report targets RDNA 3/4 behavior on wave64 hosts and provides compiler tests. Confirm the same visual fault on RDNA 2 before testing that patch.
