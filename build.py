"""Build the five static portfolio pages with the Python standard library."""

import argparse
import json
import shutil
from html import escape
from pathlib import Path
from string import Template

ROOT = Path(__file__).resolve().parent
LANGUAGES = {
    "kk": ("ҚАЗ", "Қазақша", "kk/"),
    "ru": ("RU", "Русский", "./"),
    "en": ("EN", "English", "en/"),
    "es": ("ES", "Español", "es/"),
    "de": ("DE", "Deutsch", "de/"),
}
SECTION_IDS = ("about", "education", "projects", "plans")
COURSE_CODES = (
    ("INFT1101", "MATH1203", "LAN1197", "HUM1101", "CSCI1103", "MAT1245"),
    ("CSCI2104", "CSCI2105", "LAN1119", "CSCI3115", "STAT2201", "PHE108"),
)
STACK_LABELS = {
    "kk": "Технологиялар",
    "ru": "Технологии",
    "en": "Technology stack",
    "es": "Tecnologías",
    "de": "Technologien",
}
GITHUB = "https://github.com/aminasshk"
PHOTO_URL = "https://commons.wikimedia.org/wiki/File:Almaty_K%C3%B6k_T%C3%B6be.jpg"
PORTRAIT = "ami-portrait.webp"
SCHOOL_URL = "https://178.alschool.kz/main/1249-licej-tlzhaty.html"
INTENTION_URL = (
    "https://www.islamweb.net/ar/library/content/60/1407/"
    "%D8%B9%D8%A8%D8%AF-%D8%A7%D9%84%D9%84%D9%87-%D8%A8%D9%86-%D8%A7%D9%84%D9%85%D8%A8%D8%A7%D8%B1%D9%83"
)


def locale_href(current, target):
    prefix = "" if current == "ru" else "../"
    path = LANGUAGES[target][2]
    if path == "./":
        return prefix or "./"
    return prefix + path


def language_menu(lang):
    links = []
    for code, (label, name, _) in LANGUAGES.items():
        current = ' aria-current="page"' if code == lang else ""
        links.append(
            f'<a href="{locale_href(lang, code)}" lang="{code}" hreflang="{code}" '
            f'aria-label="{name}" title="{name}"{current}>{label}</a>'
        )
    return "\n        ".join(links)


def render_courses(years, courses):
    groups = []
    start = 0
    for year, codes in zip(years, COURSE_CODES, strict=True):
        end = start + len(codes)
        rows = []
        for code, (name, description) in zip(codes, courses[start:end], strict=True):
            rows.append(
                '<div class="course-row">'
                f'<dt><span class="course-code">{code}</span>{escape(name)}</dt>'
                f'<dd>{escape(description)}</dd></div>'
            )
        groups.append(
            f'<details class="course-group"><summary>{escape(year)}'
            '<span aria-hidden="true"></span></summary>'
            f'<dl>{"".join(rows)}</dl></details>'
        )
        start = end
    return "\n        ".join(groups)


def hero_photo(texts, prefix):
    if (ROOT / "assets" / PORTRAIT).is_file():
        return {
            "hero_photo_class": " hero-photo--portrait",
            "hero_photo_file": PORTRAIT,
            "hero_photo_srcset": "",
            "hero_photo_alt": escape(texts["portraitAlt"]),
            "hero_photo_credit": "",
        }
    return {
        "hero_photo_class": "",
        "hero_photo_file": "almaty-640.webp",
        "hero_photo_srcset": (
            f' srcset="{prefix}assets/almaty-640.webp 640w, {prefix}assets/almaty-1280.webp 1280w"'
            ' sizes="(max-width: 760px) calc(100vw - 36px), (max-width: 1240px) 50vw, 590px"'
        ),
        "hero_photo_alt": escape(texts["photoAlt"]),
        "hero_photo_credit": (
            f'<a href="{PHOTO_URL}">{escape(texts["photoCredit"])} <span aria-hidden="true">↗</span></a>'
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()

    content = {
        lang: json.loads((ROOT / "content" / f"{lang}.json").read_text(encoding="utf-8"))
        for lang in LANGUAGES
    }
    required_keys = set(content["ru"])
    for lang, texts in content.items():
        if set(texts) != required_keys:
            raise ValueError(f"{lang}: translation keys differ from Russian")
        if len(texts["courses"]) != sum(map(len, COURSE_CODES)):
            raise ValueError(f"{lang}: expected a translation for each course")

    template = Template((ROOT / "page.html").read_text(encoding="utf-8"))
    for lang, texts in content.items():
        destination = args.output / LANGUAGES[lang][2]
        destination.mkdir(parents=True, exist_ok=True)
        tokens = {key: escape(value) for key, value in texts.items() if isinstance(value, str)}
        prefix = "" if lang == "ru" else "../"
        tokens.update(hero_photo(texts, prefix))
        tokens.update(
            lang=lang,
            prefix=prefix,
            github=GITHUB,
            school_url=SCHOOL_URL,
            intention_url=INTENTION_URL,
            stack_label=STACK_LABELS[lang],
            alternates="\n".join(
                f'  <link rel="alternate" hreflang="{other}" href="{locale_href(lang, other)}">'
                for other in LANGUAGES
            ),
            nav_links="\n        ".join(
                f'<a href="#{anchor}">{escape(label)}</a>'
                for anchor, label in zip(SECTION_IDS, texts["nav"], strict=True)
            ),
            language_links=language_menu(lang),
            course_groups=render_courses(texts["years"], texts["courses"]),
            interest_items="".join(f"<li>{escape(interest)}</li>" for interest in texts["interests"]),
        )
        (destination / "index.html").write_text(template.substitute(tokens), encoding="utf-8")
    shutil.copytree(ROOT / "assets", args.output / "assets", dirs_exist_ok=True)
    print(f"Built {len(LANGUAGES)} pages in {args.output.resolve()}")


if __name__ == "__main__":
    main()
