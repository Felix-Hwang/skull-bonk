"""Turns the grey Blender slabs into light and shade overlays, and trims the brand renders, into img/ui/.

Render first with assets/blender/ui_frames.py and ui_brand.py, then: uv run tools/pack_frames.py <render_dir>
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops

OUT = Path(__file__).resolve().parent.parent / "img" / "ui"
LIGHT = (255, 255, 255)
SHADE = (14, 10, 66)
# name: (light gain, shade gain)
OVERLAYS = {"raised": (4.2, 4.0), "panel": (3.2, 3.2), "inset": (3.6, 4.0), "oct": (4.0, 3.8), "facets": (2.2, 2.4),
            "strip": (3.4, 2.6)}


def reference(grey: Image.Image, alpha: Image.Image) -> int:
    """The most common tone is the flat face; it stays transparent."""
    counts = grey.histogram(mask=alpha.point(lambda a: 255 if a > 250 else 0))
    total, running = sum(counts), 0
    for tone, count in enumerate(counts):
        running += count
        if running >= total / 2:
            return tone
    return 128


def overlay(source: Path, light_gain: float, shade_gain: float) -> Image.Image:
    art = Image.open(source).convert("RGBA")
    grey, alpha = art.convert("L"), art.getchannel("A")
    base = Image.new("L", art.size, reference(grey, alpha))
    light = ImageChops.subtract(grey, base).point(lambda v: min(190, round(v * light_gain)))
    shade = ImageChops.subtract(base, grey).point(lambda v: min(190, round(v * shade_gain)))
    colour = Image.composite(Image.new("RGB", art.size, LIGHT), Image.new("RGB", art.size, SHADE),
                             light.point(lambda v: 255 if v else 0))
    colour.putalpha(ImageChops.multiply(ImageChops.add(light, shade), alpha))
    return colour


def trimmed(source: Path, width: int) -> Image.Image:
    art = Image.open(source).convert("RGBA")
    art = art.crop(art.getchannel("A").getbbox())
    return art.resize((width, round(art.height * width / art.width)), Image.LANCZOS)


def save(image: Image.Image, name: str) -> None:
    path = OUT / f"{name}.webp"
    image.save(path, "WEBP", quality=90, method=6, alpha_quality=100)
    print(f"{path.name}: {image.width}x{image.height}, {path.stat().st_size / 1024:.0f} KB")


def main() -> None:
    renders = Path(sys.argv[1])
    OUT.mkdir(parents=True, exist_ok=True)
    for name, gains in OVERLAYS.items():
        save(overlay(renders / f"{name}.png", *gains), name)
    save(trimmed(renders / "wordmark.png", 640), "wordmark")
    save(trimmed(renders / "pointer.png", 64), "pointer")


if __name__ == "__main__":
    main()
