"""Apply scoped changes only inside the owned isolated runtime candidate."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT/'runtime/releases/mixed_palettes_r1/src'
def edit(name,replacements):
    p=SRC/name;s=p.read_text()
    for old,new in replacements:
        assert old in s,(name,old);s=s.replace(old,new)
    p.write_text(s,encoding='utf-8',newline='\n')
edit('ThemePlugin.cs',[
 ('public const string Version = "0.2.7"','public const string Version = "0.3.0"'),
 ('state.Install();','state.Install();\n                var palettes = new PlacementPalettes(logSource, state);'),
 ('var button = new ThemeButton(logSource, state, theme);','var button = new ThemeButton(logSource, state, theme, palettes);')])
edit('ThemeMapLifecycle.cs', [('state.Set(false, reason);','state.Set(false, reason);\n            PlacementPalettes.Current?.BeginMap();')])
edit('ThemeButton.cs',[
 ('private readonly ThemeArt art;','private readonly ThemeArt art;\n        private readonly PlacementPalettes palettes;'),
 ('ThemeButton(ManualLogSource log, ThemeState state, ThemeArt art)','ThemeButton(ManualLogSource log, ThemeState state, ThemeArt art, PlacementPalettes palettes)'),
 ('this.art = art ?? throw new ArgumentNullException(nameof(art));','this.art = art ?? throw new ArgumentNullException(nameof(art));\n            this.palettes = palettes;'),
 ('string label = !art.Available ? "Theme: no art" : state.Themed ? "Theme: " + Title(art.Name) : "Theme: Desert";','string label = "Place: " + Title(palettes.Map.Selected);'),
 ('state.Set(!state.Themed, "Map Editor button");','palettes.Map.Select(palettes.Map.Selected == PaletteMap.Desert ? PaletteMap.Byzantine : PaletteMap.Desert);\n                log.LogInfo("Editor placement palette: " + palettes.Map.Selected + "; existing objects unchanged.");'),
 ('Content = "Theme: Desert"','Content = "Place: Desert"')])
edit('TreeArt.cs',[('gm == 29 || gm == 30','gm == 29 || gm == 30 || gm == 70')])
edit('TreeSwap.cs',[
 ('!state.Themed || !HandledGroup(file)','!HandledGroup(file)'),
 ('if (pixieDepth != 0 || !HandledGroup(file)', 'if (pixieDepth != 0 || !(PlacementPalettes.Current?.ThemedGhost ?? state.Themed) || !HandledGroup(file)'),
 ('GameSprite pixie = entry.Body;\n            if (pixie?.sprRenderer == null) return;',
  'GameSprite pixie = entry.Body;\n            if (pixie?.sprRenderer == null) return;\n            var identityTile = map.getMapTile(pixie.mapX, pixie.mapY);\n            if (identityTile == null || !(PlacementPalettes.Current?.ThemedTree(identityTile.gameMapX, identityTile.gameMapY, entry.GM) ?? state.Themed)) return;'),
 ('bool wanted = state.Themed;','bool wanted = true;'),
 ('int revision = state.Revision;','int revision = state.Revision + (PlacementPalettes.Current?.Revision ?? 0);'),
 ('if (wanted) Apply(map, entry);','var identity = map.getMapTile(entry.Body.mapX, entry.Body.mapY);\n                        bool themed = identity != null && (PlacementPalettes.Current?.ThemedTree(identity.gameMapX, identity.gameMapY, entry.GM) ?? state.Themed);\n                        if (themed) Apply(map, entry);')])
print('OWNED_RUNTIME_WIRED')
