#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from textwrap import shorten

from bs4 import BeautifulSoup, NavigableString, Tag


REPO_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE_HTML = Path("${HOME}/Downloads/C++ Core Guidelines.html")
DEFAULT_SOURCE_ASSETS = Path("${HOME}/Downloads/C++ Core Guidelines_files")
REFERENCES_ROOT = PLUGIN_ROOT / "references"
SECTIONS_ROOT = REFERENCES_ROOT / "sections"
THEMES_ROOT = REFERENCES_ROOT / "themes"
METADATA_ROOT = REFERENCES_ROOT / "metadata"
SKILLS_ROOT = PLUGIN_ROOT / "skills"


@dataclass(frozen=True)
class SectionSpec:
    key: str
    anchor_id: str
    code: str
    display_title: str
    slug: str
    skill_slug: str
    kind: str


@dataclass(frozen=True)
class ThemeSpec:
    slug: str
    skill_slug: str
    title: str
    summary: str
    section_keys: tuple[str, ...]
    keywords: tuple[str, ...]


SECTION_SPECS = [
    SectionSpec("front-matter", "c-core-guidelines", "Front", "Front Matter", "front-matter", "front-matter", "front-matter"),
    SectionSpec("abstract", "abstract", "Abstract", "Abstract", "abstract", "abstract", "overview"),
    SectionSpec("in", "in-introduction", "In", "In: Introduction", "in-introduction", "introduction", "core"),
    SectionSpec("p", "p-philosophy", "P", "P: Philosophy", "p-philosophy", "philosophy", "core"),
    SectionSpec("i", "i-interfaces", "I", "I: Interfaces", "i-interfaces", "interfaces", "core"),
    SectionSpec("f", "f-functions", "F", "F: Functions", "f-functions", "functions", "core"),
    SectionSpec(
        "c",
        "c-classes-and-class-hierarchies",
        "C",
        "C: Classes and class hierarchies",
        "c-classes-and-class-hierarchies",
        "classes",
        "core",
    ),
    SectionSpec("enum", "enum-enumerations", "Enum", "Enum: Enumerations", "enum-enumerations", "enumerations", "core"),
    SectionSpec("r", "r-resource-management", "R", "R: Resource management", "r-resource-management", "resource-management", "core"),
    SectionSpec(
        "es",
        "es-expressions-and-statements",
        "ES",
        "ES: Expressions and statements",
        "es-expressions-and-statements",
        "expressions-statements",
        "core",
    ),
    SectionSpec("per", "per-performance", "Per", "Per: Performance", "per-performance", "performance", "core"),
    SectionSpec(
        "cp",
        "cp-concurrency-and-parallelism",
        "CP",
        "CP: Concurrency and parallelism",
        "cp-concurrency-and-parallelism",
        "concurrency",
        "core",
    ),
    SectionSpec("e", "e-error-handling", "E", "E: Error handling", "e-error-handling", "error-handling", "core"),
    SectionSpec(
        "con",
        "con-constants-and-immutability",
        "Con",
        "Con: Constants and immutability",
        "con-constants-and-immutability",
        "constants-immutability",
        "core",
    ),
    SectionSpec(
        "t",
        "t-templates-and-generic-programming",
        "T",
        "T: Templates and generic programming",
        "t-templates-and-generic-programming",
        "templates-generics",
        "core",
    ),
    SectionSpec(
        "cpl",
        "cpl-c-style-programming",
        "CPL",
        "CPL: C-style programming",
        "cpl-c-style-programming",
        "c-style-programming",
        "core",
    ),
    SectionSpec("sf", "sf-source-files", "SF", "SF: Source files", "sf-source-files", "source-files", "core"),
    SectionSpec(
        "sl",
        "sl-the-standard-library",
        "SL",
        "SL: The Standard Library",
        "sl-the-standard-library",
        "standard-library",
        "core",
    ),
    SectionSpec(
        "a",
        "a-architectural-ideas",
        "A",
        "A: Architectural ideas",
        "a-architectural-ideas",
        "architectural-ideas",
        "support",
    ),
    SectionSpec(
        "nr",
        "nr-non-rules-and-myths",
        "NR",
        "NR: Non-Rules and myths",
        "nr-non-rules-and-myths",
        "non-rules-myths",
        "support",
    ),
    SectionSpec("rf", "rf-references", "RF", "RF: References", "rf-references", "references", "support"),
    SectionSpec("pro", "pro-profiles", "Pro", "Pro: Profiles", "pro-profiles", "profiles", "support"),
    SectionSpec(
        "gsl",
        "gsl-guidelines-support-library",
        "GSL",
        "GSL: Guidelines support library",
        "gsl-guidelines-support-library",
        "guidelines-support-library",
        "support",
    ),
    SectionSpec(
        "nl",
        "nl-naming-and-layout-suggestions",
        "NL",
        "NL: Naming and layout suggestions",
        "nl-naming-and-layout-suggestions",
        "naming-layout",
        "support",
    ),
    SectionSpec(
        "faq",
        "faq-answers-to-frequently-asked-questions",
        "FAQ",
        "FAQ: Answers to frequently asked questions",
        "faq-answers-to-frequently-asked-questions",
        "faq",
        "support",
    ),
    SectionSpec(
        "appendix-a",
        "appendix-a-libraries",
        "Appendix A",
        "Appendix A: Libraries",
        "appendix-a-libraries",
        "appendix-libraries",
        "appendix",
    ),
    SectionSpec(
        "appendix-b",
        "appendix-b-modernizing-code",
        "Appendix B",
        "Appendix B: Modernizing code",
        "appendix-b-modernizing-code",
        "appendix-modernizing-code",
        "appendix",
    ),
    SectionSpec(
        "appendix-c",
        "appendix-c-discussion",
        "Appendix C",
        "Appendix C: Discussion",
        "appendix-c-discussion",
        "appendix-discussion",
        "appendix",
    ),
    SectionSpec(
        "appendix-d",
        "appendix-d-supporting-tools",
        "Appendix D",
        "Appendix D: Supporting tools",
        "appendix-d-supporting-tools",
        "appendix-tools",
        "appendix",
    ),
    SectionSpec("glossary", "glossary", "Glossary", "Glossary", "glossary", "glossary", "back-matter"),
    SectionSpec(
        "todo",
        "to-do-unclassified-proto-rules",
        "To-do",
        "To-do: Unclassified proto-rules",
        "todo-unclassified-proto-rules",
        "todo",
        "back-matter",
    ),
    SectionSpec("bibliography", "bibliography", "Bibliography", "Bibliography", "bibliography", "bibliography", "back-matter"),
]


