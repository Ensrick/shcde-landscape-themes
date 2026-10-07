# Landscape asset provenance — required before use

The existing licence rule predates this audit. A downloaded file sitting in
Downloads, an archive name or an attractive render does not establish permission.
Do not ask the author to recover sources as a prerequisite to routine art work:
recover evidence from the files/download history yourself, or use an original
replacement or another verified source within the authorized scope.

## Machine-readable inventory

`docs/assets/landscape_assets.json` records every current source file in the seven
local `assets_src/` ground-model/material directories, plus the original limestone
generator. Each asset has author, source, licence, evidence, verification date,
intended use and per-file SHA-256/size. All files belonging to a blend are included,
even maps not used by the current shader. Renders record actual used inputs and
derivative recipes separately in their round manifest. The inventory does not
certify unrelated unit art, trees, AI houses or native game frames; their own
ledgers still apply. Tree sources are recorded in `art/trees/README.md`.

For new third-party assets, verify the actual product's primary source page/API
or the included licence. Save its stable URL, creator, precise licence/version,
verification date, permitted intended use, licence evidence and archive/file
hashes. Add credits before importing. For release-relevant assets also update the
main project's `tools/release/third_party_models.json` as required by CONVENTIONS.
Do not substitute a similarly named asset's licence or infer CC0 from "free".
Record restrictions separately; no AI processing or redistribution beyond the
verified permission. Evidence summaries must distinguish facts from assumptions.

Archive receipts use filenames/storage categories and hashes, not personal paths.
When NTFS download metadata helps recover a source, remove query strings/signatures
before recording it. Preserve original input files, then record derivative scripts,
settings, input hashes and output hashes. For original art, name the authoring
source and authorship; do not invent a CC0/MIT art licence on the owner's behalf.

## Gate and current stone resolution

```text
python tools/check_asset_provenance.py --manifest work/mediterranean_grass_r13/manifest.json
```

This checks actual bytes against the round manifest and registry. It rejects
missing registration, duplicate paths, incomplete or UNVERIFIED imported assets,
changed hashes and paths outside the repository. Unverified inventory entries
may remain as references; a render may not use them. The R13 renderer also calls
the gate **before building its scene**, covering the three imported ground packs,
their external textures and the original stone generator. Its review script calls
the gate again. Other renderers must adopt the same preflight before reusing an
old source; this is not yet a universal interception of Blender file imports.
Manifest authors must list every imported blend, image, sound and other art input;
a manifest omission is not permission. Use `assets_src/` for imported art so the
gate can recognize it. Extend the schema/check before using a different storage
location or asset family.

The legacy `stone_small_abc.blend` predates the 2026-10-04 conventions. Matching
local archives and CGTrader file ID 3821243 establish where it came from, but not
the exact product, creator or licence. It remains UNVERIFIED and unused in R13.
It is retained for reference; no guessed attribution is added. Existing installed
legacy outputs have not been audited or silently removed by this preview task.

The original stone generator has an explicit LF checkout rule in `.gitattributes`
so its registered byte hash survives cloning on Windows with autocrlf enabled.

The author authorized original replacements. R13's five limestone shapes and
procedural material come entirely from `tools/create_mediterranean_stones.py`.
Their recipe and all placements are recorded in the render manifest. There is
no dependency on the unidentified stone model or its textures. Public release
licensing of original project art remains an owner decision.

## R2 original surface-helper gate extension — 2026-10-06

Rocky R2 registers its geometry and surface-shader helpers before use. The gate
now validates any registered code asset against the registry, rather than
allowing all non-stone Python files to bypass asset verification. Unregistered
`mediterranean_surface_detail*` helpers fail closed, as stone helpers do.
Original procedural art still needs author/source/recipe/hash records and a
separate public-licence decision. Frozen older manifests retain their own
checker hash; use their recorded commit when reproducing historical evidence.
