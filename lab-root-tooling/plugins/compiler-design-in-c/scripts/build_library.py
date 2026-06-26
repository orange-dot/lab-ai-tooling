#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
PDF_PATH = REPO_ROOT / "compilerDesignInC.pdf"
SOURCE_ROOT = REPO_ROOT / "workspace" / "research" / "CompilerDesignInC"
MODERN_C_PLUGIN = REPO_ROOT / "plugins" / "modern-c-library"
REFERENCES_ROOT = PLUGIN_ROOT / "references"
SECTIONS_ROOT = REFERENCES_ROOT / "sections"
THEMES_ROOT = REFERENCES_ROOT / "themes"
METADATA_ROOT = REFERENCES_ROOT / "metadata"
SKILLS_ROOT = PLUGIN_ROOT / "skills"

EXPECTED_PDF_SHA256 = "69a419cc3fdb5d0828e8afae6837889c42e4458e9fee9aed4ea9ad76c21c23e0"
EXPECTED_PDF_PAGES = 986
EXPECTED_SOURCE_HEAD = "2d7ed37ba8b72f0a82a58a45161319ece3d29370"
EXPECTED_SOURCE_FILE_COUNT = 200


@dataclass(frozen=True)
class Section:
    key: str
    slug: str
    title: str
    kind: str
    pdf_start: int
    pdf_end: int
    summary: str
    skill_name: str
    source_paths: tuple[str, ...] = ()
    modern_c_refs: tuple[str, ...] = ()


@dataclass(frozen=True)
class Theme:
    slug: str
    title: str
    summary: str
    section_keys: tuple[str, ...]
    keywords: tuple[str, ...]
    source_paths: tuple[str, ...] = ()
    modern_c_refs: tuple[str, ...] = ()