THEME_SPECS = [
    ThemeSpec(
        "safety",
        "safety",
        "Safety",
        "Safety-oriented guidance that emphasizes type discipline, lifetime management, invariants, and avoiding undefined behavior.",
        ("abstract", "in", "i", "c", "r", "es", "e", "con", "sl", "pro", "gsl"),
        ("safety", "type safety", "resource safety", "invariants", "undefined behavior"),
    ),
    ThemeSpec(
        "interfaces-and-apis",
        "interfaces-apis",
        "Interfaces and APIs",
        "Cross-cutting guidance for explicit contracts, stable interfaces, and precise API design.",
        ("in", "i", "f", "c", "e", "sl"),
        ("interfaces", "apis", "contracts", "abstractions", "design"),
    ),
    ThemeSpec(
        "functions-and-contracts",
        "functions-contracts",
        "Functions and Contracts",
        "Guidance for designing callable boundaries, preconditions, postconditions, and function-level correctness.",
        ("in", "i", "f", "e", "con"),
        ("functions", "contracts", "preconditions", "postconditions", "call boundaries"),
    ),
    ThemeSpec(
        "classes-and-object-design",
        "classes-design",
        "Classes and Object Design",
        "Guidance for type design, class hierarchies, object semantics, and well-formed abstraction boundaries.",
        ("c", "enum", "r", "con", "sf"),
        ("classes", "objects", "hierarchies", "value semantics", "type design"),
    ),
    ThemeSpec(
        "ownership-and-resource-lifetime",
        "owner-lifetime",
        "Ownership and Resource Lifetime",
        "Guidance for explicit ownership, RAII, handles, cleanup, and lifetime-safe code.",
        ("r", "c", "i", "gsl", "pro", "sl"),
        ("ownership", "resources", "lifetime", "raii", "cleanup"),
    ),
    ThemeSpec(
        "expressions-statements-and-correctness",
        "expr-correctness",
        "Expressions, Statements, and Correctness",
        "Guidance for clear expressions, predictable control flow, assertions, and avoiding subtle semantic traps.",
        ("es", "con", "e", "cpl", "nr"),
        ("expressions", "statements", "correctness", "control flow", "assertions"),
    ),
    ThemeSpec(
        "performance",
        "performance",
        "Performance",
        "Guidance for cost-aware design, avoiding accidental overhead, and reasoning about performance-sensitive choices.",
        ("per", "sl", "r", "c", "t"),
        ("performance", "cost", "efficiency", "overhead", "measurement"),
    ),
    ThemeSpec(
        "concurrency",
        "concurrency",
        "Concurrency",
        "Guidance for concurrent code, synchronization, ownership boundaries, and safe parallel execution.",
        ("cp", "r", "e", "sl", "pro"),
        ("concurrency", "parallelism", "threads", "synchronization", "shared state"),
    ),
    ThemeSpec(
        "error-handling",
        "error-handling",
        "Error Handling",
        "Guidance for expressing failure, exception safety, recovery strategy, and consistent error paths.",
        ("e", "i", "f", "c", "nr"),
        ("errors", "exceptions", "failure", "recovery", "error handling"),
    ),
    ThemeSpec(
        "constants-and-immutability",
        "const-immutability",
        "Constants and Immutability",
        "Guidance for const-correctness, stable state, and reducing mutation surfaces.",
        ("con", "i", "c", "f", "es"),
        ("const", "immutability", "state", "mutation", "readonly"),
    ),
    ThemeSpec(
        "templates-and-generic-programming",
        "templates-generic",
        "Templates and Generic Programming",
        "Guidance for generic code, constraints, concepts, and reusable type-parameterized design.",
        ("t", "i", "f", "c", "sl"),
        ("templates", "generic programming", "concepts", "constraints", "metaprogramming"),
    ),
    ThemeSpec(
        "c-style-legacy-constraints",
        "c-legacy",
        "C-Style Legacy Constraints",
        "Guidance for legacy C-style code, migration boundaries, and deliberately limiting low-level idioms.",
        ("cpl", "appendix-b", "nr", "sl"),
        ("legacy", "c style", "migration", "low-level", "compatibility"),
    ),
    ThemeSpec(
        "source-layout-and-organization",
        "source-layout",
        "Source Layout and Organization",
        "Guidance for translation-unit boundaries, naming, layout, profiles, and tooling-aware organization.",
        ("sf", "nl", "pro", "appendix-d"),
        ("source files", "layout", "organization", "naming", "tooling"),
    ),
    ThemeSpec(
        "standard-library-usage",
        "stdlib-usage",
        "Standard Library Usage",
        "Guidance for leaning on the standard library and guideline support types instead of rebuilding low-level machinery.",
        ("sl", "gsl", "r", "i", "appendix-a"),
        ("standard library", "gsl", "containers", "algorithms", "library"),
    ),
    ThemeSpec(
        "modernization-and-profiles",
        "modernization-profiles",
        "Modernization and Profiles",
        "Guidance for adopting modern C++, using profiles, and staging safer migration from older code styles.",
        ("in", "pro", "gsl", "appendix-b", "appendix-d", "faq"),
        ("modernization", "profiles", "migration", "adoption", "tooling"),
    ),
]


