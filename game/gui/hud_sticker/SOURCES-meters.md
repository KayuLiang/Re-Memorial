# Sources — 2026-11-11

## Author assets and reference

- Author PSD: `E:/DOWNLOAD/IMG_2464(3).psd`, 2560×1440. Read-only; source file was not edited.
- Author-provided Cult of the Lamb reference: `C:/Users/19512/AppData/Local/Temp/codex-clipboard-f612a35c-e51e-4c00-8c8c-6afe14ab62dc.png`. Used to study bottom-up liquid fill, dark empty space, light foreground symbols and visible irregular edging. No game icon or circle pixels were copied into the components.
- PSD layers, numbered in source traversal: 61 mood outer, 62 mood inner, 64 original mood locator contour (retained in the trace data but replaced in the preview by the user-requested circle/tangent construction); 56 energy outer, 58 energy fill, 59 energy locator contour; 67 circle outer, 68 circle rim and inner slot.
- Flag backgrounds were redrawn as SVG on 2026-11-23 at the author’s request. They use an 8px perpendicular border and a symmetric 60px V notch, with the original dimensions and colors. The PNG references came from PSD layer pairs 83+82, 86+85, 80+79, 89+88, 92+91. The navigation pictograms remain the licensed library originals listed below.
- Alpha/colour masks were traced with Potrace through the existing project toolchain. Paths preserve the authored contours, simplify subpixel raster noise, and keep fills independently editable. The circle artwork contains no new hand-authored icon paths.

The Mood locator container is now constructed from an exact R26 circle and two tangents meeting at 60°, per the author's explicit redesign request. The walking pictogram remains an unmodified library original. The user explicitly selected option B on 2026-11-11: Google Material Symbols Rounded directions_walk (weight 700, fill 1). It is now used in the main preview and exports; original paths are unchanged. The same 32px sizing and color treatment shown in the comparison are retained.

## Original icon library

MingCute **Core Filled**, the same selected style already used for the cassette weather and dialogue controls. Original paths are unchanged. Ordinary color and proportional size treatment only; the dark underlay reuses the same glyph at a larger size.

| Role | Original asset |
| --- | --- |
| Balance | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/currency-dollar-2.svg |
| Health | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/heart.svg |
| Magic | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/star.svg |
| 药盒 | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/capsule.svg |
| 手机 | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/cellphone-2.svg |
| 背包 | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/backpack.svg |
| 骰组 | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/dices.svg |
| 人物 | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/file-user.svg |
| Mood locator (approved B) | https://github.com/google/material-design-icons/blob/master/symbols/web/directions_walk/materialsymbolsrounded/directions_walk_wght700fill1_24px.svg |
| Previous locator / comparison only | https://github.com/mingcute-design/mingcute-icons/blob/main/packages/svg/core-filled/walk.svg |

- License: Apache-2.0, permitting commercial use under its terms. Official source: https://github.com/mingcute-design/mingcute-icons/blob/main/LICENSE
- Local notices: `icons/LICENSE-MingCute.txt` and `icons/LICENSE-Material.txt`. Google official license: https://github.com/google/material-design-icons/blob/master/LICENSE
- `currency-dollar.svg`, `location.svg` and `lightning.svg` were inspected during preparation but are not used by the displayed components.
- Typeface: existing project Noto Sans SC Black; OFL notice remains in `../hud_type_stickers_20261110/fonts/NotoSansSC-OFL.txt`.

## Existing game rules

- `game/ui/rm_hud_flat.rpy:160–174`: the five navigation entries, left to right: 手机, 药盒, 背包, 骰组, 人物. This follows the right-to-left story unlocks in `game/story/1-1-2.rpy`: 人物/骰组 at line 5, 背包/药盒 at lines 115–116, 手机 at line 189. The preview uses the already approved MingCute Core Filled family for their pictograms; original SVGs are retained under `icons/` with unchanged paths.
- `game/systems/rm_core.py:195` and `:3340`: Mood clamped to −100…100.
- `game/ui/rm_hud_flat.rpy:100`: current Mood needle mapping places zero at midpoint.
- `game/systems/rm_core.py:668`: dynamic energy maximum.
- `game/systems/rm_core.py:612`: health maximum from formal CON; legal extrema14 and144.
- `game/systems/rm_ui.rpy:28`: existing display helper fields for Mood, energy and health.
- `game/ui/rm_hud_flat.rpy:116`: magic is a reserved, unenabled slot.
- No implemented money/MP maximum is used or introduced here. The author explicitly approved visual-only empty/half/full samples in this conversation.