SECTIONS: tuple[Section, ...] = (
    Section(
        "preface",
        "preface",
        "Preface",
        "front-matter",
        13,
        18,
        "book approach, learning strategy, tooling context, and compiler-engineering intent",
        "preface",
        ("README.md",),
        (
            "references/sections/front-matter.md",
            "references/sections/chapter-10-organization-and-documentation.md",
        ),
    ),
    Section(
        "chapter-01",
        "chapter-01-basic-concepts",
        "Chapter 1. Basic Concepts",
        "chapter",
        19,
        49,
        "compiler passes, tokens, parse trees, recursive descent, and a small expression compiler",
        "ch01-basic-concepts",
        (
            "compiler/WORK/LEX.C",
            "compiler/WORK/LEX.H",
            "compiler/WORK/PLAIN.C",
            "compiler/WORK/IMPROVED.C",
            "compiler/WORK/OPTIMIZE.C",
            "compiler/WORK/MAIN.C",
        ),
        (
            "references/sections/chapter-01-getting-started.md",
            "references/sections/chapter-02-the-principal-structure-of-a-program.md",
            "references/sections/chapter-07-functions.md",
        ),
    ),
    Section(
        "chapter-02",
        "chapter-02-input-and-lexical-analysis",
        "Chapter 2. Input and Lexical Analysis",
        "chapter",
        50,
        183,
        "input systems, regular expressions, NFAs, DFAs, minimization, table compression, and Lex implementation",
        "ch02-lexical-analysis",
        (
            "compiler/SRC/COMPILER/LEX",
            "compiler/LIB/LEX.PAR",
            "compiler/INCLUDE/TOOLS/L.H",
            "compiler/WORK/EXPR.LEX",
            "compiler/WORK/POSTFIX.LEX",
        ),
        (
            "references/sections/chapter-14-more-involved-processing-and-io.md",
            "references/sections/chapter-17-function-like-macros.md",
            "references/themes/text-io-and-failure-handling.md",
        ),
    ),
    Section(
        "chapter-03",
        "chapter-03-context-free-grammars",
        "Chapter 3. Context-Free Grammars",
        "chapter",
        184,
        212,
        "context-free grammars, derivations, parse trees, ambiguity, lists, and syntax-directed translation",
        "ch03-context-free-grammars",
        (
            "compiler/WORK/EXPR.Y",
            "compiler/WORK/POSTFIX.Y",
            "compiler/WORK/UNION.Y",
        ),
        (
            "references/sections/chapter-02-the-principal-structure-of-a-program.md",
            "references/sections/chapter-06-derived-data-types.md",
        ),
    ),
    Section(
        "chapter-04",
        "chapter-04-top-down-parsing",
        "Chapter 4. Top-Down Parsing",
        "chapter",
        213,
        354,
        "push-down automata, LL(1), FIRST/FOLLOW/SELECT sets, grammar rewrites, and LLama internals",
        "ch04-top-down-parsing",
        (
            "compiler/SRC/COMPILER/PARSER/PARSER.LMA",
            "compiler/SRC/COMPILER/PARSER/LLPAR.C",
            "compiler/SRC/COMPILER/PARSER/FIRST.C",
            "compiler/SRC/COMPILER/PARSER/FOLLOW.C",
            "compiler/SRC/COMPILER/PARSER/LLSELECT.C",
            "compiler/SRC/COMPILER/PARSER/LLCODE.C",
            "compiler/LIB/LLAMA.PAR",
            "compiler/LIB/LLAMAPAR.UNX",
        ),
        (
            "references/sections/chapter-03-everything-is-about-control.md",
            "references/sections/chapter-11-pointers.md",
            "references/sections/chapter-15-program-failure.md",
        ),
    ),
    Section(
        "chapter-05",
        "chapter-05-bottom-up-parsing",
        "Chapter 5. Bottom-Up Parsing",
        "chapter",
        355,
        462,
        "LR parsing, LALR tables, value stacks, conflict handling, and Occs internals",
        "ch05-bottom-up-parsing",
        (
            "compiler/SRC/COMPILER/PARSER/YYSTATE.C",
            "compiler/SRC/COMPILER/PARSER/YYCODE.C",
            "compiler/SRC/COMPILER/PARSER/YYDRIVER.C",
            "compiler/SRC/COMPILER/PARSER/YYPATCH.C",
            "compiler/SRC/COMPILER/PARSER/ACTS.C",
            "compiler/LIB/OCCS.PAR",
            "compiler/LIB/OCCSPAR.UNX",
            "compiler/LIB/OCCS-ACT.PAR",
        ),
        (
            "references/sections/chapter-11-pointers.md",
            "references/sections/chapter-12-the-c-memory-model.md",
            "references/sections/chapter-15-program-failure.md",
        ),
    ),
    Section(
        "chapter-06",
        "chapter-06-code-generation",
        "Chapter 6. Code Generation",
        "chapter",
        463,
        674,
        "C-code intermediate language, VM model, symbol table, declarations, expressions, statements, and code emission",
        "ch06-code-generation",
        (
            "compiler/SRC/COMPILER/C",
            "compiler/INCLUDE/TOOLS/C-CODE.H",
            "compiler/INCLUDE/TOOLS/VIRTUAL.H",
        ),
        (
            "references/sections/chapter-05-basic-values-and-data.md",
            "references/sections/chapter-06-derived-data-types.md",
            "references/sections/chapter-11-pointers.md",
            "references/sections/chapter-12-the-c-memory-model.md",
            "references/sections/chapter-13-storage.md",
        ),
    ),
    Section(
        "chapter-07",
        "chapter-07-optimization-strategies",
        "Chapter 7. Optimization Strategies",
        "chapter",
        675,
        697,
        "parser, peephole, structural, lifetime, register, loop, and aliasing optimizations",
        "ch07-optimization-strategies",
        (
            "compiler/WORK/OPTIMIZE.C",
            "compiler/SRC/COMPILER/C/OP.C",
            "compiler/SRC/COMPILER/C/TEMP.C",
        ),
        (
            "references/sections/chapter-16-performance.md",
            "references/sections/chapter-12-the-c-memory-model.md",
        ),
    ),
    Section(
        "appendix-a",
        "appendix-a-support-functions",
        "Appendix A. Support Functions",
        "appendix",
        698,
        819,
        "debug macros, stacks, sets, hashing, variable arguments, printing, sorting, curses, and terminal support",
        "appendix-a-support-functions",
        (
            "compiler/SRC/COMPILER/LIB",
            "compiler/SRC/TOOLS/CURSES",
            "compiler/SRC/TOOLS/TERMLIB",
            "compiler/INCLUDE/TOOLS",
        ),
        (
            "references/sections/chapter-08-c-library-functions.md",
            "references/sections/chapter-10-organization-and-documentation.md",
            "references/sections/chapter-15-program-failure.md",
        ),
    ),
    Section(
        "appendix-b",
        "appendix-b-pascal-compilers",
        "Appendix B. Notes on Pascal Compilers",
        "appendix",
        820,
        823,
        "Pascal compiler notes for arguments, return values, and stack frames",
        "appendix-b-pascal-compilers",
        ("compiler/SRC/COMPILER/C",),
        ("references/sections/chapter-10-organization-and-documentation.md",),
    ),
    Section(
        "appendix-c",
        "appendix-c-c-grammar",
        "Appendix C. A Grammar for C",
        "appendix",
        824,
        829,
        "summary C grammar used by the book's compiler",
        "appendix-c-c-grammar",
        (
            "compiler/SRC/COMPILER/C/C.Y",
            "compiler/SRC/COMPILER/C/C.LEX",
        ),
        (
            "references/sections/chapter-02-the-principal-structure-of-a-program.md",
            "references/sections/chapter-05-basic-values-and-data.md",
        ),
    ),
    Section(
        "appendix-d",
        "appendix-d-lex",
        "Appendix D. Lex",
        "appendix",
        830,
        853,
        "Lex usage, input file structure, rules, command-line switches, limits, and a C lexer example",
        "appendix-d-lex",
        (
            "compiler/SRC/COMPILER/LEX",
            "compiler/LIB/LEX.PAR",
            "compiler/SRC/COMPILER/C/C.LEX",
        ),
        (
            "references/sections/chapter-14-more-involved-processing-and-io.md",
            "references/sections/chapter-17-function-like-macros.md",
        ),
    ),
    Section(
        "appendix-e",
        "appendix-e-llama-and-occs",
        "Appendix E. LLama and Occs",
        "appendix",
        854,
        906,
        "compiler-compiler usage, input files, attributes, generated files, value stacks, conflicts, and samples",
        "appendix-e-llama-and-occs",
        (
            "compiler/SRC/COMPILER/PARSER",
            "compiler/LIB/LLAMA.PAR",
            "compiler/LIB/OCCS.PAR",
        ),
        (
            "references/sections/chapter-10-organization-and-documentation.md",
            "references/sections/chapter-15-program-failure.md",
        ),
    ),
    Section(
        "appendix-f",
        "appendix-f-c-code-summary",
        "Appendix F. A C-code Summary",
        "appendix",
        907,
        911,
        "summary of the book's C-code intermediate language and virtual machine notation",
        "appendix-f-c-code-summary",
        (
            "compiler/INCLUDE/TOOLS/C-CODE.H",
            "compiler/INCLUDE/TOOLS/VIRTUAL.H",
            "compiler/SRC/COMPILER/C/GEN.C",
        ),
        (
            "references/sections/chapter-05-basic-values-and-data.md",
            "references/sections/chapter-12-the-c-memory-model.md",
            "references/sections/chapter-13-storage.md",
        ),
    ),
    Section(
        "back-matter",
        "back-matter",
        "Bibliography, Index, Cross Reference, and Errata",
        "back-matter",
        912,
        986,
        "bibliography, topical index, symbol cross-reference, and errata following page 924",
        "back-matter",
        ("compiler/SRC/COMPILER", "compiler/SRC/TOOLS", "compiler/WORK"),
        ("references/sections/bibliography.md", "references/sections/index.md"),
    ),
)