SECTION_BY_KEY = {section.key: section for section in SECTION_SPECS}
THEMES_BY_SECTION = {section.key: [] for section in SECTION_SPECS}
for theme in THEME_SPECS:
    for section_key in theme.section_keys:
        THEMES_BY_SECTION[section_key].append(theme)


RULE_PREFIX_RE = re.compile(r"^[A-Za-z][A-Za-z0-9.]*$")
SAVED_FROM_URL_RE = re.compile(r"saved from url=\(\d+\)(https?://[^ >]+)")


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def shorten_summary(text: str) -> str:
    compact = normalize_text(text)
    if not compact:
        return ""
    return shorten(compact, width=180, placeholder="...")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def quote_yaml(text: str) -> str:
    return json.dumps(text, ensure_ascii=False)


def render_frontmatter(data: dict[str, object]) -> str:
    lines = ["---"]
    for key, value in data.items():
        if isinstance(value, list):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {quote_yaml(str(item))}")
        elif value is None:
            lines.append(f"{key}: null")
        else:
            lines.append(f"{key}: {quote_yaml(str(value))}")
    lines.append("---")
    return "\n".join(lines)


def collapse_blank_lines(text: str) -> str:
    return re.sub(r"\n{3,}", "\n\n", text).strip() + "\n"


def render_inline(node: object) -> str:
    if isinstance(node, NavigableString):
        return str(node)
    if not isinstance(node, Tag):
        return ""

    name = node.name.lower()
    if name == "br":
        return "  \n"

    if name == "code" and node.parent and node.parent.name != "pre":
        code_text = node.get_text("", strip=False).strip()
        return f"`{code_text}`" if code_text else ""

    if name == "a":
        text = normalize_text("".join(render_inline(child) for child in node.children))
        href = (node.get("href") or "").strip()
        if not text:
            text = normalize_text(node.get_text(" ", strip=True))
        if not href or href.startswith("javascript:"):
            return text
        return f"[{text}]({href})"

    inner = "".join(render_inline(child) for child in node.children)
    inner = re.sub(r"[ \t\f\v]+", " ", inner)
    inner = re.sub(r" *\n *", "\n", inner)
    inner = re.sub(r" +([,.;:!?])", r"\1", inner)
    inner = inner.strip()

    if not inner:
        return ""
    if name in {"strong", "b"}:
        return f"**{inner}**"
    if name in {"em", "i"}:
        return f"*{inner}*"
    return inner


def render_list(tag: Tag, indent: str = "", ordered: bool = False) -> str:
    lines: list[str] = []
    items = [child for child in tag.children if isinstance(child, Tag) and child.name == "li"]
    for index, item in enumerate(items, start=1):
        bullet = f"{index}." if ordered else "-"
        inline_parts: list[str] = []
        nested_lists: list[Tag] = []
        for child in item.children:
            if isinstance(child, Tag) and child.name in {"ul", "ol"}:
                nested_lists.append(child)
                continue
            inline_parts.append(render_inline(child))
        item_text = normalize_text(" ".join(part for part in inline_parts if part))
        lines.append(f"{indent}{bullet} {item_text}".rstrip())
        for nested in nested_lists:
            nested_md = render_list(nested, indent + "  ", ordered=nested.name == "ol")
            if nested_md:
                lines.append(nested_md)
    return "\n".join(lines).strip()


