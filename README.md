# Ami · Personal Portfolio

A five-language portfolio for Ami, a third-year Information Systems student at the Kazakh-British Technical University (KBTU) in Almaty. It covers her education, the AirWatch team project, her interests and career plans. AirWatch is presented as a project case study.

[InfinityFree domain](https://ami-portfolio.infy.click/kk/#about) · [GitHub repository](https://github.com/aminasshk/ami-portfolio)

## Features

- Full Kazakh (`kk`), Russian (`ru`), English (`en`), Spanish (`es`) and German (`de`) pages.
- Language links preserve the visible section when JavaScript is enabled. Direct locale links work without JavaScript.
- Responsive layout, keyboard navigation, a skip link, visible focus, native course accordions and reduced-motion support.
- Education at KBTU and Lyceum No. 178, 12 course descriptions, an AirWatch project summary, a Smart Sales course card and professional links.
- Static delivery with local assets. The portfolio has no backend, visitor accounts, forms, site cookies or analytics.

## Run locally

Use Python 3.10 or later. The build uses the Python standard library.

```sh
python build.py
python -m http.server 3000 --directory dist
```

Open [http://localhost:3000/](http://localhost:3000/). Russian is at the root. Kazakh, English, Spanish and German are under `kk/`, `en/`, `es/` and `de/`.

## Repository layout

```text
build.py              Static site builder
page.html             Shared semantic HTML template
content/              Five JSON files with localized text and metadata
assets/               CSS, language navigation, photos and local fonts
docs/                 Requirements, design, UML and verification notes
tools/check.py        Browser smoke and accessibility checks
tools/preview.py      Local preview and ZIP download routes
dist/                 Generated website; created by the build
```

Edit the JSON files to update translated copy and rebuild all five pages. The builder validates matching translation keys and a complete course list. Requirements and acceptance criteria are in [docs/requirements.md](docs/requirements.md). The sitemap, wireframes, design decisions and content inventory are in [docs/design.md](docs/design.md). The two UML sources are [the language-switch sequence](docs/language-switch.mmd) and [the component diagram](docs/components.mmd).

## Checks

With the local server running, install Playwright and Chromium to repeat the browser checks.

```sh
python -m pip install playwright
python -m playwright install chromium
python tools/check.py --browser chromium
```

Pass `--executable` to use an installed Chromium binary and `--axe-file` to load an optional local copy of axe-core. The suite checks the five locale routes, an anchor-preserving language switch, course and privacy disclosures, keyboard operation, image loading, navigation with JavaScript disabled and widths from 320 to 1440 px. See [the verification record](docs/verification.md) for test coverage and pending live and manual checks.

## Deploy to InfinityFree

Build the site and upload the contents of `dist/` to the account's `htdocs/` via File Manager or FTP. Place `index.html` directly in `htdocs/` alongside `assets/`, `kk/`, `en/`, `es/` and `de/`. Open the assigned HTTPS address and check the portrait, assets, all language paths and the mobile layout.

## Credits and privacy

- Ami supplied the portrait for publication. The optimized WebP uses a crop of her original photograph. The original archive is kept out of the repository.
- The fallback city photograph is [Almaty Kök Töbe by Dauren Nabijan, CC0 1.0](https://commons.wikimedia.org/wiki/File:Almaty_K%C3%B6k_T%C3%B6be.jpg).
- Golos Text and Playfair Display are distributed under SIL OFL 1.1. License files are in `assets/fonts/`.
- School details come from [the official profile of Lyceum No. 178](https://178.alschool.kz/main/1249-licej-tlzhaty.html). The intention quotation is attributed to Abdullah ibn al-Mubarak in [Siyar Aʿlam al-Nubalaʾ](https://www.islamweb.net/ar/library/content/60/1407/%D8%B9%D8%A8%D8%AF-%D8%A7%D9%84%D9%84%D9%87-%D8%A8%D9%86-%D8%A7%D9%84%D9%85%D8%A8%D8%A7%D8%B1%D9%83).
- The Smart Sales course is described in text. The scanned certificate is kept separate.
