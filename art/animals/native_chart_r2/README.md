# Native animal artwork audit — 2026-10-08

Observed artwork only. L-28 OPEN. No simulation groups, runtime cadence, carrier
identity, pivots, atlas export or game acceptance inferred from these pictures.
Native pixels remain ignored/private; the inventory records source hashes.

Source: installed Crusader DE resources.assets, SHA-256
9567ebdce10ef16baf12cf49a9cbdfa064d6b159cdbf3b2d180ea6d04c79730a.
Helpers: chart_native_animals_r2.py and chart_native_animal_facings_r3.py.
The first samples normal indices every eight; the second shows contiguous
8-facing groups. Its inspected wolf/deer rows confirm eight interleaved
facings per sampled phase, rather than one-facing idles.

| Bank | Normal artwork | Alternative artwork | Observed coverage, approximate index ranges |
|---|---:|---:|---|
| body_wolf | 1056 | 384 | walk0–120; faster gait128–248; pounce/rearing256–632; sitting640–688; lie/rest696–792; arrow fall/corpse800–984; unarrowed fall992–1055 |
| body_hyena | 944 | 256 | walk/run/pounce0–472; sit/look480–544; arrow fall552–752; unarrowed fall760–943 |
| body_deer | 2056, within0–2103 with gaps | 640 | Gazelles: large horned0–447, medium antlerless472–919, juvenile944–1255, including grazing and lying. Arrow deaths begin1264/1560/1840; unarrowed deaths approximately1456/1744/2032. |

These are visual chart landmarks, NOT exact state headers or executable routing.
Attack versus idle subdivisions, alternative banks, age/offspring routing and
shadow support remain unresolved. body_wolf may be the dog/war-dog carrier;
do not globally replace caged dogs. Provisional hyena→wolf reserves lions for
future bears, but no carrier choice is author-approved here.

Reproduce with headless Blender-independent bundled Python plus existing
UnityPy dependency path, from repo root: run each chart helper. Original sprite
metadata comes from work/native_animals_r1/inventory.json. Private rendered
charts: work/native_animals_chart_r2/ and work/native_animal_facings_r3/.
A missing state/group must fall back to native art; no modulo frame guessing.
