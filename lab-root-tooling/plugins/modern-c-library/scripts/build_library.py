#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = REPO_ROOT / "modernC.pdf"
REFERENCES_ROOT = PLUGIN_ROOT / "references"
SECTIONS_ROOT = REFERENCES_ROOT / "sections"
THEMES_ROOT = REFERENCES_ROOT / "themes"
METADATA_ROOT = REFERENCES_ROOT / "metadata"
SKILLS_ROOT = PLUGIN_ROOT / "skills"
TOTAL_PDF_PAGES = 438


@dataclass(frozen=True)
class Section:
    key: str
    slug: str
    display_title: str
    short_title: str
    kind: str
    pdf_start: int
    toc_start: int | None
    summary: str
    pdf_end: int | None = None


@dataclass(frozen=True)
class Theme:
    slug: str
    title: str
    summary: str
    section_keys: tuple[str, ...]
    keywords: tuple[str, ...]


SECTIONS = [
    Section(
        key="front-matter",
        slug="front-matter",
        display_title="Front Matter",
        short_title="Front Matter",
        kind="front-matter",
        pdf_start=1,
        toc_start=None,
        summary="book context, requirements, organization, and author background",
    ),
    Section(
        key="chapter-01",
        slug="chapter-01-getting-started",
        display_title="Chapter 1. Getting started",
        short_title="Getting started",
        kind="chapter",
        pdf_start=14,
        toc_start=2,
        summary="imperative programming, compiling, and running basic C programs",
    ),
    Section(
        key="chapter-02",
        slug="chapter-02-the-principal-structure-of-a-program",
        display_title="Chapter 2. The principal structure of a program",
        short_title="The principal structure of a program",
        kind="chapter",
        pdf_start=21,
        toc_start=9,
        summary="grammar, declarations, definitions, and statements",
    ),
    Section(
        key="chapter-03",
        slug="chapter-03-everything-is-about-control",
        display_title="Chapter 3. Everything is about control",
        short_title="Everything is about control",
        kind="chapter",
        pdf_start=35,
        toc_start=23,
        summary="conditional execution, loops, and multiple selection",
    ),
    Section(
        key="chapter-04",
        slug="chapter-04-expressing-computations",
        display_title="Chapter 4. Expressing computations",
        short_title="Expressing computations",
        kind="chapter",
        pdf_start=46,
        toc_start=34,
        summary="operands, operators, arithmetic, Boolean context, and evaluation order",
    ),
    Section(
        key="chapter-05",
        slug="chapter-05-basic-values-and-data",
        display_title="Chapter 5. Basic values and data",
        short_title="Basic values and data",
        kind="chapter",
        pdf_start=56,
        toc_start=44,
        summary="basic types, values, conversions, initializers, and constants",
    ),
    Section(
        key="chapter-06",
        slug="chapter-06-derived-data-types",
        display_title="Chapter 6. Derived data types",
        short_title="Derived data types",
        kind="chapter",
        pdf_start=89,
        toc_start=77,
        summary="arrays, opaque pointers, structures, and type aliases",
    ),
    Section(
        key="chapter-07",
        slug="chapter-07-functions",
        display_title="Chapter 7. Functions",
        short_title="Functions",
        kind="chapter",
        pdf_start=107,
        toc_start=95,
        summary="simple functions, main, and recursion",
    ),
    Section(
        key="chapter-08",
        slug="chapter-08-c-library-functions",
        display_title="Chapter 8. C library functions",
        short_title="C library functions",
        kind="chapter",
        pdf_start=118,
        toc_start=106,
        summary="integer arithmetic, numerics, IO, strings, time, and runtime support",
    ),
    Section(
        key="chapter-09",
        slug="chapter-09-style",
        display_title="Chapter 9. Style",
        short_title="Style",
        kind="chapter",
        pdf_start=152,
        toc_start=140,
        summary="formatting, naming, and writing style in C code",
    ),
    Section(
        key="chapter-10",
        slug="chapter-10-organization-and-documentation",
        display_title="Chapter 10. Organization and documentation",
        short_title="Organization and documentation",
        kind="chapter",
        pdf_start=161,
        toc_start=149,
        summary="interfaces, implementation structure, and documentation practice",
    ),
    Section(
        key="chapter-11",
        slug="chapter-11-pointers",
        display_title="Chapter 11. Pointers",
        short_title="Pointers",
        kind="chapter",
        pdf_start=175,
        toc_start=163,
        summary="pointer operations, structures, arrays, and function pointers",
    ),
    Section(
        key="chapter-12",
        slug="chapter-12-the-c-memory-model",
        display_title="Chapter 12. The C memory model",
        short_title="The C memory model",
        kind="chapter",
        pdf_start=195,
        toc_start=183,
        summary="memory, unions, effective types, conversions, and alignment",
    ),
    Section(
        key="chapter-13",
        slug="chapter-13-storage",
        display_title="Chapter 13. Storage",
        short_title="Storage",
        kind="chapter",
        pdf_start=206,
        toc_start=194,
        summary="malloc, lifetime, visibility, initialization, and machine models",
    ),
    Section(
        key="chapter-14",
        slug="chapter-14-more-involved-processing-and-io",
        display_title="Chapter 14. More involved processing and IO",
        short_title="More involved processing and IO",
        kind="chapter",
        pdf_start=232,
        toc_start=220,
        summary="text processing, formatted input, character sets, UTF, and binary streams",
    ),
    Section(
        key="chapter-15",
        slug="chapter-15-program-failure",
        display_title="Chapter 15. Program failure",
        short_title="Program failure",
        kind="chapter",
        pdf_start=256,
        toc_start=244,
        summary="wrongdoings, degraded state, incidents, cleanup, and failure handling",
    ),
    Section(
        key="chapter-16",
        slug="chapter-16-performance",
        display_title="Chapter 16. Performance",
        short_title="Performance",
        kind="chapter",
        pdf_start=276,
        toc_start=264,
        summary="inline functions, restrict, attributes, and measurement",
    ),
    Section(
        key="chapter-17",
        slug="chapter-17-function-like-macros",
        display_title="Chapter 17. Function-like macros",
        short_title="Function-like macros",
        kind="chapter",
        pdf_start=296,
        toc_start=284,
        summary="macro mechanics, argument checking, context access, and defaults",
    ),
    Section(
        key="chapter-18",
        slug="chapter-18-type-generic-programming",
        display_title="Chapter 18. Type-generic programming",
        short_title="Type-generic programming",
        kind="chapter",
        pdf_start=317,
        toc_start=305,
        summary="generic selection, type inference, and anonymous functions",
    ),
    Section(
        key="chapter-19",
        slug="chapter-19-variations-in-control-flow",
        display_title="Chapter 19. Variations in control flow",
        short_title="Variations in control flow",
        kind="chapter",
        pdf_start=339,
        toc_start=327,
        summary="sequencing, jumps, signals, and advanced control flow",
    ),
    Section(
        key="chapter-20",
        slug="chapter-20-threads",
        display_title="Chapter 20. Threads",
        short_title="Threads",
        kind="chapter",
        pdf_start=362,
        toc_start=350,
        summary="interthread control, critical sections, and thread management",
    ),
    Section(
        key="chapter-21",
        slug="chapter-21-atomic-access-and-memory-consistency",
        display_title="Chapter 21. Atomic access and memory consistency",
        short_title="Atomic access and memory consistency",
        kind="chapter",
        pdf_start=382,
        toc_start=370,
        summary="happened-before, synchronization, and consistency models",
    ),
    Section(
        key="appendix-a",
        slug="appendix-a-transitional-code",
        display_title="Appendix A. Transitional code",
        short_title="Transitional code",
        kind="appendix",
        pdf_start=394,
        toc_start=382,
        summary="transition support code for missing C23 features",
    ),
    Section(
        key="appendix-b",
        slug="appendix-b-c-compilers",
        display_title="Appendix B. C Compilers",
        short_title="C Compilers",
        kind="appendix",
        pdf_start=397,
        toc_start=385,
        summary="compiler support, attributes, missing features, and portability notes",
    ),
    Section(
        key="appendix-c",
        slug="appendix-c-c-libraries",
        display_title="Appendix C. C Libraries",
        short_title="C Libraries",
        kind="appendix",
        pdf_start=399,
        toc_start=387,
        summary="library support, UTF-8, bit utilities, checked arithmetic, and math",
    ),
    Section(
        key="takeaways",
        slug="takeaways",
        display_title="Takeaways",
        short_title="Takeaways",
        kind="takeaways",
        pdf_start=401,
        toc_start=389,
        summary="all book takeaways collected into one cheat-sheet style appendix",
    ),
    Section(
        key="bibliography",
        slug="bibliography",
        display_title="Bibliography",
        short_title="Bibliography",
        kind="bibliography",
        pdf_start=416,
        toc_start=404,
        summary="book bibliography and cited references",
    ),
    Section(
        key="index",
        slug="index",
        display_title="Index",
        short_title="Index",
        kind="index",
        pdf_start=419,
        toc_start=407,
        summary="back-of-book index for searching topics and terms",
    ),
]


