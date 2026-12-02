# Daydreamer website

Static migration of the public Daydreamer marketing website to GitHub Pages.

- Website: https://daydreamer.studiohola.au/
- Original published design: https://abundant-customers-510927.framer.app/
- Mac downloads: https://github.com/hellojulian/daydreamer-releases/releases

This repository contains website files and public assets. The Daydreamer application source remains in its separate private repository.

## Publishing

GitHub Pages publishes the `docs` directory on the `main` branch. The `site/daydreamer-site` directory is the local preview/export source; `docs` is a generated copy for Pages.

The exported JavaScript retains the original responsive layouts and interactions. Framer’s promotional badge, on-page editor entry point and Framer analytics script are removed. Navigation, asset paths, canonical URLs and the sitemap use the custom-domain root. `docs/CNAME` preserves the GitHub Pages domain setting.

Download buttons point directly to the public Mac release. The contact form opens the visitor's email app addressed to hi@studiohola.au; GitHub Pages does not provide a form delivery backend. Placeholder contact text, an accidentally published privacy editing instruction and template page titles are corrected during migration.

This is a static snapshot. Future edits in Framer do not automatically update it. To re-export the published site:

```sh
python3 -m pip install -r requirements.txt
python3 scripts/mirror.py
python3 scripts/prepare-pages.py
```

For a local preview, serve the exported site and open `/`:

```sh
python3 -m http.server 4173 --directory site/daydreamer-site
```

Copyright Studio Hola. Original template and third-party asset licences remain applicable.
