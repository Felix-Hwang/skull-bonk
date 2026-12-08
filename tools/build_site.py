"""Assembles the GitHub Pages site into _site/ from an explicit allowlist.

Source files (.blend, Blender scripts, tooling) stay in the repo but are never published.
index.html is rewritten for production: one stylesheet, plus modulepreload and preload hints for every file the game needs at boot.
Usage: python tools/build_site.py [output_dir]
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VENDOR = ROOT / "vendor" / "three"
MODELS = ROOT / "assets" / "models"
DEV_ONLY_MODELS = {"goblin.glb", "props.glb"}
PUBLISH = ["404.html", "manifest.webmanifest", "audio", "fonts", "icons", "img", "js"]

STATIC_IMPORT = re.compile(r"""(?:import|export)\s[^'";]*?from\s*['"]([^'"]+)['"]|import\s*['"]([^'"]+)['"]""")
STYLESHEETS = re.compile(r'(?:<link rel="stylesheet" href="css/(?!debug)[^"]+">\n)+')
MODULE_SCRIPT = re.compile(r'<script type="module" src="([^"]+)"')


def resolve_import(spec: str, importer: Path) -> Path:
    if spec == "three":
        return VENDOR / "three.module.min.js"
    if spec.startswith("three/addons/"):
        return VENDOR / "addons" / spec[len("three/addons/"):]
    return (importer.parent / spec).resolve()


def module_graph(entries: list[Path]) -> list[Path]:
    seen: dict[Path, None] = {}
    todo = list(entries)
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        if not path.exists():
            raise SystemExit(f"missing module: {path}")
        seen[path] = None
        if path == VENDOR / "three.module.min.js":
            continue
        for static, bare in STATIC_IMPORT.findall(path.read_text(encoding="utf-8")):
            todo.append(resolve_import(static or bare, path))
    return sorted(seen)


def runtime_models() -> list[Path]:
    return sorted(p for p in MODELS.iterdir() if p.is_file() and p.name not in DEV_ONLY_MODELS)


def preload_hints(modules: list[Path], models: list[Path]) -> str:
    lines = [f'<link rel="modulepreload" href="{m.relative_to(ROOT).as_posix()}">' for m in modules]
    lines += [f'<link rel="preload" href="{m.relative_to(ROOT).as_posix()}" as="fetch" crossorigin>' for m in models]
    return "\n".join(lines) + "\n"


def bundle_css(links: str, out: Path) -> None:
    sheets = [ROOT / href for href in re.findall(r'href="(css/[^"]+)"', links)]
    (out / "css").mkdir(parents=True, exist_ok=True)
    (out / "css" / "app.css").write_text("\n".join(s.read_text(encoding="utf-8") for s in sheets), encoding="utf-8")


def build_index(out: Path, modules: list[Path], models: list[Path]) -> None:
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    block = STYLESHEETS.search(html)
    if not block:
        raise SystemExit("index.html: stylesheet links not found")
    bundle_css(block.group(0), out)
    replacement = preload_hints(modules, models) + '<link rel="stylesheet" href="css/app.css">\n'
    (out / "index.html").write_text(html[:block.start()] + replacement + html[block.end():], encoding="utf-8")


def copy_tree(rel: str, out: Path) -> None:
    src, dst = ROOT / rel, out / rel
    if not src.exists():
        raise SystemExit(f"missing: {rel}")
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))
    else:
        shutil.copy2(src, dst)


def copy_files(paths: list[Path], out: Path) -> None:
    for path in paths:
        dst = out / path.relative_to(ROOT)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, dst)


def build(out: Path) -> None:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    entries = [ROOT / src for src in MODULE_SCRIPT.findall(html)]
    modules = module_graph(entries)
    models = runtime_models()
    build_index(out, modules, models)
    for rel in PUBLISH:
        copy_tree(rel, out)
    shutil.copy2(ROOT / "css" / "debug.css", out / "css" / "debug.css")
    copy_files([m for m in modules if m.is_relative_to(VENDOR)] + [VENDOR / "LICENSE"] + models, out)
    total = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
    print(f"site built: {out} ({total / 1e6:.1f} MB, {len(modules)} modules preloaded, {len(models)} models preloaded)")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "_site")
