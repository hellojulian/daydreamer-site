#!/usr/bin/env python3
"""Mirror the published Daydreamer website, retaining its responsive runtime."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
import json
import re
import xml.etree.ElementTree as ET

import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "daydreamer-site"
SOURCE = "https://abundant-customers-510927.framer.app"
BASE = ""
PUBLIC = "https://daydreamer.studiohola.au"
DOWNLOAD = "https://github.com/hellojulian/daydreamer-releases/releases/download/v0.1.5/daydreamer-0.1.5-arm64.dmg"
ASSET_HOSTS = {"framerusercontent.com", "fonts.gstatic.com", "fonts.googleapis.com"}
ABSOLUTE = re.compile(r'https?://[^\s<>"\'`\\)]+')
MODULE = re.compile(r'["\'`]((?:\./|\.\./)[^"\'`\s]+\.mjs(?:\?[^"\'`\s]*)?)["\'`]')
TEXT_EXTENSIONS = {".mjs", ".js", ".css", ".json", ".svg"}
assets = {}
content = {}


def fetch(url):
    cache = ROOT / ".cache" / sha256(url.encode()).hexdigest()
    immutable = urlsplit(url).hostname in ASSET_HOSTS
    if immutable and cache.exists():
        return cache.read_bytes()
    r = requests.get(url, timeout=60, headers={"User-Agent": "Daydreamer website migration"})
    r.raise_for_status()
    if immutable:
        cache.parent.mkdir(exist_ok=True)
        cache.write_bytes(r.content)
    return r.content


def clean(url):
    p = urlsplit(unescape(url))
    return urlunsplit((p.scheme, p.netloc, p.path, p.query, ""))


def asset_path(url):
    p = urlsplit(url)
    path = Path("assets") / p.netloc / p.path.lstrip("/")
    if p.query:
        path = path.with_name(path.stem + "-" + sha256(p.query.encode()).hexdigest()[:10] + path.suffix)
    return path.as_posix()


def discover(text, origin):
    found = set()
    for raw in ABSOLUTE.findall(text):
        url = clean(raw)
        if urlsplit(url).hostname in ASSET_HOSTS and urlsplit(url).path and not urlsplit(url).path.endswith("/"):
            found.add(url)
    for relative in MODULE.findall(text):
        found.add(clean(urljoin(origin, relative)))
    return found


def replacement_text(text):
    # Preserve query variants, responsive images and every CSS font URL.
    def replace(match):
        raw = match.group(0)
        url = clean(raw)
        return BASE + "/" + assets[url] if url in assets else raw

    text = ABSOLUTE.sub(replace, text)
    # Hydrated Framer components must use the current public download too.
    text = re.sub(r'https://github\.com/hellojulian/daydreamer(?:-releases)?/releases/download/[^\s<>"\'`\\)]+\.dmg', DOWNLOAD, text)
    text = text.replace("Anything else? Write to hello@tidemark.example and a person replies within a day.",
                        "Still curious? Say hello at hi@studiohola.au.")
    text = text.replace("Explain what gets published, who can view it, how long links last and how to disable them. Cloudflare’s database product name adds little.",
                        "Publishing shares your plan name, destination, activities, dates, times, locations, descriptions and photo links. Notes are optional. Anyone with the link can view it. Links expire 30 days after publication or update, and you can disable sharing sooner in Daydreamer.")
    text = text.replace("Shoot us an email. A person should reply within two working days.",
                        "For privacy questions or requests, email hi@studiohola.au.")
    return text


def patch_main(text):
    text, edits = re.subn(r'EditorBar:s===void 0\?void 0:.*?,adaptLayoutToTextDirection:',
                          'EditorBar:void 0,adaptLayoutToTextDirection:', text)
    assert edits == 1, "Review changed editor runtime before exporting"
    text, edits = re.subn(r'\(function\(\)\{X&&i\(\(\)=>\{v\(document\.getElementById\(`__framer-badge-container`\).*?\}\)\}\)\(\)', '', text)
    assert edits == 1, "Review changed badge runtime before exporting"
    # Route tables follow the deployment base, including client hydration.
    text = re.sub(r'path:`/([^`]*)`', lambda m: 'path:`' + BASE + '/' + m[1] + '`', text)
    return text.replace(SOURCE, PUBLIC)


def page_url(path):
    return PUBLIC + ("/" if path == "/" else path.rstrip("/") + "/")


def prepare_html(raw, path):
    soup = BeautifulSoup(raw, "html.parser")
    for element in soup.select('#__framer-badge-container, script[src*="events.framer.com"], link[href*="framer.com/edit/"]'):
        element.decompose()
    for script in soup.find_all("script"):
        if not script.get("src") and script.string and "framer.com/edit/init.mjs" in script.string:
            script.decompose()
    for a in soup.find_all("a", href=True):
        if a.get_text(" ", strip=True) in {"Download Daydreamer for Mac", "Download for Mac", "Start free today"}:
            a["href"] = DOWNLOAD
            continue
        href = a["href"]
        target = urlsplit(urljoin(SOURCE + path, href))
        if target.netloc == urlsplit(SOURCE).netloc:
            a["href"] = BASE + (target.path.rstrip("/") + "/" if target.path != "/" else "/")
            if target.query:
                a["href"] += "?" + target.query
            if target.fragment:
                a["href"] += "#" + target.fragment
    for tag in soup.select('link[rel="canonical"], meta[property="og:url"]'):
        tag["href" if tag.name == "link" else "content"] = page_url(path)
    if soup.title and "Tidemark" in soup.title.get_text():
        soup.title.string = "Privacy Policy | Daydreamer" if path == "/privacy" else "Daydreamer – Your Holiday Plans. Sorted."
    style = soup.new_tag("style", id="daydreamer-export-style")
    style.string = '#__framer-badge-container,.__framer-badge,[data-framer-editorbar]{display:none!important}'
    soup.head.append(style)
    script = soup.new_tag("script", src=BASE + "/navigation.js")
    soup.head.append(script)
    return replacement_text(str(soup)).replace(SOURCE, PUBLIC)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sitemap = ET.fromstring(fetch(SOURCE + "/sitemap.xml"))
    urls = [n.text for n in sitemap.iter() if n.tag.endswith("loc")]
    pages = {}
    with ThreadPoolExecutor(max_workers=8) as pool:
        for url, data in zip(urls, pool.map(fetch, urls)):
            pages[urlsplit(url).path] = data.decode("utf-8")
    pending = set()
    for path, html in pages.items():
        pending |= discover(html, SOURCE + path)
    while pending:
        batch = sorted(pending - content.keys())
        if not batch:
            break
        pending = set()
        with ThreadPoolExecutor(max_workers=8) as pool:
            for url, data in zip(batch, pool.map(fetch, batch)):
                if len(data) > 90_000_000:
                    raise ValueError("Asset exceeds safe GitHub file size: " + url)
                content[url] = data
                assets[url] = asset_path(url)
                if Path(urlsplit(url).path).suffix in TEXT_EXTENSIONS:
                    pending |= discover(data.decode("utf-8"), url)
        print(f"Downloaded {len(content)} assets", flush=True)
    for url, data in content.items():
        target = OUT / assets[url]
        target.parent.mkdir(parents=True, exist_ok=True)
        if Path(urlsplit(url).path).suffix in TEXT_EXTENSIONS:
            text = data.decode("utf-8")
            if "/script_main." in url:
                text = patch_main(text)
            text = replacement_text(text)
            text = re.sub(r'\n?//# sourceMappingURL=.*', '', text)
            data = text.encode("utf-8")
        target.write_bytes(data)
    # Remove stale generated assets so repeat exports don't retain old runtimes.
    expected_assets = set(assets.values())
    for old in (OUT / "assets").rglob("*"):
        if old.is_file() and old.relative_to(OUT).as_posix() not in expected_assets:
            old.unlink()
    for path, raw in pages.items():
        target = OUT / path.strip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(prepare_html(raw, path))
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + ''.join('<url><loc>' + page_url(p) + '</loc></url>' for p in pages) + '</urlset>\n')
    (ROOT / "migration-manifest.json").write_text(json.dumps({"source": SOURCE, "destination": PUBLIC, "pages": list(pages), "assets": len(assets), "assetBytes": sum(len(b) for b in content.values())}, indent=2) + "\n")
    print(f"Ready: {len(pages)} pages, {len(assets)} assets, {sum(len(b) for b in content.values()) / 1e6:.1f} MB", flush=True)


if __name__ == "__main__":
    main()
