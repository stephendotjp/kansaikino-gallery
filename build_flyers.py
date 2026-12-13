"""Rebuild flyers.json and img/ from the Kansai Kino shop data.

Reads the listing data kept in the private kansaikino-restock repo (via `gh`),
keeps every in-stock chirashi listing, and downloads its photo into img/ so the
gallery can use it as a texture (Etsy's image CDN sends no CORS header).

Usage: python build_flyers.py
"""
import json
import re
import subprocess
import urllib.request
from pathlib import Path

REPO = "stephendotjp/kansaikino-restock"
ROOT = Path(__file__).parent
IMG = ROOT / "img"


def fetch(path):
    out = subprocess.run(
        ["gh", "api", f"repos/{REPO}/contents/{path}",
         "-H", "Accept: application/vnd.github.raw"],
        check=True, capture_output=True,
    ).stdout
    return json.loads(out.decode("utf-8"))


def parse(title):
    """'Jaws 1975 Japanese Chirashi Movie Flyer B5 | Spielberg' ->
    ('Jaws', 1975, 'Japanese Chirashi Movie Flyer B5')"""
    head = title.split("|")[0].strip()
    m = re.search(r"\(?\b((?:19|20)\d\d)\b\)?", head)
    year = int(m.group(1)) if m else None
    cut = re.search(r"\(?\b(?:19|20)\d\d\b\)?|\bJapanese\b", head)
    name = head[:cut.start()].strip(" -–&") if cut else head
    kind = head[head.index("Japanese"):].strip() if "Japanese" in head else ""
    return name, year, kind


def main():
    listings = fetch("data/state/KansaiKino.json")["listings"].values()
    images = fetch("data/images.json")
    jp_titles = fetch("data/japanese_titles.json")

    IMG.mkdir(exist_ok=True)
    flyers = []
    for it in sorted(listings, key=lambda x: -x["created"]):
        src = images.get(str(it["id"]))
        if it["qty"] < 1 or not src or not re.search(r"chirashi|flyer", it["title"], re.I):
            continue
        name, year, kind = parse(it["title"])
        jp = jp_titles.get(name, "")
        if re.search("[繝繧縺]", jp):  # mojibake entries in the source data
            jp = ""
        dest = IMG / f"{it['id']}.jpg"
        if not dest.exists():
            req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
            dest.write_bytes(urllib.request.urlopen(req, timeout=30).read())
        flyers.append({
            "en": name, "jp": jp, "y": year, "d": kind,
            "p": it["price"], "url": it["url"], "img": f"img/{dest.name}",
        })

    keep = {Path(f["img"]).name for f in flyers}
    for old in IMG.glob("*.jpg"):
        if old.name not in keep:
            old.unlink()

    (ROOT / "flyers.json").write_text(
        json.dumps(flyers, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(flyers)} flyers written")


if __name__ == "__main__":
    main()