THEMES = [
    Theme(
        slug="basics-and-compilation",
        title="Basics and compilation",
        summary="entry-level material on book orientation, getting started, grammar, and compiling C programs",
        section_keys=("front-matter", "chapter-01", "chapter-02"),
        keywords=("getting started", "compiling", "running", "grammar", "declarations"),
    ),
    Theme(
        slug="control-flow-and-computation",
        title="Control flow and computation",
        summary="control structures, operators, arithmetic, Boolean context, and evaluation",
        section_keys=("chapter-03", "chapter-04"),
        keywords=("control flow", "conditionals", "loops", "operators", "evaluation order"),
    ),
    Theme(
        slug="values-types-and-data-structures",
        title="Values, types, and data structures",
        summary="basic values, conversions, arrays, structures, and derived data types",
        section_keys=("chapter-05", "chapter-06"),
        keywords=("types", "values", "arrays", "structures", "initializers"),
    ),
    Theme(
        slug="functions-libraries-and-program-organization",
        title="Functions, libraries, and program organization",
        summary="functions, standard library usage, style, interfaces, and implementation structure",
        section_keys=("chapter-07", "chapter-08", "chapter-09", "chapter-10"),
        keywords=("functions", "standard library", "style", "organization", "documentation"),
    ),
    Theme(
        slug="pointers-memory-and-storage",
        title="Pointers, memory, and storage",
        summary="pointer semantics, memory model rules, storage duration, and allocation",
        section_keys=("chapter-11", "chapter-12", "chapter-13"),
        keywords=("pointers", "memory model", "storage", "malloc", "alignment"),
    ),
    Theme(
        slug="text-io-and-failure-handling",
        title="Text, IO, and failure handling",
        summary="text processing, IO, character encodings, binary streams, and failure cleanup",
        section_keys=("chapter-14", "chapter-15"),
        keywords=("IO", "text processing", "UTF", "errors", "cleanup"),
    ),
    Theme(
        slug="performance-macros-and-generic-programming",
        title="Performance, macros, and generic programming",
        summary="performance-oriented features, macro techniques, and type-generic programming",
        section_keys=("chapter-16", "chapter-17", "chapter-18"),
        keywords=("performance", "restrict", "macros", "generic selection", "type inference"),
    ),
    Theme(
        slug="advanced-control-flow-and-signals",
        title="Advanced control flow and signals",
        summary="advanced sequencing, jumps, functions as control transfers, and signal handlers",
        section_keys=("chapter-19",),
        keywords=("control flow", "jumps", "longjmp", "signals", "sequencing"),
    ),
    Theme(
        slug="threads-and-atomics",
        title="Threads and atomics",
        summary="threads, synchronization, race-free setup, atomics, and consistency models",
        section_keys=("chapter-20", "chapter-21"),
        keywords=("threads", "atomics", "synchronization", "memory consistency", "happened-before"),
    ),
    Theme(
        slug="transition-annexes-and-back-matter",
        title="Transition annexes and back matter",
        summary="technical annexes, collected takeaways, bibliography, and the final index",
        section_keys=("appendix-a", "appendix-b", "appendix-c", "takeaways", "bibliography", "index"),
        keywords=("appendix", "takeaways", "bibliography", "index", "portability"),
    ),
]