def render_table(tag: Tag) -> str:
    rows: list[list[str]] = []
    for row in tag.find_all("tr"):
        cells = [normalize_text(cell.get_text(" ", strip=True)) for cell in row.find_all(["th", "td"])]
        if cells:
            rows.append(cells)

    if not rows:
        return ""

    width = max(len(row) for row in rows)
    padded = [row + [""] * (width - len(row)) for row in rows]
    header = padded[0]
    body = padded[1:]

    lines = [
        "| " + " | ".join(header) + " |",
        "| " + " | ".join("---" for _ in header) + " |",
    ]
    for row in body:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def render_block(tag: Tag) -> str:
    name = tag.name.lower()
    if name == "p":
        text = normalize_text(render_inline(tag))
        return text
    if name in {"h2", "h3", "h4", "h5", "h6"}:
        level = int(name[1])
        text = normalize_text(tag.get_text(" ", strip=True))
        return f"{'#' * level} {text}"
    if name == "ul":
        return render_list(tag, ordered=False)
    if name == "ol":
        return render_list(tag, ordered=True)
    if name == "pre":
        code_text = tag.get_text("\n", strip=False).strip("\n")
        return f"```\n{code_text}\n```" if code_text else ""
    if name == "blockquote":
        quote = normalize_text(tag.get_text(" ", strip=True))
        if not quote:
            return ""
        return "\n".join(f"> {line}" for line in quote.splitlines())
    if name == "table":
        return render_table(tag)
    if name == "dl":
        parts: list[str] = []
        terms = [child for child in tag.children if isinstance(child, Tag) and child.name in {"dt", "dd"}]
        current_term = ""
        for child in terms:
            if child.name == "dt":
                current_term = normalize_text(child.get_text(" ", strip=True))
            else:
                desc = normalize_text(child.get_text(" ", strip=True))
                if current_term:
                    parts.append(f"- `{current_term}`: {desc}")
                elif desc:
                    parts.append(f"- {desc}")
        return "\n".join(parts)
    if name in {"div", "section", "article", "details"}:
        parts = [render_block(child) for child in tag.children if isinstance(child, Tag)]
        return "\n\n".join(part for part in parts if part)
    if name == "hr":
        return "---"
    if name == "h1":
        return ""
    return normalize_text(tag.get_text(" ", strip=True))


def extract_saved_from_url(raw_html: str) -> str:
    match = SAVED_FROM_URL_RE.search(raw_html)
    if match:
        return match.group(1)
    return "https://isocpp.github.io/CppCoreGuidelines/CppCoreGuidelines?lang=en"


def extract_rule_entries(section: SectionSpec, block_nodes: list[Tag]) -> list[dict[str, str]]:
    rule_entries: list[dict[str, str]] = []
    seen_codes: set[str] = set()

    for block in block_nodes:
        candidate_headings: list[Tag] = []
        if block.name in {"h2", "h3", "h4", "h5", "h6"}:
            candidate_headings.append(block)
        candidate_headings.extend(block.find_all(["h2", "h3", "h4", "h5", "h6"]))

        for heading in candidate_headings:
            text = normalize_text(heading.get_text(" ", strip=True))
            prefix = normalize_text(text.split(":", 1)[0])
            if "." not in prefix:
                continue
            if not RULE_PREFIX_RE.match(prefix):
                continue
            if prefix in seen_codes:
                continue
            seen_codes.add(prefix)
            rule_entries.append(
                {
                    "code": prefix,
                    "text": text,
                    "anchor_id": heading.get("id") or "",
                    "section_key": section.key,
                    "section_slug": section.slug,
                    "section_title": section.display_title,
                }
            )
    return rule_entries


def extract_summary(block_nodes: list[Tag]) -> str:
    fallback = ""
    for block in block_nodes:
        if block.name != "p":
            continue
        text = normalize_text(block.get_text(" ", strip=True))
        if not text:
            continue
        if re.fullmatch(r"[A-Z][a-z]{2} \d{1,2}, \d{4}", text):
            continue
        if not fallback:
            fallback = shorten_summary(text)
        if len(text) >= 30:
            return shorten_summary(text)
    return fallback


def collect_top_level_tags(content: Tag) -> list[Tag]:
    return [child for child in content.children if isinstance(child, Tag)]


def build_section_ranges(children: list[Tag]) -> dict[str, list[Tag]]:
    h1_indices = {
        child.get("id"): index
        for index, child in enumerate(children)
        if child.name == "h1" and child.get("id")
    }
    missing = [section.anchor_id for section in SECTION_SPECS if section.anchor_id not in h1_indices]
    if missing:
        raise SystemExit(f"Missing expected top-level sections in source HTML: {', '.join(missing)}")

    ranges: dict[str, list[Tag]] = {}
    for idx, section in enumerate(SECTION_SPECS):
        start = h1_indices[section.anchor_id]
        end = len(children)
        if idx + 1 < len(SECTION_SPECS):
            end = h1_indices[SECTION_SPECS[idx + 1].anchor_id]
        ranges[section.key] = children[start:end]
    return ranges


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def format_section_links(theme_refs: list[ThemeSpec]) -> str:
    if not theme_refs:
        return ""
    lines = ["## Related Themes", ""]
    for theme in theme_refs:
        lines.append(f"- [{theme.title}](../themes/{theme.slug}.md)")
    return "\n".join(lines)


