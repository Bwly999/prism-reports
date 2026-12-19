"""Create an editable single-file HTML copy from an installed Prism example."""
import base64
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def embed(source):
    source = source.resolve()
    if not source.is_relative_to(ROOT / "references") or source.suffix != ".html":
        raise ValueError("Choose a .html file inside this skill's references directory.")

    def inline(match):
        asset = (source.parent / match[0]).resolve()
        if asset.parent != ASSETS:
            raise ValueError("Unexpected asset path")
        mime = {".webp": "image/webp", ".woff2": "font/woff2"}[asset.suffix]
        return f"data:{mime};base64," + base64.b64encode(asset.read_bytes()).decode("ascii")

    return re.sub(r'(?:\.\./)+assets/[\w-]+\.(?:webp|woff2)', inline, source.read_text(encoding="utf-8"))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 scripts/standalone.py references/pr.html new-pr.html")
    content = embed(ROOT / sys.argv[1])
    with Path(sys.argv[2]).open("x", encoding="utf-8") as out:
        out.write(content)
