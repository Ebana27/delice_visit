#!/usr/bin/env python3
"""Lightweight checks for the JavaScript-free Delice Visit static site."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
IGNORED_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__"}


class PageParser(HTMLParser):
    def __init__(self, page: Path) -> None:
        super().__init__(convert_charrefs=True)
        self.page = page
        self.ids: set[str] = set()
        self.duplicate_ids: set[str] = set()
        self.links: list[str] = []
        self.resources: list[str] = []
        self.errors: list[str] = []
        self.anchor_depth = 0
        self.form_depth = 0
        self.scripts = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if tag == "a":
            if self.anchor_depth:
                self.errors.append("balise <a> imbriquée")
            self.anchor_depth += 1
            if values.get("href") is not None:
                self.links.append(values["href"] or "")
        if tag == "form":
            self.form_depth += 1
        if tag in {"input", "select", "textarea", "button"} and self.form_depth and "name" in values:
            self.errors.append(f"champ de formulaire avec attribut name={values.get('name')!r}")
        if tag == "script":
            self.scripts += 1
        if values.get("id"):
            element_id = values["id"] or ""
            if element_id in self.ids:
                self.duplicate_ids.add(element_id)
            self.ids.add(element_id)
        reference = values.get("src")
        if tag == "link":
            reference = values.get("href")
        if reference:
            self.resources.append(reference)
        for name, value in attrs:
            if name.lower().startswith("on"):
                self.errors.append(f"attribut JavaScript interdit: {name}")
            if name.lower() in {"href", "src", "action"} and value and value.strip().lower().startswith("javascript:"):
                self.errors.append("URL javascript: interdite")

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.anchor_depth:
            self.anchor_depth -= 1
        if tag == "form" and self.form_depth:
            self.form_depth -= 1


def local_target(page: Path, url_path: str) -> Path:
    decoded = unquote(url_path)
    if decoded.startswith("/"):
        return (ROOT / decoded.lstrip("/")).resolve()
    return (page.parent / decoded).resolve()


def inside_root(path: Path) -> bool:
    try:
        path.relative_to(ROOT)
        return True
    except ValueError:
        return False


def main() -> int:
    pages = sorted(ROOT.rglob("*.html"))
    parsers: dict[Path, PageParser] = {}
    failures: list[str] = []

    if not pages:
        print("ÉCHEC : aucune page HTML trouvée.")
        return 1

    for page in pages:
        parser = PageParser(page)
        parser.feed(page.read_text(encoding="utf-8"))
        parsers[page.resolve()] = parser
        relative = page.relative_to(ROOT)
        if parser.scripts:
            failures.append(f"{relative}: {parser.scripts} balise(s) <script> interdite(s)")
        failures.extend(f"{relative}: {error}" for error in parser.errors)
        failures.extend(f"{relative}: id dupliqué #{item}" for item in sorted(parser.duplicate_ids))

    source_files = (
        path for path in ROOT.rglob("*")
        if path.is_file() and not any(part in IGNORED_DIRS for part in path.relative_to(ROOT).parts)
    )
    js_files = sorted(path.relative_to(ROOT) for path in source_files if path.suffix.lower() in {".js", ".mjs", ".cjs"})
    failures.extend(f"fichier JavaScript interdit: {path}" for path in js_files)

    for page in pages:
        parser = parsers[page.resolve()]
        for reference in parser.resources + parser.links:
            parsed = urlsplit(reference)
            if parsed.scheme or reference.startswith("//"):
                continue
            target = local_target(page, parsed.path) if parsed.path else page.resolve()
            if not inside_root(target):
                failures.append(f"{page.relative_to(ROOT)}: chemin local hors du projet: {reference}")
                continue
            if not target.exists():
                failures.append(f"{page.relative_to(ROOT)}: ressource ou lien local absent: {reference}")
                continue
            if parsed.fragment and target.suffix.lower() == ".html" and target.resolve() in parsers:
                if unquote(parsed.fragment) not in parsers[target.resolve()].ids:
                    failures.append(f"{page.relative_to(ROOT)}: ancre locale absente: {reference}")

    if failures:
        print("ÉCHEC des contrôles du site :")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(f"OK : {len(pages)} pages HTML; liens, ressources et ancres locaux présents.")
    print("OK : aucun JavaScript, formulaire à champs nommés ou lien imbriqué.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