SECTION_SKILL_NAMES = {
    "front-matter": "front-matter",
    "chapter-01": "ch01-getting-started",
    "chapter-02": "ch02-program-structure",
    "chapter-03": "ch03-control-flow",
    "chapter-04": "ch04-computations",
    "chapter-05": "ch05-values-and-data",
    "chapter-06": "ch06-derived-types",
    "chapter-07": "ch07-functions",
    "chapter-08": "ch08-library-functions",
    "chapter-09": "ch09-style",
    "chapter-10": "ch10-org-and-docs",
    "chapter-11": "ch11-pointers",
    "chapter-12": "ch12-memory-model",
    "chapter-13": "ch13-storage",
    "chapter-14": "ch14-processing-and-io",
    "chapter-15": "ch15-program-failure",
    "chapter-16": "ch16-performance",
    "chapter-17": "ch17-function-macros",
    "chapter-18": "ch18-generic-programming",
    "chapter-19": "ch19-control-flow-variants",
    "chapter-20": "ch20-threads",
    "chapter-21": "ch21-atomics-consistency",
    "appendix-a": "appendix-a-transitional-code",
    "appendix-b": "appendix-b-c-compilers",
    "appendix-c": "appendix-c-c-libraries",
    "takeaways": "takeaways",
    "bibliography": "bibliography",
    "index": "index",
}