def render_section_document(
    *,
    section: SectionSpec,
    summary: str,
    rule_entries: list[dict[str, str]],
    theme_refs: list[ThemeSpec],
    body_markdown: str,
    source_html: Path,
) -> str:
    frontmatter = render_frontmatter(
        {
            "title": section.display_title,
            "slug": section.slug,
            "kind": section.kind,
            "section_code": section.code,
            "source_html": str(source_html),
            "source_anchor": section.anchor_id,
            "build_script": str(PLUGIN_ROOT / "scripts" / "build_library.py"),
        }
    )
    lines = [
        frontmatter,
        "",
        f"# {section.display_title}",
        "",
        f"Source anchor: `{section.anchor_id}`",
        "",
        f"Summary: {summary or 'No summary extracted.'}",
        "",
        f"Captured rule-like headings: {len(rule_entries)}",
    ]
    related = format_section_links(theme_refs)
    if related:
        lines.extend(["", related])
    lines.extend(["", "## Extract", "", body_markdown.strip(), ""])
    return collapse_blank_lines("\n".join(lines))


def render_theme_document(
    *,
    theme: ThemeSpec,
    sections: list[dict[str, object]],
    source_html: Path,
) -> str:
    frontmatter = render_frontmatter(
        {
            "title": f"Theme: {theme.title}",
            "slug": theme.slug,
            "kind": "theme",
            "source_html": str(source_html),
            "build_script": str(PLUGIN_ROOT / "scripts" / "build_library.py"),
        }
    )
    lines = [
        frontmatter,
        "",
        f"# Theme: {theme.title}",
        "",
        theme.summary,
        "",
        "## Keywords",
        "",
    ]
    lines.extend(f"- `{keyword}`" for keyword in theme.keywords)
    lines.extend(["", "## Section Coverage", ""])
    for section in sections:
        lines.append(
            f"- [{section['display_title']}](../sections/{section['slug']}.md): {section['summary']}"
        )
    return collapse_blank_lines("\n".join(lines))


def render_index_document(
    *,
    source_html: Path,
    source_sha256: str,
    saved_from_url: str,
    source_assets: Path,
    visible_doc_date: str,
    sections: list[dict[str, object]],
    themes: list[dict[str, object]],
) -> str:
    frontmatter = render_frontmatter(
        {
            "title": "C++ Core Guidelines Index",
            "slug": "library-index",
            "kind": "index",
            "source_html": str(source_html),
            "source_html_sha256": source_sha256,
            "source_assets_dir": str(source_assets),
            "build_script": str(PLUGIN_ROOT / "scripts" / "build_library.py"),
        }
    )
    by_kind: dict[str, list[dict[str, object]]] = {"front-matter": [], "overview": [], "core": [], "support": [], "appendix": [], "back-matter": []}
    for section in sections:
        by_kind[section["kind"]].append(section)

    lines = [
        frontmatter,
        "",
        "# C++ Core Guidelines Index",
        "",
        f"Source HTML: `{source_html}`",
        "",
        f"Source SHA256: `{source_sha256}`",
        "",
        f"Saved-from URL: `{saved_from_url}`",
        "",
        f"Companion assets: `{source_assets}`",
        "",
        f"Visible document date: `{visible_doc_date}`",
        "",
        "## Full Extract",
        "",
        "- [C++ Core Guidelines (Full Extract)](full-guidelines.md)",
        "- [Rule Index](rules-index.md)",
    ]

    index_groups = [
        ("Front Matter and Overview", by_kind["front-matter"] + by_kind["overview"]),
        ("Core Sections", by_kind["core"]),
        ("Supporting Sections", by_kind["support"]),
        ("Appendices and Back Matter", by_kind["appendix"] + by_kind["back-matter"]),
    ]
    for title, group in index_groups:
        lines.extend(["", f"## {title}", ""])
        for section in group:
            lines.append(
                f"- [{section['display_title']}](sections/{section['slug']}.md): {section['summary']}"
            )

    lines.extend(["", "## Theme References", ""])
    for theme in themes:
        lines.append(f"- [{theme['title']}](themes/{theme['slug']}.md)")

    lines.extend(
        [
            "",
            "## Skill Roots",
            "",
            "- `../skills/reference-navigation`",
            "- `../skills/section-lookup`",
            "- `../skills/rule-lookup`",
            "- `../skills/support-sections-navigation`",
            "- `../skills/*-reviewer` and `../skills/*-implementer`",
        ]
    )
    return collapse_blank_lines("\n".join(lines))


