# G14 memory policy

The build addresses two independent risks. A live renderer reset may allocate a second set of render targets while the first is still resident. Over a longer session, sparsely occupied copy heaps may also keep more memory allocated than their live buffers require.

- On a detected budget below 10 GiB, F10 saves reset-requiring changes for the next launch. This avoids initiating the observed reset while the old generation is live. It does not force-release resources, disable ray tracing, or prevent resets initiated by the title itself.
- Account for the XeSS proxy swap chain when reserving frame generation memory and label its multiplier and generator edits for restart.
- Adapt [#3040](https://github.com/skuza-oss/vodka/pull/3040) at `5a682a55319f32634a0dea37750be39349d8f4a2` for budget margins, allocation admission, streaming pressure, heap size, cache trimming and cold mirror demotion. Preserve stock lighting, command allocator retirement and shader paths. A cold mirror scan runs at most every four frames over target. Each pass can move at most 16 MiB or one eighth of the smaller free physical and commit amounts above 1 GiB. Missing data stops that pass. This is a limit on optional transfers, not a hard cap on memory.
- Adapt [#2155](https://github.com/skuza-oss/vodka/pull/2155) at `8b47c5e8bf36ead96e03962bb225eb2c9aeb4557` for reuse of freed ranges in copy heaps. Preserve resource lifetime tracking and stale-range clearing, with the growth guard applied at the new heap creation site. Neither patch requires a user-supplied environment variable.

These changes are experimental. Reuse may add clearing work, tighter admission may increase PCIe reads, and fewer retained textures can increase streaming. A Windows build and allocator tests cannot establish frame rate or VRAM savings on the laptop. Check a sustained drive and a busy mission using the same settings. Confirm that changing mirror quality shows next start and does not produce an immediate second heap. Compare base frame times, Copies, AliasPool and RayTracing after 10 and 25 minutes. A lower pressure level alone is insufficient because the streaming policy also changed.

## Source

Vodka and the adapted code are distributed under GPLv3. The complete inputs are the [pinned source](https://github.com/skuza-oss/vodka/archive/0f331e0875b1fec4acfb663a098a4d4bd7bc0fdc.zip), [local patch](../vodka/g14.patch) and [build script](../vodka/build.ps1). The script fetches the exact revision and checks that the patch applies before compilation. Upstream notices apply to their respective components.
