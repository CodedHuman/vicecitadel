# G14 Build 8 on Vodka Continued 1.1.5

[Source](https://git.gtahub.st/ClemEsBot1/vodka-continued/src/commit/c978c8851fe659db5a63454476f54d959ac47920) · [G14 patch](../vodka/g14.patch) · [Windows build](../vodka/build.ps1) · [Tests](https://github.com/CodedHuman/vicecitadel/actions/runs/52917992565)

## Why Legacy

[PortWatch](https://portwatch-vi.xyz/) on December 31 showed Continued, Suspect and Mandy at 97.2% in the Series X table. PengVIn listed Linux. The Series S table had no Continued result. None of those figures measures sustained performance on the RX 6700S. [Suspect](https://github.com/DKSus17/Suspect/releases) fixed an unbounded texture queue and [larp-more-better](https://github.com/larp-more-better/larp-more-better/releases) offers a low-spec preset. Continued has a documented 0.9.x migration, smaller memory blocks and corrected texture trimming. Its [release notes](https://git.gtahub.st/ClemEsBot1/vodka-continued/releases) report roughly 0.4–0.5 GB extra for Native and warn about water, glass and vehicle shadows. The 1.1.5 Native reflection fixes do not apply to this Legacy build.

## Memory decisions

- Apply [WildBarrel's open PR 1083](https://git.gtahub.st/ClemEsBot1/vodka-continued/pulls/1083) at `9772dd05ffe06e9f8d0b27c6fce45f849c30483a` to the two Legacy texture release files. Notify the registry before owned memory goes back to the title heap. Only the matching address should lose its host texture. The author reproduced growth with snow tracks on 0.9.2. Its contribution to ordinary G14 play is unknown.
- Use Continued's allocator, texture retention and frame generation input pool. Retire Build 7's separate title allocator, release burst heuristic and custom pair sweep. This also retires the separate title heap slack metric. A dash in that column is expected.
- Keep G14 alias splitting, residency priorities, startup replay after 1,024 drawn keys, shorter RAM idle times and deferred F10 resets. With an effective budget up to 8 GiB, restrict detile buffers at 80% and 88%, skip prewarming at 93% and drop idle reserve at 97%. These thresholds leave room for spikes and can increase first-use work. Keep the RT snapshot allocation floor between 512 KiB and 2 MiB according to pressure, always covering the entire snapshot.
- Compare the first and last three minutes containing both FPS and memory samples. The tool reports medians per minute, then changes across the two groups. A falling Windows budget can reduce headroom even when usage stays flat. Scene changes, menus and partial XeSS reporting can bias the comparison. Look for repeated degradation on a long drive, texture gaps and lighting regressions. No laptop benchmark was available.

## Verification

Windows CI passed 106 selected tests (6 mip, 1 owned texture registry, 21 shader, 3 storage, 75 GPU). Five local log tests passed. The build omitted optional FSR 3.1 frame generation fixes because the FidelityFX SDK 2.4.0 sources were absent. Use XeSS generation with FSR upscaling. Two unused priority helpers also produced warnings. GitHub archive SHA-256 is `c85f2c2d6cfcc50762a33f5903493910dbbac3df3eec7ea39463dd49bfe757b5`.

## Historical releases

# G14 Build 7 on Vodka 0.9.2

[Source](https://git.gtahub.st/skuza/vodka/src/commit/330ec3044bb28214297d22537148ecd81efd78fd) · [Build 7 files](https://github.com/CodedHuman/vicecitadel/tree/1a66ee77e3d38f54e4e8474d6b2b552accf88528/vodka) · [CI](https://github.com/CodedHuman/vicecitadel/actions/runs/51524646689)

## Update and compatibility

The [official 0.9.2 release](https://git.gtahub.st/skuza/vodka/releases/tag/v0.9.2) moved distribution and launcher updates to GTA Hub. The script fetches the release tag and verifies its full commit ID before patching. The build ID now includes the upstream revision and patch digest. A matching launcher version alone does not identify a custom core.

[0.9.1](https://git.gtahub.st/skuza/vodka/releases/tag/v0.9.1) brought road and shadow replacements, streaming changes, low memory recovery, cleanup of expired render-target views and native RX 6000 lighting and shared computation optimizations. Build 7 uses upstream shader translation throughout, including its own descriptor and branch policies. This retires the previous custom translator fingerprint. The stock 0.9.1 to 0.9.2 cache guarantee does not cover Build 6. Keep the cache and allow a preparation pass.

## G14 decisions

- Retain bounded read-only texture placement and separate accounting, alias heap partitioning, reset protection, selective pipeline replay, RT slab trimming, and reduced scratch reservations. Let 0.9.2 own committed render-target priority and its new resource map for ray-tracing snapshots.
- Check idle frame-generation input pairs at most once every 30 frames during reuse. Skip a single-entry pool. The age checks still require both 300 frames and ten seconds. Only unheld pairs leave the pool, through the existing GPU retirement path. This reduces repeated CPU checks and may delay release until a later reuse. Frame generation uses its own pacing. The new upstream limiter alone cannot guarantee steadier XeSS output.
- Keep the established FSR and XeSS path. [RDNA 1.5.0-pre.3](https://git.gtahub.st/VGLALALA/vodka-rdna/releases/tag/v1.5.0-pre.3) includes experimental MVFG and raw reflections. The latter requires RTX hardware. [Larp-more-better #622](https://git.gtahub.st/github/larp-more-better--larp-more-better/pulls/622) targets premature cache eviction below target. The latest Build 5 logs show substantial time above budget, so this build retains pressure-based eviction without introducing a minimum cache size.

## Verification

Windows CI passed 21 shader, 3 storage and 82 GPU tests. The compiler flagged one unused for_texture_flags helper after upstream took over committed target priority. Four local log-tool tests also passed. GitHub reported SHA-256 `99cddf46c470343c70321780401d49d963fcac362e23758ebe48bdfb80906df6` for the archive. No RX 6700S hardware run was available. Check for stale textures, lighting changes and sustained frame times in ordinary play. Use the saved Build 6 folder if needed. Earlier installation and patch notes below apply only to their named builds.

## G14 Build 6 on Vodka 0.9.0

[Base](https://github.com/skuza-oss/vodka/tree/e71f45ab581e2a6e4562e3dd4413ee72a29add5b) · [Patch](https://github.com/CodedHuman/vicecitadel/blob/afe36d514798c742502572d0c5baa11b7a6d792b/vodka/g14.patch) · [Build](https://github.com/CodedHuman/vicecitadel/blob/afe36d514798c742502572d0c5baa11b7a6d792b/vodka/build.ps1) · [CI](https://github.com/CodedHuman/vicecitadel/actions/runs/51011979140) · [Archive](https://github.com/CodedHuman/vicecitadel/actions/runs/51011979140/artifacts/17530221601)

## What changed

- Move to [Vodka v0.9.0](https://github.com/skuza-oss/vodka/releases/tag/v0.9.0) for pacing, streaming and shader changes. Let upstream reserve burst space for frame generation, restore near textures after sustained pressure and reclaim decoded buffers through storage workers. At 2x the new budget calculation leaves 384 MiB beyond the ordinary margin. That reduces the target without allocating a dummy buffer. Do not stack the old pressure controller or the old low-RAM callback on top.
- Adapt [Zalthor's vodka-rdna #441](https://github.com/VGLALALA/vodka-rdna/pull/441) at c020da7. Build 5 put 644 members in one 1,404 MiB heap. On a tight budget, partition 0.9.0's final placed layout into smaller heaps with a 512 MiB goal. Preserve overlapping chains and tier-specific heap types. Cut only where rounding the next start down to the original alignment leaves prior resources intact. Oversized groups stay together. Tiled layouts stay unchanged. This gives Windows smaller units to move under pressure. It does not reduce the live render target data.
- Adapt the pointer deduplication in [xueyinsama's larp-more-better #518](https://github.com/larp-more-better/larp-more-better/pull/518) at b83e90c. Use the same inline set for ray-tracing snapshot buffers and UAV barriers. At the seventeenth distinct resource promote all keys once to a hash set. Preserve first-seen order, active leases, pending builds and command ordering.
- Adapt [HabibX34's Vodka #5237](https://github.com/skuza-oss/vodka/pull/5237) at 691d44d. During frame generation retire unused depth and motion-vector pairs after both 10 seconds and 300 frames. Only the pool may own the pair. Use the host retirement queue after unlocking. This is a small saving in these logs.
- Keep the existing scoped RDNA 2 shader passes, bounded title texture reuse, scratch limits, startup selection and reset protection. Identify separately placed title textures as shared-heap resources for the new residency logic. No new runtime switches.

## Build 5 evidence

The final Build 5 session in each uploaded file used 1080p FSR Performance, XeSS 2x and two levels down. Across all memory samples, including menus, 19.4% and 49.5% respectively reached the DXGI budget. The logs include extended pauses and different scenes. They do not measure comparable gameplay durations.

| UTC minute | Base / displayed FPS | Last VRAM / budget in MiB | Median present wait on hitches |
| --- | --- | --- | --- |
| Dec 21 07:24 | 28.3 / 56.6 | 6294 / 7004 | 14.0 ms |
| Dec 21 08:09 | 14.4 / 28.8 | 7519 / 6999 | 53.1 ms |
| Dec 22 02:18 | 13.1 / 25.7 | 7482 / 7029 | 48.9 ms |
| Dec 22 03:03 | 23.2 / 46.2 | 7622 / 7008 | 26.2 ms |
| Dec 22 04:12 | 18.5 / 37.0 | 7456 / 7010 | 26.8 ms |

The second session recovered while still above budget. Memory pressure is a contributor, and the readings alone cannot establish a leak. In the first session the final RT slabs held 748 MiB with 721 MiB leased. Retiring live resources prematurely risks corruption. The final unused texture cache was zero in both runs. These findings favor preserving the allocator's active ownership rules over larger blanket cache cuts.

Use `py -3 tools/session_windows.py --xess-active "path\to\launcher.log"` from the repository. This selects paired reports with at least 1.9 displayed frames per present. The table uses medians of these rates, not a time-weighted FPS average. The filter can exclude partial generation during stalls. Omit it for the complete timeline. Wait medians cover only logged hitches and memory samples are grouped by end minute.

## Verification

Windows CI passed 14 selected shader tests, 3 storage tests and 82 GPU tests. Four local Python tests passed. Archive SHA-256 `376cca63b0c2f330047e5152889602c9dbf0aa662d29fdc35a971195bbf2bbf6`.

The tests cannot predict AMD driver behavior or validate lighting and texture quality. A separate local reference simulation exercised 12,000 randomized layouts for overlap, alignment and byte accounting. The runtime log's `alias pool:` layout message gives the actual heap count. Check for missing geometry, stale textures and presentation stalls in ordinary play. Keep the previous package intact for recovery.

## Prior versions

## G14 Build 5 on Vodka 0.8.1

[Base source](https://github.com/skuza-oss/vodka/archive/da4549a766325faecbd58d7c0b830b1614d2b44b.zip) · [Patch](https://github.com/CodedHuman/vicecitadel/blob/13853fe9e4bc92b22c4bea43689e1b17356a3f81/vodka/g14.patch) · [Build script](https://github.com/CodedHuman/vicecitadel/blob/13853fe9e4bc92b22c4bea43689e1b17356a3f81/vodka/build.ps1) · [Windows CI](https://github.com/CodedHuman/vicecitadel/actions/runs/50740717770)

## Why this build

Two Build 4 sessions used 1080p, FSR Performance and XeSS 2x. The first used two levels down for textures and the second one. The scenes differed, so the runs cannot isolate the impact of texture quality. All times below are UTC. The FPS figures are medians of periodic reports within a minute. Memory percentages count budget samples, including loading and menus.

| Session | Early or recovered base / displayed FPS | Late base / displayed FPS | At or above budget across session | Final VRAM report in MiB |
| --- | --- | --- | --- | --- |
| Dec 20 | 30 / 59.7 at 07:30 | 13.2 / 26.7 at 08:24 | 21.1% | 7615 / 7028 |
| Dec 21 | 25.3 / 47.5 at 05:45 | 13.7 / 27.0 at 05:59 | 33.4% | 6802 / 7054 |

On Dec 20, the final report included 1054 MiB of geometry and 1080 MiB of ray tracing, with 763 of 790 MiB of RT slab space leased. Dropping idle caches alone cannot recover those live allocations. On Dec 21 free system RAM fell to 490 MiB earlier in the session. Only 2 of the last 900 samples reached the VRAM budget. At 05:59 the 727 logged hitches had median waits of 36.5 ms for presentation, 27.9 ms for GPU work and 0 ms for pipeline creation. Those are separate distributions among slow frames. The logs establish neither a leak nor the driver-level cause of the waits.

## Build 5 changes

- Adapt [all3n1k #4800](https://github.com/skuza-oss/vodka/pull/4800) at fcba2c9. Pool eligible read-only title textures separately from movable streamed textures to reduce individual residency requests. Count both allocators' growth since the last DXGI sample. ViceCitadel enables this automatically on valid effective budgets through 8 GiB. Stop authorizing new pool blocks when unused space reaches 64 MiB or projected use exceeds 93.75% of budget. Existing holes remain available. Disable the shim's second allocation attempt for these textures when growth is refused. Oversized resources and placement failures use the previous committed path. These checks govern optional growth and cannot cap total VRAM.
- Adapt [LOLQQ1 #4699](https://github.com/skuza-oss/vodka/pull/4699) at 8c2b534. Under physical RAM or commit pressure, notify a storage worker to clear cached decoded data and bypass cache fills until recovery. Active copies retain their references. The configured decoded cache was 192 MiB. Repeated reads may require extra CPU work.
- Start distant texture pressure at 91% and 94% of the effective budget. Release those steps below 89% and 92% with the existing frame timers. The nearest band retains its chosen detail under these preventive steps. They do not stack with the user's texture reduction. With two levels down, neither early step takes additional mips. The existing emergency response remains available.
- Keep Build 4's translator and RT lifetime rules. No new launcher flags. [#4926](https://github.com/skuza-oss/vodka/pull/4926) motivates earlier intervention but a fixed 7 GiB trigger can exceed the laptop's Windows budget. The broader [#4911](https://github.com/skuza-oss/vodka/pull/4911) governor and [RDNA #461](https://github.com/VGLALALA/vodka-rdna/pull/461) command scheduling changes remain separate to avoid simultaneous residency and barrier changes.

## Verification and limitations

Windows CI passed 14 selected shader tests, 2 storage tests and 56 GPU tests. The WARP test permits an early return on unsupported hosts. Three Python tests passed locally. The [artifact](https://github.com/CodedHuman/vicecitadel/actions/runs/50740717770/artifacts/17414191506) SHA-256 reported by GitHub and the upload step is `5ca944cb9951734aa0558a8f8914d5d28b9b4c6a094d1bd4645534392afd38ec`.

The upstream placement PR is opt-in and its driver trace was on NVIDIA. This G14 build enables a constrained variant without an extra switch. Watch for stale or missing textures after driving through multiple areas and for longer stalls if decoding repeats. Keep Build 4 installed. Windows CI cannot validate actual RX 6700S performance or visual correctness.

Run `py -3 tools/session_windows.py "path\to\launcher.log"` from this repository for the final session. The report groups memory windows by their end minute. A dash means no matching report. Slack measures unused title heap space and can exceed the admission threshold as textures are released. The tool reads logs locally and does not print local paths. Run `py -3 -m unittest discover -s tools` for its tests.

## G14 Build 4 on Vodka 0.8.1

[Source archive](https://github.com/skuza-oss/vodka/archive/da4549a766325faecbd58d7c0b830b1614d2b44b.zip) · [Patch](https://github.com/CodedHuman/vicecitadel/blob/ef84ff62173af8ff756bc65fbf4430a881553c45/vodka/g14.patch) · [Build script](https://github.com/CodedHuman/vicecitadel/blob/ef84ff62173af8ff756bc65fbf4430a881553c45/vodka/build.ps1) · [Windows CI](https://github.com/CodedHuman/vicecitadel/actions/runs/50455378342)

Build 3 was reported to stay mostly below 6 GB with less sustained degradation on the G14. This is a user observation, not a measured result for Build 4.

## Integration choices

- Keep the 0.8.0 CPU, streaming, AMD terrain and ray-query fixes and the 0.8.1 package version. The launcher hotfix comes from the official 0.8.1 distribution. ViceCitadel builds only the core and matching shaders.
- Retain the Build 3 RDNA 2 shader guards and ActivateRays optimization. Run shared-value placement before the new final branch cleanup so the AMD plain-branch normalization still runs after placement. Use the upstream best-fit detile allocator, including its tie-order test. Apply the depth-plane residency hint at the new lazy creation site.
- Adapt the block-local boolean optimization from [JonasGMorsch #4113](https://github.com/skuza-oss/vodka/pull/4113) at a7eccdd38979c6226f8fff8bc1dfd9067fd356a5. Scope it to RDNA 2 irradiance-cache shade (a53a7977fe762268) and verification (5a51983c7d66607b). Within those two shaders, keep one-bit AND, OR and XOR results local to each basic block. The other shader profiles stay unchanged by this optimization. The PR's broader RX 6800 results cannot predict RX 6700S performance. The compiler may emit extra instructions.
- Keep the established memory guards. Avoid extra offline worker concurrency from #4292 on the 16 GB laptop given its previous RAM and commit pressure. Keep stock reusable slabs and budget accounting. No new allocator, speculative budget increase, fast-math list or global shader switch is enabled.
- First launch from the custom 0.7.7 build can retranslate shaders and prepare pipelines. Keep the cache for reusable entries. Custom translator source fingerprints differ from the official verified profiles. Do not regenerate the stock compatibility pins to mask this.

## Validation

Windows CI passed 14 selected shader tests and 46 selected GPU tests. The archive SHA-256 is `9a8898ea8870107b3786b56f7a9af69554c1db21925bb2c38e37ac6f81cb3354`.

The build script selects shader and GPU library tests, including GI scope and operand width, value placement, offline/runtime settings parity, memory pressure and scratch allocation. These do not exercise real AMD hardware. During ordinary gameplay, watch for night lighting artifacts, stalls after sustained driving, and increasing memory use. No version comparison is required.

## Build 3 history (0.7.7)

The base is [6a4f304](https://github.com/skuza-oss/vodka/commit/6a4f304a73eb96a7ba3504a956ec93f4d6527614). Use the matching 0.7.7 launcher, runtimes and shader replacements. The source patch changes translation identity. Existing driver blobs can remain, but the first custom launch needs its own translation and pipeline preparation. The stock translator snapshot in upstream v072_cache_compat is intentionally different and is not a passing compatibility claim. No new environment variables are required or added.

## Shader decisions

- Adapt [#2848](https://github.com/skuza-oss/vodka/pull/2848) by HombaGay420 (50e64677) to keep joined descriptors per lane on AMD. This covers the descriptor part of #1632. RDNA 2 already leaves kills-go-on off by default. Keep the upstream lighting and water replacements. The 0.7.7 world-entry reports do not identify a confirmed culprit.
- Resolve empty-edge skipping to off by default on RDNA 2 in the shared offline and runtime policy. Preserve explicit overrides and other GPU defaults. This precaution may cost performance.
- Adapt [#3586](https://github.com/skuza-oss/vodka/pull/3586) by Neutralepflaume (7436c234), from soothad in eldavier888/vodka 13e6cae and conewaffler in larpcity/larp #6596, GPL-3.0-or-later. On RDNA 2 only, consider moving repeated pure arithmetic in the ActivateRays compute program (39f0e9aeb156a61c). Retain the pass only if it merges at least 3,000 instructions and 20% of the live program. The fixed hash guard avoids copying the IR of other programs. A report of a prolonged slowdown on RX 6600 motivated this change. No per-program trace establishes this as the cause on RX 6700S.

## Memory and startup

- Adapt hodenbaer's [#3679](https://github.com/skuza-oss/vodka/pull/3679) (3e8e725d) automatically on effective budgets up to 8 GiB. Limit optional predictions and detile scratch growth at 80%, restrict new growth to one arena at 88%, skip prewarming at 93%, and release idle reserves at 97%. [#3680](https://github.com/skuza-oss/vodka/pull/3680) (dc624419) fills the fullest same-frame arena that fits. CPU fallback can increase under load.
- Adapt [#3687](https://github.com/skuza-oss/vodka/pull/3687) (22068ee7) and [#3688](https://github.com/skuza-oss/vodka/pull/3688) (3948dd9b), also by hodenbaer. Scale RT instance-table reserves and retire idle cursors without dropping active references. After a 128 MiB release burst near the budget target, halve automatic unused texture retention temporarily. Retracing the route may incur extra uploads.
- From [VGLALALA/vodka-rdna #233](https://github.com/VGLALALA/vodka-rdna/pull/233) (904ba86b, jaxe, GPL-3.0-or-later), shorten idle copy retention on systems with up to 24 GiB installed RAM and prioritize depth and render resources over upload buffers using D3D12 eviction hints. Windows controls actual eviction. Keep 0.7.7's reusable copy slabs, pressure policy, geometry pools and fast-bcpack decoder. Do not layer a second heap allocator onto the same copies.
- Keep the G14 F10 restart protection, XeSS reservation and selective startup. With no explicit lazy choice, Auto uses history from 1,024 draws onward. The official launcher supplies an explicit choice. With lazy enabled, replay drawn keys by default and gate predictions on RAM and VRAM. This overlaps #3689. Leave thread priorities and worker counts at upstream defaults because CPU sizing in RDNA #236 still obeys memory throttles. No forced worker increase.

The historical notes below describe earlier revisions only. Build 3 replaces their patch. Windows tests cover policies and synthetic inputs. They cannot validate in-game shader output, sustained frame times or crash recovery. For a single-session check, start a save, drive through a populated area for 20 minutes and check the log for base frame times and memory pressure. Keep the prior build available if world entry fails.

The complete source inputs are the [base archive](https://github.com/skuza-oss/vodka/archive/6a4f304a73eb96a7ba3504a956ec93f4d6527614.zip), [Build 3 patch and build script](https://github.com/CodedHuman/vicecitadel/tree/f4e47014124c57b419261f4c6e07e21553f1035e/vodka). Upstream GPL and third-party notices apply.

## Historical builds 1 and 2

The build manages renderer resets and long-session memory pressure separately. A live renderer reset may allocate a second set of render targets while the first is still resident. Over a longer session, sparsely occupied copy heaps may also keep more memory allocated than their live buffers require.

## Second G14 build

- **Geometry.** On budgets below 10 GiB, each 4 MiB streamed geometry chunk can use its own heap. Releasing the last reference to a chunk can then free a whole heap, even if nearby geometry is still active. The allocator keeps up to eight, four or two empty heaps as pressure increases, trims older spares gradually and falls back to the general card pool if allocation fails. Adapted from [Vodka #2457](https://github.com/skuza-oss/vodka/pull/2457) at `e95dfe293334c3677c2cd7baf9125f4ca7ab1d16` for the pinned version's per-kind locks.
- **Sparse tiles.** Zero-user geometry and ray-tracing chunks stay mapped for 2 seconds at pressure level 0, 1.25 seconds at level 1 and 0.5 seconds at level 2 or above. Reacquiring a chunk invalidates the pending unmap. Existing queue waits and retirement fences still govern physical release. Frequent reuse can increase mapping traffic.
- **Texture relocation.** When slack in texture heaps is below 96 MiB, search for movable textures every fourth frame. From 96 to below 192 MiB, search every other frame. Above that, allow each frame. The worker still checks fragmentation and the submit path still publishes completed copies. These thresholds govern texture slack only.
- **Startup.** In Auto mode with at least 1,024 previously drawn pipeline keys, use recorded draws and quad variants plus bounded cutscene and sibling prediction. Compute pipelines still warm on creation. Smaller histories retain full replay. Unseen graphics permutations can cost time on first use. The runtime logs `ViceCitadel G14: pipeline replay plan` with the history count and selection decision.

## Changes retained from the first G14 build

- On a detected budget below 10 GiB, F10 saves reset-requiring changes for the next launch. This avoids initiating the observed reset while the old generation is live. It does not force-release resources, disable ray tracing, or prevent resets initiated by the title itself.
- Account for the XeSS proxy swap chain when reserving frame generation memory and label its multiplier and generator edits for restart.
- Adapt [#3040](https://github.com/skuza-oss/vodka/pull/3040) at `5a682a55319f32634a0dea37750be39349d8f4a2` for budget margins, allocation admission, streaming pressure, heap size, cache trimming and cold mirror demotion. Preserve stock lighting, command allocator retirement and shader paths. A cold mirror scan runs at most every four frames over target. Each pass can move at most 16 MiB or one eighth of the smaller free physical and commit amounts above 1 GiB. Missing data stops that pass. This is a limit on optional transfers, not a hard cap on memory.
- Adapt [#2155](https://github.com/skuza-oss/vodka/pull/2155) at `8b47c5e8bf36ead96e03962bb225eb2c9aeb4557` for reuse of freed ranges in copy heaps. Preserve resource lifetime tracking and stale-range clearing, with the growth guard applied at the new heap creation site. Neither patch requires a user-supplied environment variable.

These changes are experimental. Reuse may add clearing work, tighter admission may increase PCIe reads, and fewer retained textures can increase streaming. A Windows build and allocator tests cannot establish frame rate or VRAM savings on the laptop. Check a sustained drive and a busy mission using the same settings. Confirm that changing mirror quality shows next start and does not produce an immediate second heap. Compare base frame times, Copies, AliasPool and RayTracing after 10 and 25 minutes. A lower pressure level alone is insufficient because the streaming policy also changed.