THEMES: tuple[Theme, ...] = (
    Theme(
        "source-navigation",
        "Source navigation",
        "Map book concepts to the cloned companion source tree.",
        ("preface", "back-matter"),
        ("source", "repo", "files", "makefile", "companion code"),
        (
            "compiler/INCLUDE",
            "compiler/LIB",
            "compiler/SRC/COMPILER",
            "compiler/SRC/TOOLS",
            "compiler/WORK",
        ),
        ("references/sections/chapter-10-organization-and-documentation.md",),
    ),
    Theme(
        "scanner-and-automata",
        "Scanner and automata",
        "Input buffering, tokenization, regular expressions, NFA/DFA construction, minimization, and table compression.",
        ("chapter-01", "chapter-02", "appendix-d"),
        ("lex", "scanner", "token", "regex", "nfa", "dfa", "minimization"),
        (
            "compiler/SRC/COMPILER/LEX",
            "compiler/LIB/LEX.PAR",
            "compiler/SRC/COMPILER/C/C.LEX",
        ),
        (
            "references/sections/chapter-14-more-involved-processing-and-io.md",
            "references/themes/text-io-and-failure-handling.md",
        ),
    ),
    Theme(
        "grammar-and-parsing",
        "Grammar and parsing",
        "Context-free grammar practice, recursive descent, LL parsing, LR parsing, ambiguity, and syntax-directed translation.",
        ("chapter-01", "chapter-03", "chapter-04", "chapter-05"),
        ("grammar", "parse tree", "ll", "lr", "lalr", "first", "follow", "select"),
        (
            "compiler/WORK/EXPR.Y",
            "compiler/SRC/COMPILER/PARSER",
            "compiler/LIB/LLAMA.PAR",
            "compiler/LIB/OCCS.PAR",
        ),
        (
            "references/sections/chapter-03-everything-is-about-control.md",
            "references/sections/chapter-07-functions.md",
            "references/sections/chapter-11-pointers.md",
        ),
    ),
    Theme(
        "compiler-generators",
        "Compiler generators",
        "The book's Lex, LLama, and Occs tools and their generated outputs.",
        ("chapter-02", "chapter-04", "chapter-05", "appendix-d", "appendix-e"),
        ("lex", "llama", "occs", "parser generator", "compiler compiler", "generated parser"),
        (
            "compiler/SRC/COMPILER/LEX",
            "compiler/SRC/COMPILER/PARSER",
            "compiler/LIB",
        ),
        (
            "references/sections/chapter-10-organization-and-documentation.md",
            "references/sections/chapter-17-function-like-macros.md",
        ),
    ),
    Theme(
        "c-compiler-implementation",
        "C compiler implementation",
        "The chapter 6 C compiler: lexer, grammar, declarations, symbol table, values, expressions, statements, and emission.",
        ("chapter-06", "appendix-c", "appendix-f"),
        ("c compiler", "symbol table", "declarations", "lvalue", "rvalue", "code generation"),
        ("compiler/SRC/COMPILER/C",),
        (
            "references/themes/values-types-and-data-structures.md",
            "references/themes/pointers-memory-and-storage.md",
            "references/themes/functions-libraries-and-program-organization.md",
        ),
    ),
    Theme(
        "ir-vm-and-codegen",
        "IR, VM, and code generation",
        "Intermediate language design, virtual machine model, stack frames, storage classes, addressing modes, and emitted C-code.",
        ("chapter-06", "appendix-b", "appendix-f"),
        ("ir", "intermediate language", "virtual machine", "stack frame", "addressing", "c-code"),
        (
            "compiler/INCLUDE/TOOLS/C-CODE.H",
            "compiler/INCLUDE/TOOLS/VIRTUAL.H",
            "compiler/SRC/COMPILER/C/GEN.C",
            "compiler/SRC/COMPILER/C/OP.C",
        ),
        (
            "references/sections/chapter-12-the-c-memory-model.md",
            "references/sections/chapter-13-storage.md",
            "references/sections/chapter-16-performance.md",
        ),
    ),
    Theme(
        "optimization",
        "Optimization",
        "Parser, peephole, structural, lifetime, aliasing, and loop optimizations.",
        ("chapter-07",),
        ("optimization", "constant folding", "peephole", "aliasing", "lifetime", "register allocation"),
        (
            "compiler/WORK/OPTIMIZE.C",
            "compiler/SRC/COMPILER/C/OP.C",
            "compiler/SRC/COMPILER/C/TEMP.C",
        ),
        (
            "references/sections/chapter-16-performance.md",
            "references/sections/chapter-12-the-c-memory-model.md",
        ),
    ),
    Theme(
        "support-runtime-and-porting",
        "Support runtime and porting",
        "Book support libraries, legacy terminal code, hardcoded build paths, and modernization/porting concerns.",
        ("appendix-a", "appendix-d", "appendix-e"),
        ("support library", "porting", "curses", "termlib", "hash", "set", "stack"),
        (
            "compiler/SRC/COMPILER/LIB",
            "compiler/SRC/TOOLS/CURSES",
            "compiler/SRC/TOOLS/TERMLIB",
            "compiler/INCLUDE/TOOLS",
        ),
        (
            "references/sections/chapter-08-c-library-functions.md",
            "references/sections/chapter-10-organization-and-documentation.md",
            "references/sections/chapter-15-program-failure.md",
        ),
    ),
)


