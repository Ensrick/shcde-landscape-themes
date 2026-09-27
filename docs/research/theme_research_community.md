# SHCDE landscape retheme: community research (2026-09-26)

Method: WebSearch + WebFetch (Nexus, ModDB, modstalgia, PCGamingWiki pages returned HTTP 403 to WebFetch; Nexus data pulled via the public Nexus v2 GraphQL API instead), plus the local SHCDE-SE fork docs (v2.10.4). Raw Nexus listing: `nexus_p*.json`, `nexus_desc.json` in this scratchpad.

## 1. "Stronghold 1 DE landscape ported into Crusader DE"

**NOT FOUND / unconfirmed.** No public project matching this was located.
- Nexus SHCDE catalogue: 238 mods (GraphQL `totalCount`, game id 7959). Keyword filter (texture/terrain/landscape/green/grass/winter/snow/tile/tree/reskin/europe/asset) hit no landscape or tileset mod. Visual mods found: Unofficial Retro Patch (#26), Lilium CAS/Color Reshade (#34), a scribe texture swap (#18), portrait remakes (#13). Source: https://api.nexusmods.com/v2/graphql (query in this session), game page https://www.nexusmods.com/games/strongholdcrusaderdefinitiveedition/mods
- Nexus Stronghold DE catalogue has only 8 mods, none Crusader/landscape related (same API).
- Steam threads only show wishes: "I hope after they create Crusader DE some1 will create some mod Stronghold Europe for Crusader." https://steamcommunity.com/app/2140020/discussions/0/6892266032693494613
- Could not search: Discord servers (Suschi's World, UCP, Rawra), ModDB/GameBanana listings (403 / no listing text), Steam Workshop item search. If the user heard this in a Discord, it is likely WIP there. [unverified]
- Licensing of such a port: unknown. Any SH1 DE -> SHCDE port would necessarily redistribute Firefly SH1 DE art unless it is shipped as a "extract from your own install" tool (see Retro Patch model below).

## 2. Existing reskin / terrain mods and how they swap

Classic Crusader (2002/HD):
- **Stronghold Europe / Stronghold Europe HD** - the known "green Crusader": green landscapes, birch trees, wolves, European lords, own campaigns. Started 2009, many modders over ~8 years. https://www.moddb.com/mods/stronghold-europe , https://modstalgia.com/stronghold-crusader/mods/stronghold-europe-hd (both page texts via search snippets; direct fetch 403). Install is global file replacement alongside UCP: https://steamcommunity.com/sharedfiles/filedetails/?id=2608350502
- Technique (classic): replace `gm1` files globally. Porting SH1 ground via `tile_land3.gm1` / `tile_land8.gm1` "has one very negative effect ... Since the original Stronghold has very different ground types Crusader responds wrong ... the ground on high and medium plain is going to be replaced with wrong types." Recommendation: replace other files but keep ground/animal/troop types. Hypernova90, 2009-01-17: https://stronghold.heavengames.com/cgi-bin/forum/display.cgi?action=st&fn=4&tn=3475 . Relevant lesson: ground art is indexed per tile-type slot, so a retheme must keep slot meaning 1:1.
- All classic swaps are whole-install, not per-map. No per-map theme switch found anywhere. [no counter-evidence found]

SHCDE:
- **Unofficial Retro Patch** (BALOTIAS, Nexus #26, 2025-08-16): exe that pixelates the user's own installed textures in place for SH DE and SHCDE, with backups. Ships no Firefly art. https://www.nexusmods.com/strongholdcrusaderdefinitiveedition/mods/26 (text via GraphQL). This is the permission-safe distribution model: transform local files, don't redistribute them.
- **Scribe texture swap** (#18): made with UABEA, user drops replaced files into `Stronghold Crusader Definitive Edition_Data` (whole Unity asset file replacement, redistributes modified Firefly asset files). https://www.nexusmods.com/strongholdcrusaderdefinitiveedition/mods/18
- **UML** (SuschisWorld, #30): mod manager claiming support "from simple texture replacements" to AI lords; file-replacement with backups and conflict prompts. https://www.nexusmods.com/strongholdcrusaderdefinitiveedition/mods/30
- **SHCDE-SE Asset API** (local fork, `shcde-script-extender/docs/guides/asset-api.md`): runtime overrides, no game-file edits. Individual sprite overrides (`Override/Sprites/<name>-<idx>.png` + `_m.png`), and experimental whole-group Atlas Overrides at `Override/Atlas/<gmFileName>/atlas.dds|png + atlas.json`, explicitly supporting `tile_*` (e.g. `tile_land8`) and `tree_*` (`Tree_Oak`, `tree_pine`) groups, with a `Foliage` material for trees (lines 241-263, 270-418). Partial overrides fall back to vanilla frames. Overrides are global per installed mod; no per-map toggle is documented. [per-map switch would need custom code]

## 3. What SHCDE's engine uses for graphics

- Unity front end: BepInEx 5 bootstrapper and "Preview tightly packed unity sprite atlases" tool by Rawra: https://gitlab.com/api/v4/groups/rawra-stronghold-crusader/projects , https://gitlab.com/rawra-stronghold-crusader/shcde-sprite-previewer
- Sprites are Unity sprite atlases but still named/grouped by the legacy GM file names (`body_archer`, `tile_land8`, `tile_castle`, `tree_birch-42` example) - SE asset-api.md lines 252, 337, 412-417. Game ppu = 64.
- For SH DE (same Firefly remaster tech): graphics are "just plain old unity assets"; core game logic is a custom C++ DLL. https://steamcommunity.com/app/2140020/discussions/0/3809534648470562136/ (community analysis, not Firefly).
- 4K: DE supports up to 4K UHD with zoom; units redrawn frame by frame from source art. https://www.windowscentral.com/gaming/pc-gaming/stronghold-crusader-definitive-edition-easy-recommendation , https://simulationdaily.com/news/stronghold-crusader-definitive-edition-graphics/ (latter also claims "foliage to the landscape will also be 3D" - pre-release statement, conflicts with the 2D tile/tree atlases in SE docs [unverified which is current]).
- Map format (classic, reverse-engineered by sourcehold): map = zip of sections; tile sections are multiples of 80400 tiles; one section holds terrain "roughness" patches but "the terrain type is mysterious". https://github.com/sourcehold/sourcehold-wiki/blob/master/Map-sections-overview.md , https://github.com/sourcehold/sourcehold-maps/wiki/Map-sections . SHCDE map format: no public spec found [unverified whether terrain is stored as type enums]. Editor ground palette (desert types, boulders, rocks, iron, marsh, oil; sea/river): https://maptoplay.com/docs/stronghold-crusader-de/export-and-map-editor

## 4. Official stance / tools

- Winter Update (Feb 2026): Steam Workshop for maps, lords, scenarios, AIV/AIC, custom skirmish trails; Castle & CPU Lord editor. https://www.pcgamer.com/games/rts/stronghold-crusader-definitive-edition-gets-a-massive-update-introducing-steam-workshop-support-10-new-maps-and-a-10-mission-cooperative-campaign/ , https://www.ingamenews.com/2026/02/stronghold-crusader-definitive-edition.html . No official asset/texture mod support mentioned; SE's Workshop `.map`-wrapped mods are a community mechanism (local CLAUDE.md for the SE fork).
- UCP team (demo era): DE UCP would mean starting "almost from scratch"; not working on it. https://github.com/UnofficialCrusaderPatch/UnofficialCrusaderPatch/blob/main/NEWS.md
- No Firefly statement on modding/redistributing art found. Firefly Q&A page text not retrievable: https://fireflyworlds.com/2025/02/14/your-questions-answered-about-stronghold-crusader-definitive-edition/ [unverified]. User's own Firefly refusal (memory) is the operative constraint.

## Implications for the theme toggle (analysis, not sourced)
- Per-map switching does not exist in any found mod; SE atlas overrides are the closest primitive (tile_*/tree_* supported). A runtime toggle would need to register/unregister overrides per map load.
- Distribution without Firefly art: follow Retro Patch pattern (tool derives assets from the user's own SH DE/SHCDE install) or ship only original art.