def render_rules_index(
    *,
    source_html: Path,
    rule_entries: list[dict[str, str]],
) -> str:
    frontmatter = render_frontmatter(
        {
            "title": "C++ Core Guidelines Rule Index",
            "slug": "rules-index",
            "kind": "index",
            "source_html": str(source_html),
            "build_script": str(PLUGIN_ROOT / "scripts" / "build_library.py"),
        }
    )
    grouped: dict[str, list[dict[str, str]]] = {}
    section_titles: dict[str, str] = {}
    section_slugs: dict[str, str] = {}
    for entry in rule_entries:
        grouped.setdefault(entry["section_key"], []).append(entry)
        section_titles[entry["section_key"]] = entry["section_title"]
        section_slugs[entry["section_key"]] = entry["section_slug"]

    lines = [
        frontmatter,
        "",
        "# C++ Core Guidelines Rule Index",
        "",
        "Use this index to route rule-code queries to the right local section reference.",
    ]
    for section in SECTION_SPECS:
        entries = grouped.get(section.key)
        if not entries:
            continue
        lines.extend(
            [
                "",
                f"## [{section_titles[section.key]}](sections/{section_slugs[section.key]}.md)",
                "",
            ]
        )
        for entry in entries:
            lines.append(f"- `{entry['code']}`: {entry['text']}")
    return collapse_blank_lines("\n".join(lines))


def render_full_guidelines(
    *,
    source_html: Path,
    source_sha256: str,
    saved_from_url: str,
    section_documents: list[tuple[SectionSpec, str]],
) -> str:
    frontmatter = render_frontmatter(
        {
            "title": "C++ Core Guidelines Full Extract",
            "slug": "full-guidelines",
            "kind": "full-extract",
            "source_html": str(source_html),
            "source_html_sha256": source_sha256,
            "saved_from_url": saved_from_url,
            "build_script": str(PLUGIN_ROOT / "scripts" / "build_library.py"),
        }
    )
    lines = [
        frontmatter,
        "",
        "# C++ Core Guidelines (Full Extract)",
        "",
        "Generated from the local HTML snapshot into section-oriented Markdown.",
        "",
        "## Included Sections",
        "",
    ]
    for section, _ in section_documents:
        lines.append(f"- [{section.display_title}](sections/{section.slug}.md)")

    for _, section_doc in section_documents:
        body = section_doc.split("\n---\n", 1)
        if len(body) == 2:
            section_body = body[1].strip()
        else:
            section_body = section_doc.strip()
        lines.extend(["", "---", "", section_body])
    return collapse_blank_lines("\n".join(lines))


def render_navigation_skill(theme_specs: list[ThemeSpec]) -> str:
    lines = [
        "---",
        'name: "reference-navigation"',
        'description: "Use when a request broadly references the C++ Core Guidelines or needs routing to the right local section or theme."',
        "---",
        "",
        "# C++ Core Guidelines Reference Navigation",
        "",
        "Use this skill as the router for broad questions about the local C++ Core Guidelines snapshot.",
        "",
        "Read these references in order:",
        "",
        "- `../../references/index.md`",
        "- `../../references/rules-index.md` when the user names rule codes",
        "- `../../references/themes/<theme>.md` for cross-cutting questions",
        "- `../../references/sections/<section>.md` for authoritative section text",
        "",
        "Stay source-strict: answer only from the local snapshot and its generated local references.",
        "",
        "Available theme references:",
        "",
    ]
    for theme in theme_specs:
        lines.append(f"- `../../references/themes/{theme.slug}.md`")
    return "\n".join(lines) + "\n"


def render_section_lookup_skill() -> str:
    return """---
name: "section-lookup"
description: "Use when the user wants help finding the right C++ Core Guidelines section or support appendix before answering."
---

# C++ Core Guidelines Section Lookup

Use this skill to route a question to the right section family in the local snapshot.

Read these references in order:

- `../../references/index.md`
- `../../references/metadata/library.json`
- `../../references/sections/<section>.md` once the target section is clear

Stay source-strict: use the local snapshot metadata and section extracts only.
"""


def render_rule_lookup_skill() -> str:
    return """---
name: "rule-lookup"
description: "Use when the user refers to specific C++ Core Guidelines rule codes or needs rule-family navigation."
---

# C++ Core Guidelines Rule Lookup

Use this skill for rule-code queries such as `I.1`, `R.20`, `CP.2`, or `Per.3`.

Read these references in order:

- `../../references/rules-index.md`
- `../../references/sections/<section>.md` for the authoritative local extract
- `../../references/index.md` only if you need to reroute to another section family

Stay source-strict: answer only from the local snapshot and the generated local references.
"""


def render_support_navigation_skill() -> str:
    return """---
name: "support-sections-navigation"
description: "Use when the question is about support sections such as Profiles, GSL, FAQ, appendices, glossary, or tooling guidance."
---

# C++ Core Guidelines Support Sections Navigation

Use this skill for requests that are best answered from support sections rather than the core rule families.

Read these references in order:

- `../../references/index.md`
- `../../references/sections/pro-profiles.md`
- `../../references/sections/gsl-guidelines-support-library.md`
- `../../references/sections/faq-answers-to-frequently-asked-questions.md`
- `../../references/sections/appendix-b-modernizing-code.md`
- `../../references/sections/appendix-d-supporting-tools.md`
- `../../references/sections/glossary.md`

Use other support section references from `../../references/sections/` if the request points to architecture, references, or back matter.
"""


