"""Builds the icons that rain down on the home page's first screen.

    python3 tools/fetch_rain_icons.py

App Store icons come from Apple's lookup API by track id (ids are stable, names
are not). A few services have no App Store app worth using, so their icon is
taken from the EON app's own asset catalog (../Subscribe/EON/Assets.xcassets).
Writes assets/rain/<key>.webp (160 px, full-bleed square; the page rounds the
corners) and data/rain-icons.json, which build_pages.py embeds in index.html.

`pool`: "all" icons fall for everyone; "zh" ones join only on the Chinese page,
so the pile looks like what people there actually pay for.
Left out on purpose: Tencent Video and Mango TV, whose store icons are show
campaigns (titles baked in) that change every few weeks.
"""
import json
import subprocess
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP_ASSETS = ROOT.parent / "Subscribe" / "EON" / "Assets.xcassets"
OUT_DIR = ROOT / "assets" / "rain"
SIZE = 160

# key, App Store track id (or "brand:<asset>"), storefront, pool
ICONS = [
    ("netflix", 363590051, "us", "all"),
    ("spotify", 324684580, "us", "all"),
    ("youtube", 544007664, "us", "all"),
    ("chatgpt", 6448311069, "us", "all"),
    ("claude", 6473753684, "us", "all"),
    ("notion", 1232780281, "us", "all"),
    ("disney", 1446075923, "us", "all"),
    ("primevideo", 545519333, "us", "all"),
    ("hbomax", 1666653815, "us", "all"),
    ("appletv", 1174078549, "us", "all"),
    ("applemusic", 1108187390, "us", "all"),
    ("figma", 1152747299, "us", "all"),
    ("duolingo", 570060128, "us", "all"),
    ("dropbox", 327630330, "us", "all"),
    ("canva", 897446215, "us", "all"),
    ("googleone", 1451784328, "us", "all"),
    ("gemini", 6477489729, "us", "all"),
    ("perplexity", 1668000334, "us", "all"),
    ("discord", 985746746, "us", "all"),
    ("twitch", 460177396, "us", "all"),
    ("xbox", 736179781, "us", "all"),
    ("playstation", 410896080, "us", "all"),
    ("nintendo", 1234806557, "us", "all"),
    ("strava", 426826309, "us", "all"),
    ("headspace", 493145008, "us", "all"),
    ("calm", 571800810, "us", "all"),
    ("onepassword", 1511601750, "us", "all"),
    ("grammarly", 1158877342, "us", "all"),
    ("crunchyroll", 329913454, "us", "all"),
    ("patreon", 1044456188, "us", "all"),
    ("medium", 828256236, "us", "all"),
    ("linkedin", 288429040, "us", "all"),
    ("x", 333903271, "us", "all"),
    ("telegram", 686449807, "us", "all"),
    ("audible", 379693831, "us", "all"),
    ("todoist", 572688855, "us", "all"),
    ("icloud", "brand:icloud", None, "all"),
    ("adobe", "brand:adobe", None, "all"),
    ("microsoft", "brand:microsoft", None, "all"),
    ("cursor", "brand:cursor", None, "all"),
    ("midjourney", "brand:midjourney", None, "all"),
    ("setapp", "brand:setapp", None, "all"),
    ("bilibili", 736536022, "cn", "zh"),
    ("iqiyi", 393765873, "cn", "zh"),
    ("youku", 336141475, "cn", "zh"),
    ("netease", 590338362, "cn", "zh"),
    ("qqmusic", 414603431, "cn", "zh"),
    ("kugou", 472208016, "cn", "zh"),
    ("keep", 952694580, "cn", "zh"),
    ("baidupan", 547166701, "cn", "zh"),
    ("wps", 599852710, "cn", "zh"),
    ("doubao", 6459478672, "cn", "zh"),
    ("kimi", 6474233312, "cn", "zh"),
    ("deepseek", 6737597349, "cn", "zh"),
]


def app_store_png(track_id, cc, dest):
    url = f"https://itunes.apple.com/lookup?id={track_id}&country={cc}"
    result = json.load(urllib.request.urlopen(url, timeout=20))["results"][0]
    art = result["artworkUrl512"].rsplit("/", 1)[0] + f"/{SIZE * 2}x{SIZE * 2}bb.png"
    dest.write_bytes(urllib.request.urlopen(art, timeout=20).read())
    return result["trackName"]


def brand_png(asset, dest):
    """The app's brand icons are already rounded with a hairline border: crop to the
    inside so they come out full-bleed like the App Store ones."""
    src = APP_ASSETS / f"brand-{asset}.imageset" / f"brand-{asset}.png"
    subprocess.run(["magick", str(src), "-shave", "7%x7%", "-background", "white", "-flatten",
                    str(dest)], check=True)
    return f"brand-{asset}"


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    manifest = []
    with tempfile.TemporaryDirectory() as tmp:
        for key, source, cc, pool in ICONS:
            png = Path(tmp) / f"{key}.png"
            if isinstance(source, str) and source.startswith("brand:"):
                name = brand_png(source.split(":", 1)[1], png)
            else:
                name = app_store_png(source, cc, png)
            subprocess.run(["cwebp", "-quiet", "-q", "86", "-resize", str(SIZE), str(SIZE),
                            str(png), "-o", str(OUT_DIR / f"{key}.webp")], check=True)
            manifest.append({"key": key, "pool": pool})
            print(f"{key:14} {name}")
    (ROOT / "data" / "rain-icons.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(f"{len(manifest)} icons")


if __name__ == "__main__":
    main()
