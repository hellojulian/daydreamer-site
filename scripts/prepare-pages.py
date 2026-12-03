"""Copy the reviewed website into the GitHub Pages publishing directory."""
from pathlib import Path
import shutil

root = Path(__file__).resolve().parents[1]
source = root / "site" / "daydreamer-site"
destination = root / "docs"
# Publish exactly the reviewed export, without stale files from earlier snapshots.
if destination.exists():
    shutil.rmtree(destination)
shutil.copytree(source, destination)
(destination / ".nojekyll").touch()
(destination / "CNAME").write_text("daydreamer.studiohola.au\n")
(destination / "robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: https://daydreamer.studiohola.au/sitemap.xml\n")
print("Prepared GitHub Pages files")
