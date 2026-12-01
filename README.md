# frederic-bouchard.ca

Personal website, in English (`/`) and French (`/fr/`). Plain static HTML, hosted on Cloudflare Pages.

## How it's organised

- `build.py`: all page text (both languages) and the page templates.
- `data/highlights.json`: the Highlights list (newest first; the first 3 appear on the home page).
- `data/publications.json`: papers. `"selected": true` puts a paper on the Publications page; `"areas"` lists it on the matching research pages.
- `assets/`: stylesheet, favicon and portrait photo (`assets/portrait.jpg` replaces the "FB" placeholder automatically).
- `site/`: the generated website. Don't edit by hand; it's rebuilt from the files above.

## Making a change

1. Edit `build.py` or a file in `data/`.
2. Run `python3 build.py` (only needs Python 3, no packages).
3. Commit and push to `main`. Cloudflare publishes it within a minute.

## Cloudflare Pages settings

- Connect this GitHub repository in Cloudflare → Workers & Pages → Create → Pages.
- Production branch: `main`
- Build command: *(leave empty)*
- Build output directory: `site`
- Custom domain: add `frederic-bouchard.ca` (and `www.frederic-bouchard.ca`) under the project's Custom domains.