THEME_SKILL_NAMES = {
    "basics-and-compilation": "theme-basics-compilation",
    "control-flow-and-computation": "theme-control-flow-computation",
    "values-types-and-data-structures": "theme-values-types-data",
    "functions-libraries-and-program-organization": "theme-functions-libraries-org",
    "pointers-memory-and-storage": "theme-pointers-memory-storage",
    "text-io-and-failure-handling": "theme-text-io-failure",
    "performance-macros-and-generic-programming": "theme-performance-macros-generics",
    "advanced-control-flow-and-signals": "theme-control-and-signals",
    "threads-and-atomics": "theme-threads-atomics",
    "transition-annexes-and-back-matter": "theme-annexes-back-matter",
}


def yaml_scalar(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return json.dumps(value, ensure_ascii=False)


def render_frontmatter(data: dict[str, object]) -> str:
    lines = ["---"]
    for key, value in data.items():
        if isinstance(value, (list, tuple)):
            lines.append(f"{key}:")
            for item in value:
                lines.append(f"  - {yaml_scalar(item)}")
        else:
            lines.append(f"{key}: {yaml_scalar(value)}")
    lines.append("---")
    return "\n".join(lines)


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def normalize_page_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.rstrip() for line in text.split("\n")]
    while lines and lines[0] == "":
        lines.pop(0)
    while lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def pdf_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_pages(path: Path) -> dict[int, str]:
    result = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    raw_pages = result.stdout.split("\x0c")
    if raw_pages and raw_pages[-1].strip() == "":
        raw_pages.pop()
    if len(raw_pages) != TOTAL_PDF_PAGES:
        raise RuntimeError(
            f"Expected {TOTAL_PDF_PAGES} pages from pdftotext, got {len(raw_pages)}."
        )
    return {
        index + 1: normalize_page_text(page_text)
        for index, page_text in enumerate(raw_pages)
    }


