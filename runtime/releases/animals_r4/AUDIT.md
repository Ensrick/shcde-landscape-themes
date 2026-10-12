# LandscapeAnimals0.2.2 visual candidate audit

Not installed; author review required. L-28 remains OPEN.

Failed0.2.1 startup correction is retained. New code is limited to Sprite.Create
PPU100->64 and version strings0.2.1->0.2.2; production native hooks, placement,
identity, save, variants, statistics and behavior sources remain unchanged.

Actual-source tests: old facing expression fails NATIVE_FACING_HANDEDNESS
at direction1; old import separately fails NATIVE_PPU. New source passes14
checks. R4 process-owner lifecycle passes21, unchanged placement/table/save
kernel34 and installed API metadata bindings43. These do not run native Unity
playback. All8 approved scene hashes remain exact after read-only export.

The full4504-frame/46-job raw manifest exactly covers the native plan in all
8 directions. All recorded facing transforms match Blender float32 values
exactly; ideal-angle deviation at most0.00000501 degrees. Strict double-only
angle probes failed on ordinary float32 roundoff, not a render orientation error.
The packing check uses a documented0.0001-degree bound.

Rendering uses exact byte-pinned troop helper functions,64 Cycles samples,
filter.75, fixed camera/model turntable, fixed per-species scale. Finishing and
exact7792-key atlas roundtrip still pending at this checkpoint.

Independent audit of render mapping,107 pilot images and full packing source
found no pilot blocker; native metadata is now pinned before packing. Review
uses distinct species/action/phase-count/direction/phase keys. Packer does no
resizing or duplicate finishing; alternate images retain native lower-body cuts.

Remaining: complete finished pixels/alpha bounds, atlas roundtrip, committed
export build/dependency/whole ABI preflight, author preview approval, guarded
closed-game installation and author visible gameplay acceptance. The native
editor icon/placement ghost is unchanged. Boar remains disabled.
