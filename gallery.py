"""Build the preview gallery in site/. Needs ffmpeg with libass."""
import html
import pathlib
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request

import substyles

SAMPLE = """1
00:00:00,000 --> 00:00:02,000
The quick brown fox jumps over the lazy dog.
<i>Was it really that lazy?</i>
"""
PAGE = """<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SubStyles gallery</title>
<style>
body {{ font: 16px/1.5 system-ui, sans-serif; max-width: 1200px; margin: 0 auto; padding: 24px 16px;
       color: #e8eaf0; background: #14161c }}
a {{ color: #8ab8ff }}
main {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 480px), 1fr)); gap: 32px 24px }}
img {{ width: 100%; height: auto; border-radius: 6px; display: block }}
h2 {{ margin: 12px 0 0; font-size: 18px }}
p {{ margin: 4px 0 }}
code {{ background: #242833; padding: 2px 6px; border-radius: 4px; overflow-wrap: anywhere }}
</style>
<h1>SubStyles</h1>
<p>Subtitle styles made by the community.
<a href="https://github.com/{repo}">Get the tool or add your own style</a>.</p>
<main>
{cards}
</main>
</html>
"""
CARD = """<article>
<img src="{name}.png" width="1280" height="720" loading="lazy" alt="Two subtitle lines in the {name} style">
<h2>{name}</h2>
<p>{description} By <a href="https://github.com/{author}">{author}</a>.</p>
<p><code>python substyles.py {name} episode.ass</code></p>
</article>"""


def download_font(family, folder):
    """Google Fonts serves plain .ttf files to clients it does not know, such as urllib."""
    base = "https://fonts.googleapis.com/css2?family=" + urllib.parse.quote_plus(family)
    try:
        css = urllib.request.urlopen(base + ":wght@400;700", timeout=30).read().decode()
    except urllib.error.HTTPError as error:
        if error.code != 400:  # 400: this family has no bold
            raise
        css = urllib.request.urlopen(base, timeout=30).read().decode()
    for i, url in enumerate(re.findall(r"url\((https://[^)]+\.ttf)\)", css)):
        data = urllib.request.urlopen(url, timeout=30).read()
        (folder / f"{family.replace(' ', '')}-{i}.ttf").write_bytes(data)


def build(repo, fonts=None):
    site = pathlib.Path("site")
    site.mkdir(exist_ok=True)
    if fonts is None:
        fonts = pathlib.Path("fonts")
        fonts.mkdir(exist_ok=True)
        download = True
    else:
        download = False
    cards, done = [], set()
    for path in sorted(substyles.STYLES_DIR.glob("*.json")):
        style = substyles.load_style(path)
        if download and style["font"] not in done:
            download_font(style["font"], fonts)
            done.add(style["font"])
        subtitles = pathlib.Path("preview.ass")
        subtitles.write_text(substyles.restyle(substyles.srt_to_ass(SAMPLE), style), encoding="utf-8")
        background = ("color=s=1280x8,format=rgb24,geq=r='191-167*X/1280':g='217-182*X/1280':b='232-176*X/1280',"
                      "scale=1280:720")
        log = subprocess.run(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", background, "-vf", f"ass={subtitles}:fontsdir={fonts}",
             "-frames:v", "1", str(site / f"{path.stem}.png")],
            check=True, stderr=subprocess.PIPE, text=True).stderr
        # libass silently falls back to another font: that preview would be a lie.
        picked = re.findall(r"fontselect: \(([^,]+), .*?\) -> ([^,\s]+)", log)
        wanted = style["font"].replace(" ", "").lower()
        if not picked or any(wanted not in p[1].replace("-", "").lower() for p in picked):
            raise SystemExit(f"{path.name}: font {style['font']!r} not found on Google Fonts ({picked})")
        cards.append(CARD.format(name=path.stem, description=html.escape(style["description"]),
                                 author=html.escape(style["author"])))
    (site / "index.html").write_text(PAGE.format(repo=repo, cards="\n".join(cards)), encoding="utf-8")


if __name__ == "__main__":
    import os
    build(os.environ.get("GITHUB_REPOSITORY", "trikieytb-crypto/substyles"))
