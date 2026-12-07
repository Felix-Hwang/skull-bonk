"""Composes the Blender skull renders into the favicon, touch icon and PWA icons.

Render first with assets/blender/ui_brand.py, then: uv run tools/make_icons.py <render_dir>
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ICONS = Path(__file__).resolve().parent.parent / "icons"
SIZES = {"favicon-32.png": 32, "apple-touch-icon.png": 180, "icon-192.png": 192, "icon-512.png": 512}
CANVAS = 768
CORNER = 174


def compose(renders: Path, art_scale: float) -> Image.Image:
    plate = Image.open(renders / "app_bg.png").convert("RGBA").resize((CANVAS, CANVAS), Image.LANCZOS)
    art = Image.open(renders / "app_art.png").convert("RGBA")
    art = art.crop(art.getchannel("A").getbbox())
    ratio = CANVAS * art_scale / max(art.size)
    art = art.resize((round(art.width * ratio), round(art.height * ratio)), Image.LANCZOS)
    plate.alpha_composite(art, ((CANVAS - art.width) // 2, (CANVAS - art.height) // 2))
    return plate


def rounded(image: Image.Image) -> Image.Image:
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, CANVAS - 1, CANVAS - 1), CORNER, fill=255)
    result = image.copy()
    result.putalpha(mask)
    return result


def save(image: Image.Image, size: int, name: str) -> None:
    image.resize((size, size), Image.LANCZOS).save(ICONS / name, optimize=True)
    print(f"{name}: {size}px, {(ICONS / name).stat().st_size} bytes")


def main() -> None:
    renders = Path(sys.argv[1])
    app = rounded(compose(renders, 0.82))
    for name, size in SIZES.items():
        save(app, size, name)
    save(compose(renders, 0.66), 512, "icon-maskable-512.png")


if __name__ == "__main__":
    main()
