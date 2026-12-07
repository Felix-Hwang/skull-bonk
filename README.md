# SKULL BONK

A low-poly 3D survivor game for the browser, built with three.js and Blender. You play a skeleton that fights on its own while waves of monsters close in. It runs on PC and mobile and needs no install.

**Play:** https://felix-hwang.github.io/skull-bonk/

![SKULL BONK](.github/social-preview.png)

## Overview

- Survive 10 minutes against 10 monster types, then defeat the final boss, the Furious Goblin King, to win.
- There are 9 weapons (6 of them evolve) and 20 items. Chests fall from the sky, and the map has shrines.
- Spend the soul shards you earn at the Soul Altar for permanent upgrades.
- Available in English, Korean, Simplified Chinese and Malay.

## Rules

- Your skeleton attacks the nearest enemy automatically. You move and jump to stay out of reach.
- Defeated enemies drop gems. Collect them to level up, then pick a new weapon or stat boost. You can reroll or banish cards.
- Max a weapon to level 5 and find its partner item in a chest to evolve it.
- Red rings warn of boss slams, charging enemies and enemy rings closing in on you. Leave the circle before it hits.
- Shrines offer a blessing, a challenge or healing.
- You lose when your HP reaches zero. You keep your soul shards even if you lose or give up.
- Win by surviving until 10:00 and defeating the final boss. After that you can keep going in Endless mode.

## Controls

| | Controls |
| --- | --- |
| PC | WASD move, mouse drag or Q/E camera, wheel zoom, SPACE jump (press again in the air to double jump), ESC or P pause |
| Mobile | Drag the left side to move, drag the right side for the camera, use the jump button, tap ❚❚ to pause |

## Project layout

| Path | Contents |
| --- | --- |
| `index.html`, `404.html`, `manifest.webmanifest` | Page entry points |
| `js/`, `css/` | Game code and styles. `js/debug/` loads only with `?debug` |
| `vendor/three/` | three.js 0.170.0 and the addons the game imports, served from this repo |
| `fonts/`, `icons/`, `img/` | Do Hyeon font subsets, app icons, UI art (`img/ui/`), monster portraits and the link preview image |
| `assets/models/` | glTF models and map data the game loads |
| `assets/blender/`, `assets/*.blend` | Blender sources and scripts that produce `assets/models/` |
| `tools/` | Site build, dev server, asset viewer, and generators for icons, fonts, vendored three.js and the social image |

## Development

Serve the repository root without a build step (`?debug` adds a bench panel and frame stats):

```powershell
uv run --no-project python tools/dev_server.py 8767
```

Build the same bundle that GitHub Pages publishes and serve it:

```powershell
uv run --no-project python tools/build_site.py
uv run --no-project python -m http.server 8766 -d _site
```

The build merges the stylesheets into one file and adds `modulepreload` and `preload` hints so every script and model downloads in parallel while the loading screen is up. Nothing loads from a CDN.

Regenerate generated files with `uv run tools/subset_fonts.py` (fonts, after changing any text), `uv run tools/vendor_three.py` (three.js) and the UI art below. Open `tools/viewer.html` from the dev server to inspect the character models.

### UI art

Icons, bevelled frames, the wordmark and the app icon are modelled and rendered in Blender. With `assets/skull_bonk_assets.blend` open (the monster icons use its rigs), add `assets/blender` to `sys.path` and run `ui_icons.build(dir)`, `ui_frames.build(dir)` and `ui_brand.build(dir, font)`, where `font` is a TTF copy of `fonts/DoHyeon-latin.sub.woff2`. Then pack the renders:

```powershell
uv run tools/pack_icons.py <dir of icon renders>
```

```powershell
uv run tools/pack_frames.py <dir of frame and brand renders>
```

```powershell
uv run tools/make_icons.py <dir of frame and brand renders>
```