def render_section_skill(
    *,
    section: SectionSpec,
    summary: str,
    related_themes: list[ThemeSpec],
    mode: str,
) -> str:
    skill_name = f"{section.skill_slug}-{mode}"
    mode_title = "Reviewer" if mode == "reviewer" else "Implementer"
    mode_phrase = (
        "review requests that should stay grounded in this exact section"
        if mode == "reviewer"
        else "implementation, refactoring, or migration requests that should stay grounded in this exact section"
    )
    lines = [
        "---",
        f'name: "{skill_name}"',
        (
            f'description: "Use when the user wants {mode.lower()} guidance grounded in {section.display_title} '
            'from the local C++ Core Guidelines snapshot."'
        ),
        "---",
        "",
        f"# {section.display_title} {mode_title}",
        "",
        f"Use this skill for {mode_phrase} of the local C++ Core Guidelines snapshot.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/sections/{section.slug}.md`",
    ]
    for theme in related_themes[:3]:
        lines.append(f"- `../../references/themes/{theme.slug}.md`")
    lines.extend(
        [
            "- `../../references/index.md` only if the request broadens beyond this section",
            "",
            "Stay source-strict: answer only from the local snapshot and its generated local references.",
            "",
            f"Section scope: {summary or 'No summary extracted.'}",
        ]
    )
    return "\n".join(lines) + "\n"


def render_theme_skill(theme: ThemeSpec, mode: str) -> str:
    skill_name = f"theme-{theme.skill_slug}-{mode}"
    mode_title = "Reviewer" if mode == "reviewer" else "Implementer"
    mode_phrase = "review work" if mode == "reviewer" else "implementation or refactoring work"
    lines = [
        "---",
        f'name: "{skill_name}"',
        f'description: "Use when the user wants {mode.lower()} guidance across the {theme.title.lower()} theme in the local C++ Core Guidelines snapshot."',
        "---",
        "",
        f"# Theme: {theme.title} {mode_title}",
        "",
        f"Use this skill for {mode_phrase} that spans several sections in the local C++ Core Guidelines snapshot.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/themes/{theme.slug}.md`",
        "- the linked section references under `../../references/sections/`",
        "- `../../references/index.md` only if you need to reroute to a different theme",
        "",
        "Stay source-strict: answer only from the local snapshot and its generated local references.",
        "",
        f"Theme scope: {theme.summary}",
    ]
    return "\n".join(lines) + "\n"


