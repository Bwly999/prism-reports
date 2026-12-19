"""Test the installable kit, independently of the site's template galleries."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile
import itertools
import json
import os
import runpy
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright
from build_skill import SKILL, ROOT, BUILD, CLASSIC, DENSE, CHARTS, STYLES, KINDS, files

ARCHIVE = BUILD / "Prism-skill.zip"
QA = ROOT / "checks/kit"
QA.mkdir(parents=True, exist_ok=True)


def expected():
    return {f.relative_to(SKILL).as_posix(): f.read_bytes() for f in files()}


def compare_tree(directory, originals):
    paths = {f.relative_to(directory).as_posix() for f in directory.rglob("*") if f.is_file()}
    assert paths == originals.keys(), paths ^ originals.keys()
    for path, data in originals.items():
        assert (directory / path).read_bytes() == data, path


def install(tmp, record):
    originals = expected()
    with ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert sorted(z.namelist()) == sorted("prism-reports/"+f for f in originals)
        z.extractall(tmp / "zip")
    compare_tree(tmp / "zip/prism-reports", originals)
    record["files"] = len(originals)
    record["sha256"] = sha256(ARCHIVE.read_bytes()).hexdigest()
    record["zip_bytes"] = ARCHIVE.stat().st_size
    project = tmp / "prism"
    for name in ["bin", "skill"]:
        shutil.copytree(ROOT / name, project / name, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copyfile(ROOT / "package.json", project / "package.json")
    installed = project / ".agents/skills/prism-reports"
    env = {**os.environ, "npm_config_offline":"true", "npm_config_cache": str(tmp / "cache")}
    for command in (["npx", "skill", "add"], ["npx","skill","add","Bwly999/prism-reports"]):
        subprocess.run(command, cwd=project, env=env, check=True)
        compare_tree(installed, originals)
    home = tmp / "home"
    home.mkdir()
    subprocess.run(["npx", "skill", "add", "--global"], cwd=project, env={**env, "HOME":str(home)}, check=True)
    compare_tree(home / ".agents/skills/prism-reports", originals)
    # A local edit must never be replaced silently.
    sentinel = installed / "local-note.txt"
    sentinel.write_text("keep")
    run = subprocess.run(["npx", "skill", "add"], cwd=project, env=env, capture_output=True)
    assert run.returncode and sentinel.read_text()=="keep"
    sentinel.unlink()
    record["local_install"] = {"offline":True, "repeat":True, "global_in_temp_home":True, "preserves_edits":True}
    return installed


def routes(skill, record):
    tool = skill / "scripts/choose.py"
    module = runpy.run_path(str(tool))
    choose = module["choose"]
    assert set(module["SCENES"])==set(CLASSIC)
    assert set(module["RELATIONS"].values())==set(CHARTS)
    count=0
    for scene, evidence, mobile in itertools.product(CLASSIC, module["EVIDENCE"], ("scan","review","auto")):
        plan=choose(scene, evidence, mobile)
        if evidence=="summary":
            assert plan["web"]["mode"]==plan["poster"]["mode"]=="classic"
        if mobile=="scan":
            assert plan["poster"]["mode"]=="classic"
        for channel in ("web", "poster"):
            item=plan[channel]
            if scene not in DENSE and item["mode"]=="dense":
                assert item["scenario_guide"]=="references/"+scene+".txt"
        count+=1
    for relation, key in module["RELATIONS"].items():
        plan=choose("issue",relation=relation)
        assert plan["web"]["chart"]==f"references/charts/{key}.svg"
        assert plan["poster"]["chart"]==f"references/charts/{key}-mobile.svg"
    cases=[
        ("pr --evidence groups --mobile scan --relation pairs", "dense/pr.html", "pr-poster.html","journal"),
        ("issue --evidence trace --mobile review --relation flow","dense/issue.html","dense/issue-paper.html","press"),
        ("tech --evidence constraints --relation layers","dense/tech.html","dense/tech-paper.html","glass"),
        ("cost --evidence mixed --relation contributions","dense/compare.html","dense/compare-paper.html","grid"),
        ("bundle","bundle.html","bundle-poster.html","silver"),
        ("weekly --style ink","weekly.html","weekly-poster.html","ink"),
        ("compare --web classic --poster dense","compare.html","dense/compare-paper.html","grid"),
        ("lab --evidence exceptions --web classic --mobile scan","lab.html","lab-poster.html","press"),
    ]
    record["route_examples"]=[]
    for args,web,paper,style in cases:
        result=json.loads(subprocess.check_output([sys.executable,str(tool),*args.split()]))
        assert result["web"]["example"]=="references/"+web
        assert result["poster"]["example"]=="references/"+paper
        assert result["style"]==style
        record["route_examples"].append([args,web,paper,style])
    record["evidence_combinations"]=count
    record["chart_relations"]=len(CHARTS)


def render(skill, record, browser):
    refs=skill/"references"
    site="https://prism.test/"
    errors=[]
    page=browser.new_page()
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    page.on("response", lambda r: errors.append([r.status,r.url[:150]]) if r.status>=400 else None)
    def respond(route):
        src=unquote(urlsplit(route.request.url).path.lstrip("/"))
        path=(skill/src).resolve()
        if route.request.url.startswith(site) and path.is_relative_to(skill) and path.is_file():
            route.fulfill(path=path)
        else:
            errors.append("Unexpected request "+src[:100])
            route.abort()
    page.route("**/*",respond)
    page.set_default_timeout(10000)
    embed=runpy.run_path(str(skill/"scripts/standalone.py"))["embed"]
    def snapshot():
        ready = page.evaluate("""async () => {
            const faces = await document.fonts.load("16px Inter")
            await Promise.all([document.fonts.ready,...Array.from(document.images,i=>i.decode())])
            return faces.length > 0 && document.fonts.check("16px Inter")
        }""")
        assert ready, name
        return page.evaluate("""()=>[document.title,document.body.innerText,document.images.length,document.body.scrollHeight]""")

    views=0
    poster_count=0
    pages=sorted(refs.rglob("*.html"))
    assert len(pages)==len(CLASSIC)*2+len(DENSE)*2+len(STYLES)*len(KINDS)
    for path in pages:
        name=path.relative_to(skill).as_posix()
        poster=path.name.startswith("poster-") or path.stem.endswith(("-poster","-paper"))
        widths=[496 if path.parent.name=="dense" else 450] if poster else [390,1440]
        for w in widths:
            page.set_viewport_size(dict(width=w,height=940))
            page.goto(site+name)
            expected=snapshot()
            assert len(expected[1])>8, name
            if poster:
                selector="main.sheet" if path.name.startswith("poster-") else ".paper"
                assert abs(page.locator(selector).bounding_box()["width"]-w)<1.1,name
                poster_count+=1
            if name in ["references/pr.html","references/dense/issue-paper.html","references/sections/hero-glass.html"] and w!=390:
                page.screenshot(path=QA/(path.stem+".png"))
            doc=embed(path)
            assert "../assets/" not in doc and "data:font/woff2" in doc
            page.goto("about:blank")
            page.set_content(doc)
            observed=snapshot()
            assert observed==expected,(name,w,len(expected[1]),len(observed[1]),errors[:2])
            views+=1
    print("Rendered HTML and embedded copies",views,flush=True)
    assert len(list((refs/"charts").glob("*.svg")))==2*len(CHARTS)
    for key in CHARTS:
        for suffix in (".svg","-mobile.svg"):
            f=refs/"charts"/(key+suffix)
            svg=ET.parse(f).getroot()
            w,h=int(svg.attrib["width"]),int(svg.attrib["height"])
            assert (w>h)==(suffix==".svg"),(key,w,h)
            page.set_content(f'<img src="{site}references/charts/{f.name}">')
            assert page.evaluate("async()=>{const e=document.images[0];await e.decode();return [e.naturalWidth,e.naturalHeight]}")==[w,h]
    assert not errors, errors[:4]
    page.close()
    record["rendered"] = {"html":len(pages), "posters":poster_count, "responsive_and_poster_views":views,
                          "matching_embedded_views":views, "standalone_svg":2*len(CHARTS), "errors":errors}


def remote_installs():
    """Run after publishing main. Never use the developer's working directory as a target."""
    originals = expected()
    repo = "Bwly999/prism-reports"
    with TemporaryDirectory() as tmp:
        checkout = Path(tmp) / "checkout"
        app = Path(tmp) / "project"
        standalone = Path(tmp) / "standalone"
        for project in (app, standalone):
            project.mkdir()
            (project / "package.json").write_text('{"private": true}')
        env = {**os.environ, "DISABLE_TELEMETRY":"1", "NO_COLOR":"1", "npm_config_yes":"true"}
        subprocess.run(["git", "clone", "--depth", "1", f"https://github.com/{repo}.git", str(checkout)], check=True)
        report = {
            "repository": "https://github.com/" + repo,
            "skill_tree": subprocess.check_output(["git", "rev-parse", "HEAD:skill/prism-reports"], cwd=checkout, text=True).strip(),
            "node": subprocess.check_output(["node", "-v"], text=True).strip(),
            "npm": subprocess.check_output(["npm", "-v"], text=True).strip(),
            "installs": []
        }
        compare_tree(checkout / "skill/prism-reports", originals)
        for project, command in [
            (checkout, ["npx", "skill", "add"]),
            (standalone, ["npx", f"--package=github:{repo}", "skill", "add"]),
            (app, ["npx", "skills", "add", repo, "--skill", "prism-reports", "-a", "codex", "-y"]),
        ]:
            subprocess.run(command, cwd=project, env=env, check=True)
            compare_tree(project / ".agents/skills/prism-reports", originals)
            report["installs"].append({"cwd": project.name, "command": " ".join(command), "identical_files": len(originals)})
            print(" ".join(command), len(originals), "files verified", flush=True)
        (ROOT / "checks/skill-live.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__=="__main__":
    if sys.argv[1:] == ["--remote"]:
        remote_installs()
        sys.exit(0)
    result={}
    with TemporaryDirectory(dir=QA) as tmp:
        skill=install(Path(tmp),result)
        routes(skill,result)
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path="/usr/bin/chromium",args=["--no-sandbox"])
            render(skill,result,browser)
            browser.close()
    (ROOT/"checks/skill.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n")
    print(result["rendered"])
