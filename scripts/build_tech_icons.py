"""Build uniform tech-stack rows: skillicons.dev icons + Simple Icons logos in the same rounded-tile style.

Run: python3 scripts/build_tech_icons.py  (writes Assets/tech/<category>[-N].svg, max PER_ROW icons per file)
"""
import math
import re
import urllib.request
from pathlib import Path

W = "#fff"
# category -> (skillicons ids, [(simple-icons slug, tile color, logo color)])
ROWS = {
    "embedded": ("c,cpp,arduino,raspberrypi,ros,linux", [
        ("espressif", "#E7352C", W), ("platformio", "#F5822A", W), ("stmicroelectronics", "#03234B", W),
        ("arm", "#0091BD", W), ("micropython", "#2B2728", W), ("mqtt", "#660066", W),
        ("nodered", "#8F0000", W), ("influxdb", "#22ADF6", W), ("homeassistant", "#18BCF2", W)]),
    "ai": ("py,r,anaconda,tensorflow,pytorch,sklearn,opencv", [
        ("jupyter", "#F37626", W), ("numpy", "#013243", W), ("pandas", "#150458", W), ("keras", "#D00000", W),
        ("scipy", "#8CAAE6", W), ("plotly", "#3F4F75", W), ("huggingface", "#FFD21E", "#000"),
        ("langchain", "#1C3C3C", W), ("mlflow", "#0194E2", W), ("ollama", "#242938", W), ("streamlit", "#FF4B4B", W)]),
    "data": ("postgresql,mysql,sqlite,mongodb,redis,elasticsearch,kafka,grafana,prometheus", [
        ("apacheairflow", "#017CEE", W), ("dbt", "#FF694B", W), ("duckdb", "#FFF000", "#000"),
        ("apachespark", "#E25A1C", W), ("googlebigquery", "#669DF6", W), ("clickhouse", "#FFCC01", "#000"),
        ("minio", "#C72E49", W), ("metabase", "#509EE3", W)]),
    "software": ("go,ts,js,nodejs,php,laravel,react,vue,nextjs,astro,vite,html,css,tailwind,"
                 "graphql,fastapi,flask,django,rabbitmq,selenium,postman", []),
    "devops": ("docker,kubernetes,terraform,ansible,jenkins,githubactions,nginx,ubuntu,gcp,aws,"
               "cloudflare,heroku,netlify,vercel,bash,git,github,gitlab", []),
}
PER_ROW = 10
STEP, TILE, LOGO, HEIGHT = 300, 256, 150, 48  # skillicons layout: 256px tiles every 300px, shown 48px tall


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "readme-icons"})
    return urllib.request.urlopen(req, timeout=30).read().decode()


def tile(slug: str, bg: str, fg: str, x: int) -> str:
    path = re.search(r'<path d="([^"]+)"', fetch(f"https://cdn.jsdelivr.net/npm/simple-icons@13/icons/{slug}.svg")).group(1)
    off, scale = (TILE - LOGO) / 2, LOGO / 24  # simple-icons use a 24x24 viewBox
    return (f'<g transform="translate({x}, 0)"><rect width="{TILE}" height="{TILE}" rx="60" fill="{bg}"/>'
            f'<path transform="translate({off} {off}) scale({scale})" fill="{fg}" d="{path}"/></g>')


def build(ids: list, extra: list) -> str:
    total = len(ids) + len(extra)
    width = total * STEP - (STEP - TILE)
    body = ""
    if ids:  # keep skillicons' own inner markup, drop its outer <svg> wrapper
        svg = fetch(f"https://skillicons.dev/icons?i={','.join(ids)}")
        body = svg[svg.index(">", svg.index("<svg")) + 1:svg.rindex("</svg>")]
    body += "".join(tile(s, bg, fg, (len(ids) + i) * STEP) for i, (s, bg, fg) in enumerate(extra))
    return (f'<svg width="{HEIGHT * width / TILE:g}" height="{HEIGHT}" viewBox="0 0 {width} {TILE}" fill="none" '
            f'xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" version="1.1">'
            f'{body}</svg>\n')


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "Assets" / "tech"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.svg"):
        old.unlink()
    for name, (ids, extra) in ROWS.items():
        items = ids.split(",") + extra
        rows = math.ceil(len(items) / PER_ROW)
        size = math.ceil(len(items) / rows)  # balance rows instead of 10 + leftovers
        for r in range(rows):
            chunk = items[r * size:(r + 1) * size]
            svg = build([i for i in chunk if isinstance(i, str)], [i for i in chunk if not isinstance(i, str)])
            assert svg.count("<svg") == len(chunk) - sum(not isinstance(i, str) for i in chunk) + 1, name
            f = out / (f"{name}.svg" if r == 0 else f"{name}-{r + 1}.svg")
            f.write_text(svg)
            print(f.name, len(chunk))
