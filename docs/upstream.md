# Upstream selection

**MiniVI at `c540b15d99d063fda0244627d2b3095ca25bd04e`** is the current pin. It includes ReVIctory’s descriptor write deduplication, texture upload fixes, and occlusion and interior lighting fixes. The G14 overlap preset still requests 256 in-flight lists because the previous warm runs recorded no list-cap settles in the sampled gameplay. [Pinned upstream](https://github.com/Androtim/MiniVI/tree/c540b15d99d063fda0244627d2b3095ca25bd04e)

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
| [MiniVI #424](https://github.com/Androtim/MiniVI/pull/424) | Offloads audio decoding and convolution to bounded worker pools. Check audio continuity and CPU scheduling on the G14. |
| [MiniVI #425](https://github.com/Androtim/MiniVI/pull/425) | Skips redundant writes to write-combined descriptor metadata, scopes copy barriers, and filters already-guarded memory. |
| [MiniVI #426](https://github.com/Androtim/MiniVI/pull/426) and [#430](https://github.com/Androtim/MiniVI/pull/430) | Prevents uploads from reading incomplete or recycled staging data. Adds a far-depth placeholder for pending occlusion data and stencil-aware indoor ambient lighting. Recheck flicker, character lighting, and reflections in motion. |

## What the RX 6700S traces say

Median sampled gameplay FPS ranged from 7.55 to 7.90 across four runs on the 8 GB RX 6700S, after discarding 60 seconds. Median CPU preparation was 71–74 ms per frame, with 24–26 ms preparing buffer copies and 18–20 ms on the relay landing GPU writes back in title memory. Those timings can overlap. The logged GPU wait was near zero with the relay, which reports how long the submitter blocked. Use a [PIX timing capture](https://devblogs.microsoft.com/pix/timing-captures-new/) or [PresentMon](https://github.com/GameTechDev/PresentMon) to observe GPU activity and per-present timing with overlap still enabled. MiniVI’s `VICTORY_GPU_TIMING` changes the submission path to a synchronous one.

In the three runs with persistent texture backlogs, median windows had 28,256–34,065 slots due and spent 770–881 ms holding the queue lock to collect those slots per five-second report. The texture workers and descriptor writers waited 11.6–13.6 seconds in aggregate per report. Threads can wait at the same time, so these figures are neither render-thread latency nor a forecast of FPS gains. Lowering render scale would reduce pixel work. It cannot directly reduce the descriptor scan, and the low-backlog run still reached only 7.6 FPS. Buffer preparation and readback need independent measurements.

The ViceCitadel patch uses MiniVI’s existing fast hash map for slot lookups under the texture-queue mutex. It keeps the ordered due index and service priorities. In an isolated Rust benchmark with 55,000 queued slots and about 35,000 due, median scan time across three process runs fell from 3.83 ms to 0.52 ms. The benchmark excludes contention, texture upload, and GPU work and measures queue overhead only.

| Reference | What transfers to Windows on the G14 |
| --- | --- |
| [ReVIctory through MiniVI #425](https://github.com/Androtim/MiniVI/pull/425) and [#430](https://github.com/Androtim/MiniVI/pull/430) | Skip unchanged descriptor metadata writes and keep a valid view through streaming races. Both address work or visual artifacts already visible in the current path. |
| [LucVIa](https://github.com/Lkxex/LucVIa/tree/752ba0d32df1c3c8300791365ccbcfc1aa8369f6#prologue-benchmark) | A comparison for the same scene on an 8 GB desktop Radeon. Its frame rate includes a different set of quality, upscaling, readback, and residency choices. Isolate one change at a time on the laptop. |
| [Dolphin deferred copies](https://github.com/dolphin-emu/dolphin/blob/master/Source/Android/app/src/main/res/values/strings.xml) and [Xenia Edge resolve tracking](https://github.com/wmarti/xenia-edge/blob/edge/src/xenia/gpu/d3d12/d3d12_command_processor.h) | Keep some GPU output on the device until a guest observation requires CPU visibility. First measure which GPU-written ranges MiniVI’s title CPU, CPU-side texture refreshes, and other queues actually use. Retain eager visibility for ranges with unknown consumers, CPU-polled values, and alias or remap boundaries. |
| [VIctory-xmem](https://github.com/lobomfz/VIctory-xmem) and [D3D12 heap types](https://learn.microsoft.com/en-us/windows/win32/api/d3d12/ne-d3d12-d3d12_heap_type) | The patched RADV approach demonstrates sharing backing pages on its Linux path. For Windows and a discrete GPU, test a narrowly scoped CPU-write/GPU-read allocation before considering a larger memory redesign. GPU upload heaps require support and consume local budget, which is scarce in these traces. The four runs reached 5.2–5.7 GiB of shared GPU memory and 1.3–1.9 GiB of remaining system commit in sampled warm windows. |

## Startup memory and rendering

### Follow-up on the gray opening

The first run of the queue build reached 7.5 FPS after warm-up. It peaked at 109 missing-pipeline draws per frame in an opening sample, compared with zero in the older warm-cache reference. The log also recorded the CPU-written movie plane path operating. It contains no image capture, so the opening pipeline drops are a concrete defect to address and the gray image still needs visual verification.

The warmed graphics queue was estimated busy 59% of the time. It spent 33.7 ms per sampled frame empty while the submission thread was working. Median submission lock wait was 33.3 ms. The median share of hoisted texture uploads claimed ahead fell from 91.65% on the older reference to 19.37%, with different queue depths and cache state. The new runtime reports early staging reservations and streaming deferrals to clarify that difference. The sampled system commit headroom reached 231 MiB, so early staging is bounded and empty staging from deferred uploads returns to the pool.

| PR reviewed | Disposition |
| --- | --- |
| [MiniVI #399](https://github.com/Androtim/MiniVI/pull/399) | Use the integer-key maps for hot draw lookups. Keep immediate copy-back for non-carded buffers. At the measured 218 MiB snapshot of card copies, a card-only shortcut would leave much of the observed copy-back traffic untouched. |
| [ReVIctory #52](https://github.com/ReTerryDavis/ReVIctory/pull/52) | Give GPU compares a real queue-call boundary so buffer state decays before a root SRV read. Apply this on the synchronous, overlapping, and background sender paths. The report concerns RDNA 2 device removal. |
| [ReVIctory #51](https://github.com/ReTerryDavis/ReVIctory/pull/51) and [#42](https://github.com/ReTerryDavis/ReVIctory/pull/42) | Large-list splitting is a promising way to reduce low FPS when one translating worker owns a long list. Its implementation diverges from this pin, and the reported interaction with culling order needs a separate change and test. |
| [ReVIctory #48](https://github.com/ReTerryDavis/ReVIctory/pull/48) | Relevant to mapped ReBAR windows. The G14 profile uses a zero card-window budget, so the change does not address this run. |
| [MiniVI #434](https://github.com/Androtim/MiniVI/pull/434) | The newer default applies to high-VRAM hardware RT profiles. Keep the current pin for the 8 GB RT-off comparison. |

The local changes give concurrent fullscreen and known opening-scene passes one wall-clock deadline per frame. Previously the first waiter reserved the entire allowance and concurrent passes could drop their draw immediately. The texture path now reserves up to 32 MiB of staging ahead of the parallel refresh step per submission, so workers can populate it on the first read. The CPU-only and GPU correctness changes run on the existing configuration, with the background sender available separately for comparing frame pacing.

Write tracking now keeps each shadow's pending GPU-write ranges sorted. Snapshot planning visits those ranges once and snapshots just the uncovered bytes, preserving the original copy-back and flight lifetimes. In a synthetic overlap case with 32 pending ranges, planning the uncovered intervals took about 66 ns per operation, down from 824 ns. This measures the interval calculation without GPU transfers or the cost of inserting ranges.

### Three-run follow-up

All three logs reported `c540b15-vc-a8701ae`, the Series S profile with RT off, and zero missing-pipeline draws in the opening samples. The logs do not contain opening frames. The measurements exclude the first 60 seconds after sustained gameplay was detected and filter out low-draw windows for frame timings. Minimum system commit headroom covers all sampled windows after warm-up, including pauses and menus.

| Log | Median FPS | Median CPU prep | Median buffer copies | Median copy-back | Lowest commit headroom |
| --- | ---: | ---: | ---: | ---: | ---: |
| `game(5).log` | 8.35 | 67.8 ms | 24.3 ms | 18.85 ms | 482 MiB |
| `game2.log` | 8.20 | 64.5 ms | 21.8 ms | 19.65 ms | 563 MiB |
| `game3.log` | 7.60 | 75.95 ms | 27.0 ms | 19.95 ms | 307 MiB |

`game3.log` is the only run that started the separate sender. These routes and pause durations differ, and the sender showed no discernible improvement. The packaged split profile was retired. Steady gameplay still returned about 22 MiB per frame to title memory. Removing eager readback wholesale would change when the title sees results. Large, partially written CPU snapshots now reserve the copy's address range and commit only regions declared for GPU writes. The old dense pool handles small and initially dense snapshots. When several bindless heap passes are claimed for the same submission, overlapping refreshes for the same host copy are combined at the head of that submission. Gaps and the recording list's own refreshes are preserved. [Windows virtual memory](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualalloc) · [Original bindless ordering investigation](https://git.gtahub.st/github/trustno1-coder--VIctory-NVIDIA/pulls/3931)

Snapshot copy jobs now use the runner's existing scoped workers and borrow the planned ranges. In an isolated allocator-count test, a 52 MiB batch across 340 ranges produced identical destination bytes with 1 planner allocation instead of 161. A 512 KiB batch used zero planner allocations. The measurements exclude the worker queue, GPU transfers, and gameplay.

The ambient resolve now creates a stencil SRV from plane 1 of its selected depth texture. The previous dimension match alone let an unrelated depth texture supply the indoor/outdoor mask. Reflections also reject probe data tagged with a future frame. The log summary reports whether the scene stencil path ran and samples the live snapshot reservation and commit. VIctory-xmem #442 addresses a separate dark-shade issue in the active FSR 4 INT8 path. The G14 preset disables host FSR and these logs record no host FSR dispatch. [Dawn D3D12 texture views](https://dawn.googlesource.com/dawn.git/+/6cbe0154290f124cf26ecc9627f4998f38c97f7c/src/dawn/native/d3d12/TextureD3D12.cpp) · [VIctory-xmem #442](https://github.com/lobomfz/VIctory-xmem/pull/442)

ReVIctory #51 splits long command lists during translation, which is earlier than the sender tested here. On an 18-core Xeon and RX 6800, its author reported 1% lows of 17.5, 24.3, and 17.2 FPS with the change off, on, and off again. A useful port needs to preserve culling producer and consumer order across the resulting lists. ReVIctory #42 records a real case where the ordering matters. [ReVIctory #51](https://github.com/ReTerryDavis/ReVIctory/pull/51) · [ReVIctory #42](https://github.com/ReTerryDavis/ReVIctory/pull/42)

### Fourth hardware run

`game(6).log` identified the `c540b15-vc-593e739` runner, recorded the scene stencil path in use, and reached 8.10 FPS across 31 warmed frame-rate samples. Median CPU preparation was 67.0 ms, with 25.6 ms of buffer copies and 20.0 ms of copy-back. The graphics queue was estimated idle for 34.8 ms per frame while the submitting thread worked. No live sparse snapshots appeared in the periodic samples. The user reported better visuals and similar frame rate.

The median streaming report had 32,382 eligible texture slots out of 56,662 queued. Collecting those slots held the queue mutex for 621 ms per five-second report. Other threads spent 9.13 seconds waiting across all lock sites in the median report. The aggregate includes concurrent waits and cannot be treated as elapsed frame time.

The scheduler now groups compact slot records by due frame, so its eligibility scan reads contiguous records while holding the mutex. Once the lock is released, capped passes select only the newest and oldest writes they can serve. Retry priority, full bake ordering, and generation checks are preserved. In an isolated benchmark using the queue implementation and the recorded backlog size, the median of three trials went from 0.609 to 0.190 ms for collection and from 0.740 to 0.165 ms for 4,096-slot ordering. The 2,500-update batch went from 0.962 to 0.544 ms. The old and new implementations produced identical slot order, generations, fingerprints, and census counts across the benchmark. It measures queue work without GPU uploads or lock contention.

### Memory and rendering settings

| Lead | What to measure |
| --- | --- |
| **Allocate textures on demand.** The preset caps eligible streamed mips at 1024 pixels and disables speculative 64 MiB texture blocks. The pinned pool can allocate up to 12 blocks ahead with raw defaults. Treat that as up to 768 MiB of speculative capacity, since the allocator can stop early under pressure. | DXGI local budget, shared GPU memory, and whether the cutscene renders. Tiles require D3D12 tiled resources tier 2. [Pinned pool](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-gpu/src/pool.rs) · [Pinned tiles](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-gpu/src/tiles.rs) |
| **Reduce startup allocation bursts.** The preset lowers the DirectStorage staging floor from 256 to 64 MiB and limits DirectStorage and pipeline workers to four. It keeps the pinned release's lazy CPU staging and post-upload release. | Process private commit, system commit headroom, and cold versus warm startup. Fewer workers can trade compile or load time for memory. [Pinned DirectStorage code](https://github.com/Androtim/MiniVI/blob/48379ce88dd3c9313b6b77580410c479feda5fd8/crates/victory-hle/src/modules/dstorage.rs) · [MiniVI #392](https://github.com/Androtim/MiniVI/pull/392) |
| **Cut submission and copy costs once memory stabilizes.** The speed preset joins up to four compatible parts, groups card-side change checks, and lets buffers as small as 1 MiB use the existing card-side budget. One RX 6600 8 GB Series S run on another fork reported about 130 ms/frame of CPU preparation and over 7 GB of shared GPU usage before a device reset. | Compare CPU preparation, copy-back time and shared memory. The card buffer cap stays at 512 MiB with the startup profile, though the set of buffers using it changes. [RX 6600 report](https://github.com/rorodev6/victory-megafork-amd/issues/6) · [Pinned shadow buffer code](https://github.com/Androtim/MiniVI/blob/e2cbc10bc51bdf66a4ee596c4dd86969056c04d1/crates/victory-gpu/src/shadow.rs) |
| **Check lighting on the same frame.** The RT-off estimate uses light visible on screen, which can leave the prison cell's interior dark. A small diffuse floor can lift silhouettes. The specular estimate replaces sky fallback on reflections whose rays miss. | Compare faces, wall shadows, shiny surfaces and frame time from the same camera angle. [Pinned ambient renderer](https://github.com/Androtim/MiniVI/blob/e2cbc10bc51bdf66a4ee596c4dd86969056c04d1/crates/victory-gpu/src/ambient.rs) |

The G14's two runs with 16 MiB tiled-texture heaps showed no useful FPS gain against the earlier runner. Both logs confirmed the same heap setting, so the comparison also spans an upstream revision change. The build now uses MiniVI's 64 MiB tiled heaps. LucVIa's smaller ordinary texture blocks are a separate allocator. [Tile heap allocator](https://github.com/Androtim/MiniVI/blob/ab8e3372b8cef19d68c2661f42a737faa9450052/crates/victory-gpu/src/tiles.rs)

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
