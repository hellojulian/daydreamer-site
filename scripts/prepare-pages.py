"""Copy the reviewed website into the GitHub Pages publishing directory."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
source = root / "site" / "daydreamer-site"
destination = root / "docs"
shutil.copytree(source, destination, dirs_exist_ok=True)
(destination / ".nojekyll").touch()
(destination / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://hellojulian.github.io/daydreamer-site/sitemap.xml\n")
print("Prepared GitHub Pages files")
