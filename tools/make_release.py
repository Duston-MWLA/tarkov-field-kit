"""Build a release of Tarkov Field Kit from the owner's own copy of the app.

    python3 tools/make_release.py OWNER_INDEX.html 1.4.1 "What changed, in one line" [--maps DIR] [--forbid word,word]

Swaps the owner's personal patch for the team patch, stamps the version, and writes version.json with a checksum for every file.
--forbid stops the release if any of those words are still in the page.
"""
import argparse, datetime, hashlib, json, pathlib, re, shutil, sys

root = pathlib.Path(__file__).resolve().parent.parent
a = argparse.ArgumentParser()
a.add_argument("page"); a.add_argument("version"); a.add_argument("notes"); a.add_argument("--maps"); a.add_argument("--forbid", default="")
o = a.parse_args()
if not re.fullmatch(r"\d+\.\d+\.\d+", o.version): sys.exit("The version must look like 1.4.1")

s = pathlib.Path(o.page).read_text(encoding="utf8")
i = s.index("<!DOCTYPE html>"); s = s[i:].rstrip()  # a downloaded copy has the host's own outer page around it
if s.count("</html>") > 1: s = s[: s.index("</html>") + 7]
s += "\n"

def one(pattern, new, what, count=1):
    global s
    s, n = re.subn(pattern, lambda m: new, s)
    if n < count: sys.exit(f"Couldn't find {what}: the page has changed, so update this script")

letters = json.loads((root / "tools/patch-lettering.json").read_text())
shield = re.search(r"const SHIELD = '(.*?)';", s).group(1)
old = [p for p in re.findall(r'<path d="([^"]*)" fill="#f2f5fa"/>', shield) if p.count("Z") >= 7]
if len(old) != 2: sys.exit("Couldn't find the patch lettering")
for was, now in zip(old, (letters["top"], letters["bottom"])): s = s.replace(was, now)
one(r'title="[^"]*Patriot Esports"', 'title="Patriot Esports"', "the header title")
one(r'aria-label="[^"]*Patriot Esports"', 'aria-label="Patriot Esports"', "the patch label")
one(r"LOOK: [^.]*Patriot Esports\.", "LOOK: Patriot Esports.", "the style note")
first = re.search(r'const PALETTES = \[\["(\w+)", "([^"]+)"', s)
s = s.replace(first.group(0), 'const PALETTES = [["patriot", "Patriot"').replace(f'k.p === "{first.group(1)}"', 'k.p === "patriot"')
s = re.sub(r'<meta name="tfk-version"[^>]*>\n', "", s)
one(r'const APP = \{ v: "[^"]*"', f'const APP = {{ v: "{o.version}"', "the version shown in the app")
one(r"<title>Tarkov Field Kit</title>\n", f'<title>Tarkov Field Kit</title>\n<meta name="tfk-version" content="{o.version}">\n', "the page title")

left = [w for w in o.forbid.split(",") if w and re.search(re.escape(w), s, re.I)]
if left: sys.exit(f"Not released: the page still has {left}")

(root / "app").mkdir(exist_ok=True)
(root / "app/index.html").write_text(s, encoding="utf8", newline="")
if o.maps:
    shutil.rmtree(root / "app/maps", ignore_errors=True); shutil.copytree(o.maps, root / "app/maps")
files = {p.relative_to(root / "app").as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((root / "app").rglob("*")) if p.is_file()}
(root / "version.json").write_text(json.dumps({"version": o.version, "date": datetime.date.today().isoformat(), "notes": o.notes, "files": files}, indent=1) + "\n")
print(f"Release {o.version}: {len(files)} files, {len(s)//1024} KB page")
