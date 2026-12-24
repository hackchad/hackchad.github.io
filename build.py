from pathlib import Path
import markdown
import shutil

POSTS_DIR = Path("posts")
PAGES_DIR = Path("pages")
DIST_DIR = Path("dist")
POST_TPL = Path("templates/posts.html").read_text(encoding="utf-8")
INDEX_TPL = Path("templates/index.html").read_text(encoding="utf-8")

DIST_DIR.mkdir(exist_ok=True)
shutil.copytree("static", DIST_DIR / "static", dirs_exist_ok=True)

def parse_md(path: Path):
    text = path.read_text(encoding="utf-8")
    meta, body = {}, text
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) == 3:
            _, header, body = parts
            for line in header.strip().splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    meta[k.strip()] = v.strip()
    html = markdown.markdown(body, extensions=["fenced_code", "tables"])
    return meta, html

entries = []

if PAGES_DIR.exists():
    for md_file in PAGES_DIR.glob("*.md"):
        meta, html = parse_md(md_file)
        title = meta.get("title", md_file.stem)

    out_html = (
            POST_TPL.replace("{{title}}", title)
            .replace("{{date}}", "")
            .replace("{{content}}", html)
    )
    (DIST_DIR / f"{md_file.stem}.html").write_text(out_html, encoding="utf-8")

for md_file in POSTS_DIR.glob("*.md"):
    meta, html = parse_md(md_file)
    title = meta.get("title", md_file.stem)
    date = meta.get("date", "")
    out_name = f"{md_file.stem}.html"

    out_html = (
            POST_TPL.replace("{{title}}", title)
            .replace("{{date}}", date)
            .replace("{{content}}", html)
    )

    out_file = DIST_DIR / f"{md_file.stem}.html"
    out_file.write_text(out_html, encoding="utf-8")
    print(f"已生成: {out_file}")

    entries.append((date, title, out_name))

entries.sort(reverse=True)
items = "\n    ".join(
    f'<li>{date} - <a href="{url}">{title}</a></li>'
    for date, title, url in entries
)

index_html = INDEX_TPL.replace("{{posts}}", items)
(DIST_DIR / "index.html").write_text(index_html, encoding="utf-8")
print(f"已生成: {DIST_DIR / 'index.html'}")
