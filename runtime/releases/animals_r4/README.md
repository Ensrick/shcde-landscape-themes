# LandscapeAnimals0.2.2 candidate — not installed

Native64PPU import and corrected bank handedness;64-sample native-size animal
rendering reuses the established Byzantine troop helpers. All prior0.2.1 driver,
placement/save/stat/native hook behavior is preserved. AnimalArt differs from R2
only at Sprite.Create PPU100->64. Source model/animations are unchanged.

See art/animals/visual_r4 and docs/ANIMAL_SPRITE_PIPELINE.md. Human pilot review,
full bank/packing and closed-game guarded install gates remain pending. Do not
copy this unreviewed candidate into the game. Boar behavior is still withheld.

2026-10-12 completed offline bank:4504 finished frames,46 action jobs in all8
facings; exact7792 native keys/11 atlases with decoded RGBA/pivot roundtrip.
All body alpha/bounds and original8 source scene hashes verified. Existing
Animal Review App updated with corrected sprite/action/facing/size controls,
separate notes,208 original app/media leaves preserved. Original installed0.2.1
is unchanged;0.2.2 remains PROPOSED until author preview and guarded install.

Headless app UI verification passes368 direction/action loops,704 first/last
frame loads,play/pause/step,notes,size comparison and preserved3D mode;zero
page errors. This is offline verification, not the author's native verdict.