def yaml_scalar(value: object) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    return json.dumps(value, ensure_ascii=True)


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


def pdf_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def pdf_page_count(path: Path) -> int:
    completed = subprocess.run(
        ["pdfinfo", str(path)],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "pdfinfo failed")
    for line in completed.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError("pdfinfo output did not include Pages")


def source_head(path: Path) -> str:
    completed = subprocess.run(
        ["git", "-C", str(path), "rev-parse", "HEAD"],
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if completed.returncode != 0:
        raise RuntimeError(completed.stderr.strip() or "git rev-parse failed")
    return completed.stdout.strip()


def source_file_count(path: Path) -> int:
    return sum(1 for item in path.rglob("*") if item.is_file() and ".git" not in item.parts)


def validate_inputs() -> list[str]:
    errors: list[str] = []
    if not PDF_PATH.exists():
        errors.append(f"missing PDF: {PDF_PATH}")
    else:
        actual_hash = pdf_sha256(PDF_PATH)
        if actual_hash != EXPECTED_PDF_SHA256:
            errors.append(f"unexpected PDF sha256: {actual_hash}")
        try:
            pages = pdf_page_count(PDF_PATH)
        except Exception as exc:
            errors.append(f"cannot inspect PDF pages: {exc}")
        else:
            if pages != EXPECTED_PDF_PAGES:
                errors.append(f"unexpected PDF page count: {pages}")
    if not SOURCE_ROOT.exists():
        errors.append(f"missing source repo: {SOURCE_ROOT}")
    else:
        try:
            head = source_head(SOURCE_ROOT)
        except Exception as exc:
            errors.append(f"cannot inspect source HEAD: {exc}")
        else:
            if head != EXPECTED_SOURCE_HEAD:
                errors.append(f"unexpected source HEAD: {head}")
        count = source_file_count(SOURCE_ROOT)
        if count != EXPECTED_SOURCE_FILE_COUNT:
            errors.append(f"unexpected source file count: {count}")
    if not MODERN_C_PLUGIN.exists():
        errors.append(f"missing Modern C plugin: {MODERN_C_PLUGIN}")
    return errors


def source_path_exists(path: str) -> bool:
    return (SOURCE_ROOT / path).exists()


def modern_ref_exists(path: str) -> bool:
    return (MODERN_C_PLUGIN / path).exists()


def validate_mappings() -> list[str]:
    errors: list[str] = []
    for section in SECTIONS:
        for path in section.source_paths:
            if not source_path_exists(path):
                errors.append(f"missing source path for {section.key}: {path}")
        for path in section.modern_c_refs:
            if not modern_ref_exists(path):
                errors.append(f"missing Modern C reference for {section.key}: {path}")
    section_keys = {section.key for section in SECTIONS}
    for theme in THEMES:
        for section_key in theme.section_keys:
            if section_key not in section_keys:
                errors.append(f"theme {theme.slug} references unknown section {section_key}")
        for path in theme.source_paths:
            if not source_path_exists(path):
                errors.append(f"missing source path for {theme.slug}: {path}")
        for path in theme.modern_c_refs:
            if not modern_ref_exists(path):
                errors.append(f"missing Modern C reference for {theme.slug}: {path}")
    return errors


def rebuild_tree(root: Path) -> None:
    if root.exists():
        shutil.rmtree(root)
    root.mkdir(parents=True, exist_ok=True)


def section_reference(section: Section) -> str:
    lines = [
        render_frontmatter(
            {
                "title": section.title,
                "slug": section.slug,
                "kind": section.kind,
                "pdf_page_start": section.pdf_start,
                "pdf_page_end": section.pdf_end,
                "source_pdf": str(PDF_PATH),
                "source_pdf_sha256": EXPECTED_PDF_SHA256,
                "source_repo": str(SOURCE_ROOT),
                "source_repo_head": EXPECTED_SOURCE_HEAD,
            }
        ),
        "",
        f"# {section.title}",
        "",
        f"PDF page range: {section.pdf_start}-{section.pdf_end}.",
        "",
        f"Scope: {section.summary}.",
        "",
        "## Read The Book Pages",
        "",
        "Use a narrow extraction only when needed:",
        "",
        f"`python3 {PLUGIN_ROOT / 'scripts' / 'read_pages.py'} {section.pdf_start} {section.pdf_end}`",
        "",
        "Do not paste large verbatim book passages into final answers. Summarize and cite page ranges.",
        "",
        "## Companion Source Paths",
        "",
    ]
    if section.source_paths:
        for path in section.source_paths:
            lines.append(f"- `{SOURCE_ROOT / path}`")
    else:
        lines.append("- No direct companion source path mapped.")
    lines.extend(["", "## Modern C Cross-Checks", ""])
    if section.modern_c_refs:
        for path in section.modern_c_refs:
            lines.append(f"- `{MODERN_C_PLUGIN / path}`")
    else:
        lines.append("- No specific Modern C reference mapped.")
    lines.extend(
        [
            "",
            "## Usage Notes",
            "",
            "- Treat the Holub source as historical, instructive C. Preserve the compiler idea, but check modern C memory, type, failure, and interface rules before reusing patterns.",
            "- Prefer local source files for concrete implementation claims and the PDF pages for conceptual framing.",
            "",
        ]
    )
    return "\n".join(lines)


def theme_reference(theme: Theme, section_lookup: dict[str, Section]) -> str:
    lines = [
        render_frontmatter(
            {
                "title": theme.title,
                "slug": theme.slug,
                "kind": "theme",
                "source_pdf": str(PDF_PATH),
                "source_repo": str(SOURCE_ROOT),
                "source_repo_head": EXPECTED_SOURCE_HEAD,
                "keywords": list(theme.keywords),
                "section_keys": list(theme.section_keys),
            }
        ),
        "",
        f"# Theme: {theme.title}",
        "",
        theme.summary,
        "",
        "## Covered Sections",
        "",
    ]
    for key in theme.section_keys:
        section = section_lookup[key]
        lines.append(
            f"- [{section.title}](../sections/{section.slug}.md) "
            f"(PDF {section.pdf_start}-{section.pdf_end})"
        )
    lines.extend(["", "## Companion Source Paths", ""])
    for path in theme.source_paths:
        lines.append(f"- `{SOURCE_ROOT / path}`")
    lines.extend(["", "## Modern C Cross-Checks", ""])
    for path in theme.modern_c_refs:
        lines.append(f"- `{MODERN_C_PLUGIN / path}`")
    lines.extend(["", "## Keywords", ""])
    for keyword in theme.keywords:
        lines.append(f"- {keyword}")
    lines.append("")
    return "\n".join(lines)


def index_reference() -> str:
    lines = [
        render_frontmatter(
            {
                "title": "Compiler Design In C Library Index",
                "slug": "library-index",
                "kind": "index",
                "source_pdf": str(PDF_PATH),
                "source_pdf_sha256": EXPECTED_PDF_SHA256,
                "source_repo": str(SOURCE_ROOT),
                "source_repo_head": EXPECTED_SOURCE_HEAD,
            }
        ),
        "",
        "# Compiler Design In C Library Index",
        "",
        f"Source PDF: `{PDF_PATH}`",
        f"Source repo: `{SOURCE_ROOT}`",
        f"Source repo HEAD: `{EXPECTED_SOURCE_HEAD}`",
        "",
        "This plugin stores routing and source maps. It does not store a full Markdown extraction of the book.",
        "",
        "## Section References",
        "",
    ]
    for section in SECTIONS:
        lines.append(
            f"- [{section.title}](sections/{section.slug}.md): PDF {section.pdf_start}-{section.pdf_end}"
        )
    lines.extend(["", "## Theme References", ""])
    for theme in THEMES:
        lines.append(f"- [{theme.title}](themes/{theme.slug}.md)")
    lines.extend(
        [
            "",
            "## Core Skills",
            "",
            "- `../skills/reference-navigation`",
            "- `../skills/source-navigation`",
            "- `../skills/modern-c-compiler-engineering`",
            "- `../skills/ch*`, `../skills/appendix-*`, and `../skills/theme-*`",
            "",
        ]
    )
    return "\n".join(lines)


def source_map_reference() -> str:
    paths = sorted(
        item.relative_to(SOURCE_ROOT).as_posix()
        for item in SOURCE_ROOT.rglob("*")
        if item.is_file() and ".git" not in item.parts
    )
    grouped: dict[str, list[str]] = {}
    for path in paths:
        parts = path.split("/")
        if len(parts) >= 4:
            key = "/".join(parts[:4])
        elif len(parts) >= 2:
            key = "/".join(parts[:2])
        else:
            key = path
        grouped.setdefault(key, []).append(path)
    lines = [
        "# Companion Source Map",
        "",
        f"Root: `{SOURCE_ROOT}`",
        f"HEAD: `{EXPECTED_SOURCE_HEAD}`",
        f"Tracked non-.git files: {len(paths)}",
        "",
        "Use this as a routing map. Read concrete files from the cloned repo for implementation details.",
        "",
    ]
    for key in sorted(grouped):
        lines.extend([f"## {key}", ""])
        for path in grouped[key]:
            lines.append(f"- `{SOURCE_ROOT / path}`")
        lines.append("")
    return "\n".join(lines)


def skill_frontmatter(name: str, description: str) -> str:
    return render_frontmatter({"name": name, "description": description})


def navigation_skill() -> str:
    theme_lines = "\n".join(f"- `../../references/themes/{theme.slug}.md`" for theme in THEMES)
    return (
        skill_frontmatter(
            "reference-navigation",
            "Use when a request broadly references Compiler Design in C, Holub, compiler construction in C, or needs routing to the right chapter, theme, PDF pages, source files, or Modern C cross-checks.",
        )
        + "\n\n# Compiler Design In C Reference Navigation\n\n"
        + "Use this skill as the router for broad questions about Holub's book and companion source.\n\n"
        + "Read these references in order:\n\n"
        + "- `../../references/index.md`\n"
        + "- `../../references/source-map.md` when source files matter\n"
        + "- `../../references/themes/<theme>.md` for broad topic groupings\n"
        + "- `../../references/sections/<section>.md` for exact book/page/source mapping\n\n"
        + "Use `../../scripts/read_pages.py` only for narrow page windows needed by the task.\n\n"
        + "Available theme references:\n\n"
        + theme_lines
        + "\n"
    )


def source_navigation_skill() -> str:
    return (
        skill_frontmatter(
            "source-navigation",
            "Use when the user asks about the cloned AaronNGray/CompilerDesignInC source tree, source files that accompany Holub's book, build layout, Makefiles, or mapping book listings to local files.",
        )
        + "\n\n# Source Navigation\n\n"
        + "Use this skill for questions about the companion source repository.\n\n"
        + "Read these references in order:\n\n"
        + "- `../../references/source-map.md`\n"
        + "- `../../references/index.md` if the request should route back to book chapters\n"
        + "- the concrete source files under `${LAB_ROOT}/workspace/research/CompilerDesignInC`\n\n"
        + "Important defaults:\n\n"
        + "- Treat `compiler/SRC/COMPILER/C` as the chapter 6 C compiler implementation.\n"
        + "- Treat `compiler/SRC/COMPILER/LEX` as the Lex implementation.\n"
        + "- Treat `compiler/SRC/COMPILER/PARSER` plus `compiler/LIB/LLAMA.PAR` and `compiler/LIB/OCCS.PAR` as the LLama/Occs implementation surface.\n"
        + "- Treat `compiler/WORK` as small examples and exercises.\n"
        + "- Expect legacy build assumptions and hardcoded historical paths; do not promise a clean modern build without a separate porting pass.\n"
    )


def combined_skill() -> str:
    return (
        skill_frontmatter(
            "modern-c-compiler-engineering",
            "Use when the user wants compiler-building guidance that combines Holub's Compiler Design in C book/source with Modern C principles, especially for implementing or modernizing scanners, parsers, parser generators, symbol tables, IR/VM/codegen, optimization, or support libraries in C.",
        )
        + "\n\n# Modern C Compiler Engineering\n\n"
        + "Use this skill to combine the compiler-engineering story from Holub with current C practice from the local Modern C plugin.\n\n"
        + "Read these references in order:\n\n"
        + "- `../../references/index.md`\n"
        + "- `../../references/source-map.md`\n"
        + "- the narrow section or theme reference that matches the compiler topic\n"
        + "- Modern C references named by that section or theme\n\n"
        + "Execution rule:\n\n"
        + "1. Use Holub for compiler architecture, algorithms, data-flow between phases, and concrete companion source examples.\n"
        + "2. Use the cloned source for file-level claims and code reading.\n"
        + "3. Use Modern C for implementation discipline: interfaces, storage duration, memory model, failure handling, portability, macros, generic programming, and organization.\n"
        + "4. When Holub-era C conflicts with modern practice, keep the compiler idea and explicitly propose the modernized C shape.\n\n"
        + "Useful Modern C anchors in this lab:\n\n"
        + "- `${LAB_ROOT}/plugins/modern-c-library/references/themes/functions-libraries-and-program-organization.md`\n"
        + "- `${LAB_ROOT}/plugins/modern-c-library/references/themes/pointers-memory-and-storage.md`\n"
        + "- `${LAB_ROOT}/plugins/modern-c-library/references/themes/text-io-and-failure-handling.md`\n"
        + "- `${LAB_ROOT}/plugins/modern-c-library/references/themes/performance-macros-and-generic-programming.md`\n\n"
        + "Avoid large verbatim excerpts from the PDF. Extract only narrow page ranges with `../../scripts/read_pages.py`, then summarize with page references.\n"
    )


def section_skill(section: Section, themes: tuple[Theme, ...]) -> str:
    related = [theme for theme in themes if section.key in theme.section_keys]
    lines = [
        skill_frontmatter(
            section.skill_name,
            f"Use when the user explicitly wants {section.title} from Compiler Design in C or a narrow answer grounded in that chapter/appendix, its PDF pages, and mapped companion source files.",
        ),
        "",
        f"# {section.title}",
        "",
        "Use this skill for requests that should stay grounded in this exact mapped book section.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/sections/{section.slug}.md`",
    ]
    for theme in related:
        lines.append(f"- `../../references/themes/{theme.slug}.md` if the request broadens")
    lines.extend(
        [
            "- `../../references/source-map.md` if source files matter",
            "- `../../references/index.md` only if you need to route elsewhere",
            "",
            f"Section scope: {section.summary}.",
            "",
        ]
    )
    return "\n".join(lines)


def theme_skill(theme: Theme) -> str:
    lines = [
        skill_frontmatter(
            f"theme-{theme.slug}",
            f"Use when the user wants a cross-chapter Compiler Design in C answer about {theme.title.lower()}, including mapped companion source files and Modern C cross-checks.",
        ),
        "",
        f"# Theme: {theme.title}",
        "",
        "Use this skill for requests that span several related book sections or source areas.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/themes/{theme.slug}.md`",
        "- the linked section references under `../../references/sections/`",
        "- `../../references/source-map.md` when source files matter",
        "- Modern C references named by the theme when implementation guidance is requested",
        "",
        "This theme maps:",
        "",
    ]
    for section_key in theme.section_keys:
        section = SECTION_LOOKUP[section_key]
        lines.append(f"- `{section.title}`")
    lines.append("")
    return "\n".join(lines)


def build_metadata() -> dict[str, object]:
    return {
        "source_pdf": str(PDF_PATH),
        "source_pdf_sha256": EXPECTED_PDF_SHA256,
        "source_pdf_pages": EXPECTED_PDF_PAGES,
        "source_repo": str(SOURCE_ROOT),
        "source_repo_url": "https://github.com/AaronNGray/CompilerDesignInC",
        "source_repo_head": EXPECTED_SOURCE_HEAD,
        "modern_c_plugin": str(MODERN_C_PLUGIN),
        "sections": [
            {
                "key": section.key,
                "slug": section.slug,
                "title": section.title,
                "kind": section.kind,
                "pdf_page_start": section.pdf_start,
                "pdf_page_end": section.pdf_end,
                "summary": section.summary,
                "reference_path": f"sections/{section.slug}.md",
                "skill_path": f"../skills/{section.skill_name}/SKILL.md",
                "source_paths": list(section.source_paths),
                "modern_c_references": list(section.modern_c_refs),
            }
            for section in SECTIONS
        ],
        "themes": [
            {
                "slug": theme.slug,
                "title": theme.title,
                "summary": theme.summary,
                "keywords": list(theme.keywords),
                "section_keys": list(theme.section_keys),
                "reference_path": f"themes/{theme.slug}.md",
                "skill_path": f"../skills/theme-{theme.slug}/SKILL.md",
                "source_paths": list(theme.source_paths),
                "modern_c_references": list(theme.modern_c_refs),
            }
            for theme in THEMES
        ],
    }


def build() -> None:
    errors = validate_inputs() + validate_mappings()
    if errors:
        raise RuntimeError("; ".join(errors))

    rebuild_tree(REFERENCES_ROOT)
    rebuild_tree(SKILLS_ROOT)
    section_lookup = {section.key: section for section in SECTIONS}

    write_text(REFERENCES_ROOT / "index.md", index_reference())
    write_text(REFERENCES_ROOT / "source-map.md", source_map_reference())
    for section in SECTIONS:
        write_text(SECTIONS_ROOT / f"{section.slug}.md", section_reference(section))
    for theme in THEMES:
        write_text(THEMES_ROOT / f"{theme.slug}.md", theme_reference(theme, section_lookup))
    write_text(METADATA_ROOT / "library.json", json.dumps(build_metadata(), indent=2) + "\n")

    write_text(SKILLS_ROOT / "reference-navigation" / "SKILL.md", navigation_skill())
    write_text(SKILLS_ROOT / "source-navigation" / "SKILL.md", source_navigation_skill())
    write_text(
        SKILLS_ROOT / "modern-c-compiler-engineering" / "SKILL.md",
        combined_skill(),
    )
    for section in SECTIONS:
        write_text(SKILLS_ROOT / section.skill_name / "SKILL.md", section_skill(section, THEMES))
    for theme in THEMES:
        write_text(SKILLS_ROOT / f"theme-{theme.slug}" / "SKILL.md", theme_skill(theme))


def check_generated() -> list[str]:
    errors = validate_inputs() + validate_mappings()
    expected = [
        REFERENCES_ROOT / "index.md",
        REFERENCES_ROOT / "source-map.md",
        METADATA_ROOT / "library.json",
        SKILLS_ROOT / "reference-navigation" / "SKILL.md",
        SKILLS_ROOT / "source-navigation" / "SKILL.md",
        SKILLS_ROOT / "modern-c-compiler-engineering" / "SKILL.md",
    ]
    expected.extend(SECTIONS_ROOT / f"{section.slug}.md" for section in SECTIONS)
    expected.extend(THEMES_ROOT / f"{theme.slug}.md" for theme in THEMES)
    expected.extend(SKILLS_ROOT / section.skill_name / "SKILL.md" for section in SECTIONS)
    expected.extend(SKILLS_ROOT / f"theme-{theme.slug}" / "SKILL.md" for theme in THEMES)
    for path in expected:
        if not path.exists():
            errors.append(f"missing generated file: {path}")
    return errors


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build Compiler Design in C plugin references and skills.")
    parser.add_argument("--check", action="store_true", help="Validate inputs and generated files without rewriting.")
    return parser.parse_args()


SECTION_LOOKUP = {section.key: section for section in SECTIONS}


def main() -> int:
    args = parse_args()
    errors = check_generated() if args.check else []
    if args.check:
        if errors:
            for error in errors:
                print(f"error: {error}", file=sys.stderr)
            return 1
        print(
            f"ok: {len(SECTIONS)} sections, {len(THEMES)} themes, "
            f"{3 + len(SECTIONS) + len(THEMES)} skills"
        )
        return 0

    build()
    print(
        f"Built Compiler Design in C library with {len(SECTIONS)} section references, "
        f"{len(THEMES)} theme references, and {3 + len(SECTIONS) + len(THEMES)} skills."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(1)
