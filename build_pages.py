"""Package only the editorial desk's static assets for GitHub Pages."""
import json
import re
import shutil
import os
import subprocess
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

import desk
import pages_archive
import pages_feeds


def build(site: Path):
    site.mkdir(parents=True, exist_ok=False)
    (site/".nojekyll").touch()
    web = desk.ROOT / "webapp"
    for name in ("desk.html", "desk.css", "desk.js", "picks.js"):
        shutil.copyfile(web / name, site / ("index.html" if name == "desk.html" else name))
    for src in desk.gallery.rglob("*"):
        if src.is_file() and src.suffix.lower() in {".html",".css",".js",".jpg",".webp",".png"}:
            out = site / "gallery" / src.relative_to(desk.gallery)
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src,out)
    pages_feeds.export(site)
    screens = pages_archive.export(site)
    screens[3]["desc"] = "이미지별 출처와 사용 근거를 확인하고 현재 브라우저에 저장합니다."
    sources = (desk.ROOT / "config/sources.yaml").read_text("utf8")
    accounts = re.findall(r"^    - ([\w.]+)\s*$",sources.split("instagram:")[1].split("\n#")[0],re.M)
    posts = [{k:p[k] for k in ("id","date","title")} for p in desk.gallery_posts()]
    config = dict(static=True, screens=screens, accounts=accounts, posts=posts,
                  days=sorted(desk.feeds(),reverse=True))
    (site/"desk.json").write_text(json.dumps(config,ensure_ascii=False),"utf8")
    for page in ("review.html","swipe.html","images.html"):
        markup = (site/page).read_text("utf8")
        if any(text in markup for text in ("fetch('/api/", "/*__DATA__*/null", "request('/api/")):
            raise ValueError(f"{page} requires a local server")
    for screen in screens:
        for url in screen["urls"]:
            if not (site / (url+"index.html" if url.endswith("/") else url)).is_file():
                raise FileNotFoundError(url)
    for post in posts:
        folder = site/"gallery/media"/post["id"]
        for name in ("thumb.webp","1.jpg"):
            if not (folder/name).is_file():
                raise FileNotFoundError(folder/name)
    print(len(posts),"posts,",len(screens),"sections,",config["days"])


def stage_pages():
    """Create a local Pages commit without changing the editor's branch or index."""
    with TemporaryDirectory(dir=desk.ROOT/"output") as tmp:
        checkout = Path(tmp)/"snapshot"
        subprocess.run(["git","checkout-index","--all","--prefix="+checkout.as_posix()+"/"],
                       cwd=desk.ROOT, check=True)
        subprocess.run([sys.executable,"-B","build_pages.py"],cwd=checkout,check=True)
        site = checkout/"output/pages"
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp)/"index"))
        def git(*args):
            return subprocess.check_output(["git","--git-dir="+str(desk.ROOT/".git"),
                "--work-tree="+str(site),"-c","core.autocrlf=false",
                "-c","user.name=EternalOlive","-c","user.email=EternalOlive@users.noreply.github.com",
                *args],env=env,cwd=site,text=True).strip()
        git("add","-f","--",".")
        tree = git("write-tree")
        parents = []
        if git("branch","-r","--list","origin/gh-pages"):
            parents = ["-p","refs/remotes/origin/gh-pages"]
        commit = git("commit-tree",tree,*parents,"-m","Build editorial desk from "+git("rev-parse","--short","HEAD"))
        git("update-ref","refs/heads/gh-pages",commit)
        print(commit)


if __name__ == "__main__":
    if sys.argv[1:] == ["--stage"]:
        stage_pages()
    else:
        build(desk.ROOT/"output/pages")
