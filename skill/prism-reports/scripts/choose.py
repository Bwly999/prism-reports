"""Resolve model-interpreted evidence and reading intent to local Prism references."""
from pathlib import Path
import argparse
import json

ROOT = Path(__file__).resolve().parents[1]
# Classic scenario -> closest Dense evidence structure, default visual family.
SCENES = {
    "pr": ("pr", "silver"), "issue": ("issue", "press"), "lab": ("lab", "journal"),
    "compare": ("compare", "grid"), "tech": ("tech", "glass"), "bundle": ("pr", "silver"),
    "weekly": ("pr", "grid"), "brief": ("lab", "ink"), "cost": ("compare", "grid"),
    "outage": ("issue", "press"), "cache": ("tech", "journal"),
}
RELATIONS = {
    "timeline": "pulse", "threshold": "detail", "distribution": "violin",
    "uncertainty": "interval", "pairs": "dumbbell", "ranking": "slope",
    "contributions": "waterfall", "assembly": "optical", "subset": "matrix",
    "layers": "stack", "flow": "routing", "sculpture": "plume", "missing": "orbit",
    "surface": "terrain", "trajectories": "silk", "density": "tide",
}
EVIDENCE = ("summary", "groups", "exceptions", "trace", "constraints", "mixed")
MODES = ("auto", "classic", "dense")


def choose(scene, evidence="summary", mobile="auto", relation=None, style=None, web="auto", poster="auto"):
    dense_key, default_style = SCENES[scene]
    if web == "auto":
        web = "classic" if evidence == "summary" else "dense"
    if poster == "auto":
        keep = (mobile == "review" and evidence != "summary") or (
            mobile == "auto" and evidence in ("trace", "constraints", "mixed"))
        poster = "dense" if keep else "classic"
    if style is None:
        if relation in ("timeline", "missing", "flow") or evidence == "exceptions":
            style = "press"
        elif relation in ("distribution", "uncertainty") or (evidence == "groups" and scene != "cost"):
            style = "journal"
        elif relation in ("assembly", "layers", "subset"):
            style = "glass"
        else:
            style = default_style
    chart = RELATIONS[relation] if relation else None

    def ref(path):
        target = ROOT / "references" / path
        if not target.is_file() or not target.resolve().is_relative_to(ROOT / "references"):
            raise FileNotFoundError(path)
        return target.relative_to(ROOT).as_posix()

    def channel(mode, paper):
        dense = mode == "dense"
        key = f"dense/{dense_key}" if dense else scene
        suffix = ("-paper" if dense else "-poster") if paper else ""
        result = dict(mode=mode, example=ref(key+suffix+".html"), prompt=ref(key+".txt"))
        if dense and scene != dense_key:
            result["scenario_guide"] = ref(scene+".txt")
        if paper:
            result["canvas_css_px"] = 496 if dense else 450
        parts = ["poster"] if paper else ["hero", "metrics", "compare"]
        result["optional_sections"] = [ref(f"sections/{part}-{style}.html") for part in parts]
        if chart:
            result["chart"] = ref("charts/"+chart+("-mobile" if paper else "")+".svg")
        return result

    return dict(scene=scene, style=style, web=channel(web, False), poster=channel(poster, True))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("scene", choices=SCENES)
    cli.add_argument("--evidence", choices=EVIDENCE, default="summary")
    cli.add_argument("--mobile", choices=["auto", "scan", "review"], default="auto")
    cli.add_argument("--web", choices=MODES, default="auto")
    cli.add_argument("--poster", choices=MODES, default="auto")
    cli.add_argument("--style", choices=sorted({s for _,s in SCENES.values()}))
    cli.add_argument("--relation", choices=RELATIONS)
    print(json.dumps(choose(**vars(cli.parse_args())), indent=2, ensure_ascii=False))