def generate(source_html: Path, source_assets: Path) -> None:
    if not source_html.exists():
        raise SystemExit(f"Source HTML not found: {source_html}")

    raw_html = source_html.read_text(encoding="utf-8")
    soup = BeautifulSoup(raw_html, "lxml")
    content = soup.find("div", class_="content container")
    if content is None:
        raise SystemExit("Could not find the main content container in the saved HTML snapshot.")

    if REFERENCES_ROOT.exists():
        shutil.rmtree(REFERENCES_ROOT)
    if SKILLS_ROOT.exists():
        shutil.rmtree(SKILLS_ROOT)

    SECTIONS_ROOT.mkdir(parents=True, exist_ok=True)
    THEMES_ROOT.mkdir(parents=True, exist_ok=True)
    METADATA_ROOT.mkdir(parents=True, exist_ok=True)
    SKILLS_ROOT.mkdir(parents=True, exist_ok=True)

    source_sha256 = sha256_file(source_html)
    saved_from_url = extract_saved_from_url(raw_html)
    source_mtime = datetime.fromtimestamp(source_html.stat().st_mtime).isoformat()

    children = collect_top_level_tags(content)
    ranges = build_section_ranges(children)

    visible_doc_date = ""
    front_matter_nodes = ranges["front-matter"]
    for node in front_matter_nodes[1:]:
        if node.name != "p":
            continue
        text = normalize_text(node.get_text(" ", strip=True))
        if re.fullmatch(r"[A-Z][a-z]{2} \d{1,2}, \d{4}", text):
            visible_doc_date = text
            break

    all_rule_entries: list[dict[str, str]] = []
    section_docs: list[tuple[SectionSpec, str]] = []
    section_metadata: list[dict[str, object]] = []

    for section in SECTION_SPECS:
        block_nodes = ranges[section.key]
        body_nodes = block_nodes[1:]
        body_parts = [render_block(node) for node in body_nodes]
        body_markdown = collapse_blank_lines("\n\n".join(part for part in body_parts if part))
        summary = extract_summary(body_nodes)
        rule_entries = extract_rule_entries(section, body_nodes)
        all_rule_entries.extend(rule_entries)
        theme_refs = THEMES_BY_SECTION[section.key]

        section_doc = render_section_document(
            section=section,
            summary=summary,
            rule_entries=rule_entries,
            theme_refs=theme_refs,
            body_markdown=body_markdown,
            source_html=source_html,
        )
        section_docs.append((section, section_doc))
        write_text(SECTIONS_ROOT / f"{section.slug}.md", section_doc)

        section_metadata.append(
            {
                "key": section.key,
                "code": section.code,
                "slug": section.slug,
                "display_title": section.display_title,
                "kind": section.kind,
                "anchor_id": section.anchor_id,
                "summary": summary,
                "rule_count": len(rule_entries),
                "reference_path": f"sections/{section.slug}.md",
                "reviewer_skill_path": f"../skills/{section.skill_slug}-reviewer/SKILL.md",
                "implementer_skill_path": f"../skills/{section.skill_slug}-implementer/SKILL.md",
                "theme_slugs": [theme.slug for theme in theme_refs],
            }
        )

        write_text(SKILLS_ROOT / f"{section.skill_slug}-reviewer" / "SKILL.md", render_section_skill(section=section, summary=summary, related_themes=theme_refs, mode="reviewer"))
        write_text(SKILLS_ROOT / f"{section.skill_slug}-implementer" / "SKILL.md", render_section_skill(section=section, summary=summary, related_themes=theme_refs, mode="implementer"))

    theme_metadata: list[dict[str, object]] = []
    for theme in THEME_SPECS:
        mapped_sections = [next(item for item in section_metadata if item["key"] == key) for key in theme.section_keys]
        theme_doc = render_theme_document(theme=theme, sections=mapped_sections, source_html=source_html)
        write_text(THEMES_ROOT / f"{theme.slug}.md", theme_doc)

        theme_metadata.append(
            {
                "slug": theme.slug,
                "title": theme.title,
                "summary": theme.summary,
                "keywords": list(theme.keywords),
                "section_keys": list(theme.section_keys),
                "reference_path": f"themes/{theme.slug}.md",
                "reviewer_skill_path": f"../skills/theme-{theme.skill_slug}-reviewer/SKILL.md",
                "implementer_skill_path": f"../skills/theme-{theme.skill_slug}-implementer/SKILL.md",
            }
        )

        write_text(SKILLS_ROOT / f"theme-{theme.skill_slug}-reviewer" / "SKILL.md", render_theme_skill(theme, "reviewer"))
        write_text(SKILLS_ROOT / f"theme-{theme.skill_slug}-implementer" / "SKILL.md", render_theme_skill(theme, "implementer"))

    write_text(SKILLS_ROOT / "reference-navigation" / "SKILL.md", render_navigation_skill(THEME_SPECS))
    write_text(SKILLS_ROOT / "section-lookup" / "SKILL.md", render_section_lookup_skill())
    write_text(SKILLS_ROOT / "rule-lookup" / "SKILL.md", render_rule_lookup_skill())
    write_text(SKILLS_ROOT / "support-sections-navigation" / "SKILL.md", render_support_navigation_skill())

    write_text(
        REFERENCES_ROOT / "rules-index.md",
        render_rules_index(source_html=source_html, rule_entries=all_rule_entries),
    )
    write_text(
        REFERENCES_ROOT / "index.md",
        render_index_document(
            source_html=source_html,
            source_sha256=source_sha256,
            saved_from_url=saved_from_url,
            source_assets=source_assets,
            visible_doc_date=visible_doc_date or source_mtime,
            sections=section_metadata,
            themes=theme_metadata,
        ),
    )
    write_text(
        REFERENCES_ROOT / "full-guidelines.md",
        render_full_guidelines(
            source_html=source_html,
            source_sha256=source_sha256,
            saved_from_url=saved_from_url,
            section_documents=section_docs,
        ),
    )

    metadata = {
        "name": "cpp-core-guidelines",
        "title": "C++ Core Guidelines",
        "source_html": str(source_html),
        "source_html_sha256": source_sha256,
        "source_assets_dir": str(source_assets),
        "saved_from_url": saved_from_url,
        "source_document_date": visible_doc_date,
        "source_snapshot_mtime": source_mtime,
        "build_script": str(PLUGIN_ROOT / "scripts" / "build_library.py"),
        "section_count": len(section_metadata),
        "theme_count": len(theme_metadata),
        "skill_count": 4 + (len(section_metadata) * 2) + (len(theme_metadata) * 2),
        "sections": section_metadata,
        "themes": theme_metadata,
        "rules": all_rule_entries,
    }
    write_text(METADATA_ROOT / "library.json", json.dumps(metadata, indent=2, ensure_ascii=False) + "\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the local C++ Core Guidelines plugin references and skills.")
    parser.add_argument(
        "--source-html",
        type=Path,
        default=DEFAULT_SOURCE_HTML,
        help="Path to the saved C++ Core Guidelines HTML snapshot.",
    )
    parser.add_argument(
        "--source-assets",
        type=Path,
        default=DEFAULT_SOURCE_ASSETS,
        help="Path to the companion assets directory for the saved HTML snapshot.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    generate(args.source_html.resolve(), args.source_assets.resolve())


if __name__ == "__main__":
    main()
