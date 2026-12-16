#!/usr/bin/env python3
"""Build a fully offline single-file site by embedding all photo bytes as data URIs."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlparse
import base64, mimetypes, re, sys

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "index.html"
OUT = ROOT / "dist" / "index.html"
text = SOURCE.read_text(encoding="utf-8")
urls = list(dict.fromkeys(re.findall(r'https://images\\.unsplash\\.com/[^\\\'\"\\s)]+', text)))
if not urls:
    raise SystemExit("No remote image URLs found; refusing to publish an unverified build.")
cache = {}
for i, url in enumerate(urls, 1):
    req = Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; OfflineSchoolSite/1.0)"})
    with urlopen(req, timeout=45) as response:
        data = response.read()
        mime = response.headers.get_content_type()
    if not mime.startswith("image/") or len(data) < 2048:
        raise SystemExit(f"Image {i} did not download as a valid image: {url}")
    cache[url] = f"data:{mime};base64," + base64.b64encode(data).decode("ascii")
    print(f"Embedded image {i}/{len(urls)} ({len(data)} bytes)")
for url, data_uri in cache.items():
    text = text.replace(url, data_uri)
if re.search(r'https?://images\\.unsplash\\.com/', text):
    raise SystemExit("Some external image URLs remain; refusing to publish.")
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(text, encoding="utf-8")
print(f"Built {OUT} ({OUT.stat().st_size} bytes), {len(cache)} unique embedded images.")
