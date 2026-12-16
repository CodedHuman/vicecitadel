# G14 memory policy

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

## Source

Vodka and the adapted code are distributed under GPLv3. The complete inputs are the [pinned source](https://github.com/skuza-oss/vodka/archive/0f331e0875b1fec4acfb663a098a4d4bd7bc0fdc.zip), [local patch](../vodka/g14.patch) and [build script](../vodka/build.ps1). The script fetches the exact revision and checks that the patch applies before compilation. Upstream notices apply to their respective components.
