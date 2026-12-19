"""Prepare the tracked, offline Prism skill from the same tested examples as Pages."""
import base64
from hashlib import sha256
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / "build"
SKILL = ROOT / "skill" / "prism-reports"
REFS = SKILL / "references"
MEDIA = SKILL / "assets"
CLASSIC = "pr issue lab compare tech weekly brief cost outage cache bundle".split()
DENSE = CLASSIC[:5]
STYLES = "silver glass journal press grid ink".split()
KINDS = "hero metrics compare poster".split()
CHARTS = ("pulse detail violin interval dumbbell slope waterfall optical matrix stack "
          "routing plume orbit terrain tide silk").split()
URI = re.compile(r"data:(?:image/(?:png|webp)|font/woff2);base64,([A-Za-z0-9+/=]+)")
ART = ["assets/inter.woff2", "assets/chip.png", "assets/field.webp", "assets/calendar.webp",
       "assets/bundle.webp", "dense/wave.webp", "charts/matrix.webp", "charts/plume.webp",
       "sections/silver.webp", "sections/glass.webp"]


def files():
    return sorted(p for p in SKILL.rglob("*") if p.is_file() and
                  "__pycache__" not in p.parts and not p.name.startswith(".") and
                  p.suffix not in (".pyc", ".pyo"))


def build_references():
    # Only update generated files. Editorial notes, prompts and scripts live in the repo.
    for folder in (MEDIA, REFS / "dense", REFS / "sections", REFS / "charts"):
        folder.mkdir(parents=True, exist_ok=True)
    media = {}
    for path in ART:
        src = ROOT / path
        target = MEDIA / src.name
        if src.suffix == ".png":
            target = target.with_suffix(".webp")
            subprocess.run(["convert", str(src), "-define", "webp:lossless=true", str(target)], check=True)
        else:
            shutil.copyfile(src, target)
        media[sha256(src.read_bytes()).digest()] = target

    def html(src, dest):
        def local(match):
            digest = sha256(base64.b64decode(match[1], validate=True)).digest()
            return Path(os.path.relpath(media[digest], dest.parent)).as_posix()

        doc = URI.sub(local, src.read_text(encoding="utf-8"))
        assert ";base64," not in doc, src
        dest.write_text(re.sub(r"[ \t]+$", "", doc, flags=re.M), encoding="utf-8")

    def checked(group, name):
        manifest = json.loads((ROOT / "checks" / f"{group}.json").read_text())
        path = BUILD / group / name
        assert sha256(path.read_bytes()).hexdigest() == manifest["sha256"][name], path
        return path

    for key in CLASSIC:
        for suffix in (".html", "-poster.html"):
            html(BUILD / "templates" / (key+suffix), REFS / (key+suffix))
        shutil.copyfile(BUILD / "prompts" / (key+".txt"), REFS / (key+".txt"))
    for key in DENSE:
        for suffix in (".html", "-paper.html"):
            name = key+suffix
            html(checked("dense", name), REFS / "dense" / name)
    with ZipFile(checked("sections", "Prism-sections.zip")) as archive:
        for style in STYLES:
            for kind in KINDS:
                name = f"{kind}-{style}.html"
                src = BUILD / "sections" / name
                assert archive.read("Prism-sections/"+name) == src.read_bytes(), name
                html(src, REFS / "sections" / name)
    for key in CHARTS:
        for suffix in (".svg", "-mobile.svg"):
            name = key+suffix
            # SVG images loaded through <img> cannot fetch external fonts or imagery.
            shutil.copyfile(checked("charts", name), REFS / "charts" / name)
    for path in [BUILD / "library.png", ROOT / "验证记录.md",
                 ROOT / "assets/icons-license.txt", ROOT / "assets/inter-license.txt"]:
        shutil.copyfile(path, REFS / path.name)
    return files()


if __name__ == "__main__":
    print(len(build_references()), "skill files")
