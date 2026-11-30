"""Build uniform tech-stack rows: skillicons.dev icons + Simple Icons logos in the same rounded-tile style.

Run: python3 scripts/build_tech_icons.py  (writes Assets/tech/*.svg)
"""
import re
import urllib.request
from pathlib import Path

# row name -> (skillicons ids, [(simple-icons slug, tile color, logo color)])
ROWS = {
    "embedded": ("cpp,arduino,raspberrypi,ros,linux", [
        ("espressif", "#E7352C", "#fff"), ("mqtt", "#660066", "#fff"), ("influxdb", "#22ADF6", "#fff")]),
    "ai": ("py,tensorflow,pytorch,sklearn,anaconda,r", []),
    "data": ("postgresql,mysql,mongodb,elasticsearch,grafana,prometheus", [
        ("apacheairflow", "#017CEE", "#fff"), ("dbt", "#FF694B", "#fff"),
        ("duckdb", "#FFF000", "#000"), ("metabase", "#509EE3", "#fff")]),
    "software": ("go,ts,nodejs,php,graphql,fastapi,rabbitmq,selenium,postman", []),
    "devops": ("docker,kubernetes,terraform,ansible,jenkins,nginx,gcp,cloudflare,heroku,bash,git,github", []),
}
STEP, TILE, LOGO, HEIGHT = 300, 256, 150, 48  # skillicons layout: 256px tiles every 300px, shown 48px tall


def fetch(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "readme-icons"})
    return urllib.request.urlopen(req, timeout=30).read().decode()


def tile(slug: str, bg: str, fg: str, x: int) -> str:
    path = re.search(r'<path d="([^"]+)"', fetch(f"https://cdn.jsdelivr.net/npm/simple-icons@13/icons/{slug}.svg")).group(1)
    off, scale = (TILE - LOGO) / 2, LOGO / 24  # simple-icons use a 24x24 viewBox
    return (f'<g transform="translate({x}, 0)"><rect width="{TILE}" height="{TILE}" rx="60" fill="{bg}"/>'
            f'<path transform="translate({off} {off}) scale({scale})" fill="{fg}" d="{path}"/></g>')


def build(ids: str, extra: list) -> str:
    svg = fetch(f"https://skillicons.dev/icons?i={ids}")
    n = len(ids.split(","))
    tiles = "".join(tile(s, bg, fg, (n + i) * STEP) for i, (s, bg, fg) in enumerate(extra))
    total = n + len(extra)
    width = total * STEP - (STEP - TILE)
    svg = re.sub(r'<svg width="[^"]+" height="[^"]+" viewBox="[^"]+"',
                 f'<svg width="{HEIGHT * width / TILE:g}" height="{HEIGHT}" viewBox="0 0 {width} {TILE}"', svg, count=1)
    head, _, _ = svg.rpartition("</svg>")
    return head + tiles + "</svg>\n"


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "Assets" / "tech"
    out.mkdir(parents=True, exist_ok=True)
    for name, (ids, extra) in ROWS.items():
        svg = build(ids, extra)
        assert svg.count("<svg") >= 1 and svg.rstrip().endswith("</svg>"), name
        (out / f"{name}.svg").write_text(svg)
        print("wrote", out / f"{name}.svg")