def with_section_ranges() -> list[Section]:
    built: list[Section] = []
    for index, section in enumerate(SECTIONS):
        if index + 1 < len(SECTIONS):
            pdf_end = SECTIONS[index + 1].pdf_start - 1
        else:
            pdf_end = TOTAL_PDF_PAGES
        built.append(replace(section, pdf_end=pdf_end))
    return built


def section_frontmatter(
    section: Section,
    source_hash: str,
) -> str:
    return render_frontmatter(
        {
            "title": section.display_title,
            "slug": section.slug,
            "kind": section.kind,
            "pdf_page_start": section.pdf_start,
            "pdf_page_end": section.pdf_end,
            "toc_page_start": section.toc_start,
            "source_pdf": str(PDF_PATH),
            "source_pdf_sha256": source_hash,
            "build_script": str(Path(__file__).resolve()),
        }
    )


def section_body(section: Section, pages: dict[int, str]) -> str:
    lines = [
        section_frontmatter(section, SOURCE_HASH),
        "",
        f"# {section.display_title}",
        "",
        f"PDF page range: {section.pdf_start}-{section.pdf_end}.",
    ]
    if section.toc_start is not None:
        lines.append(f"Table-of-contents page start: {section.toc_start}.")
    lines.extend(
        [
            "",
            f"Scope: {section.summary}.",
            "",
        ]
    )
    for page_number in range(section.pdf_start, (section.pdf_end or section.pdf_start) + 1):
        lines.extend(
            [
                f"## PDF Page {page_number}",
                "",
                pages[page_number],
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def full_book_body(sections: list[Section], pages: dict[int, str]) -> str:
    lines = [
        render_frontmatter(
            {
                "title": "Modern C (Full Extract)",
                "slug": "full-book",
                "kind": "full-book",
                "pdf_page_start": 1,
                "pdf_page_end": TOTAL_PDF_PAGES,
                "source_pdf": str(PDF_PATH),
                "source_pdf_sha256": SOURCE_HASH,
                "build_script": str(Path(__file__).resolve()),
            }
        ),
        "",
        "# Modern C (Full Extract)",
        "",
        f"Complete Markdown extraction of all {TOTAL_PDF_PAGES} PDF pages from `{PDF_PATH.name}`.",
        "",
    ]
    for section in sections:
        lines.extend(
            [
                f"## {section.display_title}",
                "",
                f"PDF page range: {section.pdf_start}-{section.pdf_end}.",
                "",
            ]
        )
        for page_number in range(section.pdf_start, (section.pdf_end or section.pdf_start) + 1):
            lines.extend(
                [
                    f"### PDF Page {page_number}",
                    "",
                    pages[page_number],
                    "",
                ]
            )
    return "\n".join(lines).rstrip() + "\n"


def theme_frontmatter(theme: Theme) -> str:
    return render_frontmatter(
        {
            "title": theme.title,
            "slug": theme.slug,
            "kind": "theme",
            "source_pdf": str(PDF_PATH),
            "source_pdf_sha256": SOURCE_HASH,
            "build_script": str(Path(__file__).resolve()),
            "keywords": list(theme.keywords),
            "section_keys": list(theme.section_keys),
        }
    )


def theme_body(theme: Theme, section_lookup: dict[str, Section]) -> str:
    lines = [
        theme_frontmatter(theme),
        "",
        f"# Theme: {theme.title}",
        "",
        theme.summary[0].upper() + theme.summary[1:] + ".",
        "",
        "## Covered Sections",
        "",
    ]
    for section_key in theme.section_keys:
        section = section_lookup[section_key]
        lines.append(
            f"- [{section.display_title}](../sections/{section.slug}.md) "
            f"(PDF {section.pdf_start}-{section.pdf_end})"
        )
    lines.extend(["", "## Keywords", ""])
    for keyword in theme.keywords:
        lines.append(f"- {keyword}")
    lines.extend(
        [
            "",
            "## Usage",
            "",
            "Load this theme first for broad cross-chapter questions. "
            "For authoritative book text, continue into the linked section reference that matches the exact topic.",
            "",
        ]
    )
    return "\n".join(lines)


def build_index(sections: list[Section], themes: list[Theme]) -> str:
    lines = [
        render_frontmatter(
            {
                "title": "Modern C Library Index",
                "slug": "library-index",
                "kind": "index",
                "source_pdf": str(PDF_PATH),
                "source_pdf_sha256": SOURCE_HASH,
                "build_script": str(Path(__file__).resolve()),
            }
        ),
        "",
        "# Modern C Library Index",
        "",
        f"Source PDF: `{PDF_PATH}`",
        "",
        f"Source SHA256: `{SOURCE_HASH}`",
        "",
        "## Full Extract",
        "",
        "- [Modern C (Full Extract)](full-book.md)",
        "",
        "## Section References",
        "",
    ]
    for section in sections:
        lines.append(
            f"- [{section.display_title}](sections/{section.slug}.md): "
            f"PDF {section.pdf_start}-{section.pdf_end}"
        )
    lines.extend(["", "## Theme References", ""])
    for theme in themes:
        lines.append(f"- [{theme.title}](themes/{theme.slug}.md)")
    lines.extend(
        [
            "",
            "## Skill Roots",
            "",
            "- `../skills/reference-navigation`",
            "- `../skills/ch*`, `../skills/appendix-*`, and `../skills/theme-*`",
            "",
        ]
    )
    return "\n".join(lines)


def skill_frontmatter(name: str, description: str) -> str:
    return render_frontmatter({"name": name, "description": description})


def section_skill_name(section: Section) -> str:
    return SECTION_SKILL_NAMES[section.key]


def section_skill_description(section: Section) -> str:
    if section.kind == "front-matter":
        return (
            "Use when the user wants the Modern C preface material, book organization, "
            "requirements, or author/background context."
        )
    if section.kind == "takeaways":
        return "Use when the user wants the collected Modern C takeaways or a cheat-sheet style recap."
    if section.kind == "bibliography":
        return "Use when the user wants the Modern C bibliography or cited references."
    if section.kind == "index":
        return "Use when the user wants the Modern C back-of-book index or topic lookup help."
    return (
        f"Use when the user explicitly wants {section.display_title} from Modern C or a narrow answer "
        "grounded in that section of the book."
    )


def theme_skill_name(theme: Theme) -> str:
    return THEME_SKILL_NAMES[theme.slug]


def build_navigation_skill(themes: list[Theme]) -> str:
    lines = [
        skill_frontmatter(
            "reference-navigation",
            "Use when a request broadly references Modern C, needs routing to the right chapter or theme, or needs navigation across the extracted book.",
        ),
        "",
        "# Modern C Reference Navigation",
        "",
        "Use this skill as the router for broad questions about the extracted Modern C book.",
        "",
        "Read these references in order:",
        "",
        "- `../../references/index.md`",
        "- `../../references/themes/<theme>.md` for broad topic groupings",
        "- `../../references/sections/<section>.md` for authoritative chapter text",
        "",
        "Prefer the exact section reference once the request narrows to one chapter or appendix.",
        "",
        "Available theme references:",
        "",
    ]
    for theme in themes:
        lines.append(f"- `../../references/themes/{theme.slug}.md`")
    lines.append("")
    return "\n".join(lines)


def build_section_skill(section: Section, themes: list[Theme]) -> str:
    related_themes = [theme for theme in themes if section.key in theme.section_keys]
    lines = [
        skill_frontmatter(section_skill_name(section), section_skill_description(section)),
        "",
        f"# {section.display_title}",
        "",
        "Use this skill for requests that should stay grounded in this exact extracted section.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/sections/{section.slug}.md`",
    ]
    for theme in related_themes:
        lines.append(f"- `../../references/themes/{theme.slug}.md` if the request broadens")
    lines.extend(
        [
            "- `../../references/index.md` only if you need to route elsewhere in the book",
            "",
            f"Section scope: {section.summary}.",
            "",
        ]
    )
    return "\n".join(lines)


def build_theme_skill(theme: Theme, section_lookup: dict[str, Section]) -> str:
    lines = [
        skill_frontmatter(
            theme_skill_name(theme),
            f"Use when the user wants a cross-chapter Modern C answer about {theme.title.lower()}.",
        ),
        "",
        f"# Theme: {theme.title}",
        "",
        "Use this skill for requests that span several related sections of the extracted book.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/themes/{theme.slug}.md`",
        "- the linked section references under `../../references/sections/`",
        "- `../../references/index.md` only if you need to switch themes",
        "",
        "This theme maps:",
        "",
    ]
    for section_key in theme.section_keys:
        section = section_lookup[section_key]
        lines.append(f"- `{section.display_title}`")
    lines.append("")
    return "\n".join(lines)


def build_metadata(sections: list[Section], themes: list[Theme]) -> dict[str, object]:
    return {
        "source_pdf": str(PDF_PATH),
        "source_pdf_sha256": SOURCE_HASH,
        "build_script": str(Path(__file__).resolve()),
        "section_count": len(sections),
        "theme_count": len(themes),
        "sections": [
            {
                "key": section.key,
                "slug": section.slug,
                "display_title": section.display_title,
                "kind": section.kind,
                "pdf_page_start": section.pdf_start,
                "pdf_page_end": section.pdf_end,
                "toc_page_start": section.toc_start,
                "summary": section.summary,
                "reference_path": f"sections/{section.slug}.md",
                "skill_path": f"../skills/{section_skill_name(section)}/SKILL.md",
            }
            for section in sections
        ],
        "themes": [
            {
                "slug": theme.slug,
                "title": theme.title,
                "summary": theme.summary,
                "keywords": list(theme.keywords),
                "reference_path": f"themes/{theme.slug}.md",
                "skill_path": f"../skills/{theme_skill_name(theme)}/SKILL.md",
                "section_keys": list(theme.section_keys),
            }
            for theme in themes
        ],
    }


def rebuild_tree(root: Path) -> None:
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True, exist_ok=True)


def ensure_prereqs() -> None:
    if not PDF_PATH.exists():
        raise FileNotFoundError(f"Missing source PDF: {PDF_PATH}")
    try:
        subprocess.run(
            ["pdftotext", "-v"],
            check=False,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except FileNotFoundError as exc:
        raise RuntimeError("pdftotext is required to build this plugin.") from exc


def main() -> int:
    ensure_prereqs()
    pages = extract_pages(PDF_PATH)
    sections = with_section_ranges()
    section_lookup = {section.key: section for section in sections}

    rebuild_tree(REFERENCES_ROOT)
    rebuild_tree(SKILLS_ROOT)

    write_text(REFERENCES_ROOT / "full-book.md", full_book_body(sections, pages))
    write_text(REFERENCES_ROOT / "index.md", build_index(sections, THEMES))

    for section in sections:
        write_text(SECTIONS_ROOT / f"{section.slug}.md", section_body(section, pages))

    for theme in THEMES:
        write_text(THEMES_ROOT / f"{theme.slug}.md", theme_body(theme, section_lookup))

    write_text(
        METADATA_ROOT / "library.json",
        json.dumps(build_metadata(sections, THEMES), indent=2) + "\n",
    )

    write_text(
        SKILLS_ROOT / "reference-navigation" / "SKILL.md",
        build_navigation_skill(THEMES),
    )
    for section in sections:
        write_text(
            SKILLS_ROOT / section_skill_name(section) / "SKILL.md",
            build_section_skill(section, THEMES),
        )
    for theme in THEMES:
        write_text(
            SKILLS_ROOT / theme_skill_name(theme) / "SKILL.md",
            build_theme_skill(theme, section_lookup),
        )

    print(
        f"Built Modern C library with {len(sections)} section references, "
        f"{len(THEMES)} theme references, and {1 + len(sections) + len(THEMES)} skills."
    )
    return 0


SOURCE_HASH = pdf_sha256(PDF_PATH) if PDF_PATH.exists() else ""


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
