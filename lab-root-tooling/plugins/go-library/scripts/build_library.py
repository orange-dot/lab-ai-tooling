#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SOURCES_ROOT = PLUGIN_ROOT / "sources"
REFERENCES_ROOT = PLUGIN_ROOT / "references"
SOURCE_EXTRACTS_ROOT = REFERENCES_ROOT / "sources"
SECTIONS_ROOT = REFERENCES_ROOT / "sections"
THEMES_ROOT = REFERENCES_ROOT / "themes"
METADATA_ROOT = REFERENCES_ROOT / "metadata"
SKILLS_ROOT = PLUGIN_ROOT / "skills"
PLUGIN_NAME = "go-library"
PLUGIN_VERSION = "0.1.0"
CATALOG_DATE = "2026-04-28"


@dataclass(frozen=True)
class SourceSpec:
    key: str
    role: str
    title: str
    author: str
    publisher: str
    year: int
    filename: str
    pages: int
    sha256: str
    summary: str
    probe_pages: tuple[int, ...]


@dataclass(frozen=True)
class SectionSpec:
    key: str
    slug: str
    skill_slug: str
    display_title: str
    short_title: str
    kind: str
    pdf_start: int
    pdf_end: int
    toc_start: int | None
    summary: str


@dataclass(frozen=True)
class OfficialSource:
    key: str
    title: str
    topic: str
    url: str


@dataclass(frozen=True)
class ThemeSpec:
    slug: str
    skill_slug: str
    title: str
    summary: str
    section_keys: tuple[str, ...]
    keywords: tuple[str, ...]
    query_terms: tuple[str, ...]
    official_keys: tuple[str, ...]


@dataclass(frozen=True)
class LoadedSource:
    spec: SourceSpec
    path: Path
    sha256: str
    page_count: int
    pages: dict[int, str]


SOURCES = [
    SourceSpec(
        key="learning-go",
        role="spine",
        title="Learning Go",
        author="Jon Bodner",
        publisher="O'Reilly Media",
        year=2021,
        filename="Jon Bodner - Learning Go_ An Idiomatic Approach to Real-World Go Programming-O'Reilly Media (2021).pdf",
        pages=374,
        sha256="5bfbfeceec246f3f338437acd0ee552f0d6a0cc4364aab86a4fb63a3ef97a516",
        summary="Primary v1 chapter spine for idiomatic Go language, tooling, testing, and standard library coverage.",
        probe_pages=(21, 37, 55, 107, 181, 223, 291, 345),
    ),
    SourceSpec(
        key="pro-go",
        role="depth-overlay",
        title="Pro Go",
        author="Adam Freeman",
        publisher="Apress",
        year=2022,
        filename="Adam Freeman - Pro Go_ The Complete Guide to Programming Reliable and Efficient Software Using Golang-Apress.pdf",
        pages=1078,
        sha256="469e62e0b8e374efe84022ab9db629b7782a9b2d7cabf59a5ceba4a0a99d4051",
        summary="Broad advanced overlay for language details, tooling, packages, web work, and application structure.",
        probe_pages=(20, 80, 160, 320, 520, 760, 940, 1040),
    ),
    SourceSpec(
        key="mastering-go",
        role="systems-overlay",
        title="Mastering Go, 3rd Edition",
        author="Mihalis Tsoukalos",
        publisher="Packt Publishing",
        year=2021,
        filename="Mihalis Tsoukalos - Mastering Go_ Harness the power of Go to build professional utilities and concurrent servers and services, 3rd Edition-Packt Publishing (2021).pdf",
        pages=683,
        sha256="1b172659563f73d679eb1b64e02b09faa75f3d31befcaecd05ead9d6119cef4f",
        summary="Systems overlay for command-line utilities, concurrency, networking, services, profiling, and operational Go.",
        probe_pages=(20, 90, 180, 300, 420, 540, 640),
    ),
    SourceSpec(
        key="distributed-services-go",
        role="distributed-overlay",
        title="Distributed Services with Go",
        author="Travis Jeffery",
        publisher="Pragmatic Bookshelf",
        year=2021,
        filename="Travis Jeffery - Distributed Services with Go_ Your Guide to Reliable, Scalable, and Maintainable Systems-Pragmatic Bookshelf (2021).pdf",
        pages=245,
        sha256="2540442427086914d55a0cfcb760e5a383af9cedf84dd02bbfa733fc8bf87d94",
        summary="Distributed systems overlay for services, logs, discovery, replication, consensus-adjacent patterns, and reliability.",
        probe_pages=(10, 24, 55, 90, 130, 180, 220),
    ),
]


SECTIONS = [
    SectionSpec("front-matter", "front-matter", "front-matter", "Front Matter", "Front Matter", "front-matter", 1, 20, None, "book context, table of contents, preface, and setup framing"),
    SectionSpec("ch01", "ch01-setup-env", "ch01-setup-env", "Chapter 1. Setting Up Your Go Environment", "Setting Up Your Go Environment", "chapter", 21, 36, 1, "installing Go, editor setup, formatting, linting, Makefiles, and playground basics"),
    SectionSpec("ch02", "ch02-types-decls", "ch02-types-decls", "Chapter 2. Primitive Types and Declarations", "Primitive Types and Declarations", "chapter", 37, 54, 17, "numeric, string, boolean, constants, variables, declarations, and operators"),
    SectionSpec("ch03", "ch03-composite-types", "ch03-composite-types", "Chapter 3. Composite Types", "Composite Types", "chapter", 55, 80, 35, "arrays, slices, maps, structs, strings, runes, and composite literal patterns"),
    SectionSpec("ch04", "ch04-control-flow", "ch04-control-flow", "Chapter 4. Blocks, Shadows, and Control Structures", "Blocks, Shadows, and Control Structures", "chapter", 81, 106, 61, "blocks, shadowing, if, for, switch, goto, break, continue, and control-flow idioms"),
    SectionSpec("ch05", "ch05-functions", "ch05-functions", "Chapter 5. Functions", "Functions", "chapter", 107, 126, 87, "function declarations, parameters, returns, variadic functions, closures, defer, and call-by-value"),
    SectionSpec("ch06", "ch06-pointers", "ch06-pointers", "Chapter 6. Pointers", "Pointers", "chapter", 127, 148, 107, "pointer semantics, nil, mutation, maps and slices as parameters, and pointer best practices"),
    SectionSpec("ch07", "ch07-types-methods-ifaces", "ch07-types-methods-ifaces", "Chapter 7. Types, Methods, and Interfaces", "Types, Methods, and Interfaces", "chapter", 149, 180, 129, "type declarations, methods, receivers, interfaces, embedding, dependency injection, and API design"),
    SectionSpec("ch08", "ch08-errors", "ch08-errors", "Chapter 8. Errors", "Errors", "chapter", 181, 196, 161, "error values, sentinel errors, wrapping, Is/As, panic, recover, and error-handling idioms"),
    SectionSpec("ch09", "ch09-modules-packages", "ch09-modules-packages", "Chapter 9. Modules, Packages, and Imports", "Modules, Packages, and Imports", "chapter", 197, 222, 177, "packages, modules, imports, go.mod, dependencies, module proxies, and publishing"),
    SectionSpec("ch10", "ch10-concurrency", "ch10-concurrency", "Chapter 10. Concurrency in Go", "Concurrency in Go", "chapter", 223, 252, 203, "goroutines, channels, select, cancellation, buffered channels, WaitGroups, and concurrency practices"),
    SectionSpec("ch11", "ch11-stdlib", "ch11-stdlib", "Chapter 11. The Standard Library", "The Standard Library", "chapter", 253, 274, 233, "I/O, time, JSON, HTTP, net/http, encoding, sorting, templates, and standard-library conventions"),
    SectionSpec("ch12", "ch12-context", "ch12-context", "Chapter 12. The Context", "The Context", "chapter", 275, 290, 255, "context values, cancellation, deadlines, timeouts, request scope, and graceful shutdown patterns"),
    SectionSpec("ch13", "ch13-testing", "ch13-testing", "Chapter 13. Writing Tests", "Writing Tests", "chapter", 291, 318, 271, "unit tests, table-driven tests, test helpers, coverage, benchmarks, stubs, httptest, and race detection"),
    SectionSpec("ch14", "ch14-reflect-unsafe-cgo", "ch14-reflect-unsafe-cgo", "Chapter 14. Here There Be Dragons: Reflect, Unsafe, and Cgo", "Reflect, Unsafe, and Cgo", "chapter", 319, 344, 299, "reflection, unsafe, cgo, build tags, and when to avoid escape hatches"),
    SectionSpec("ch15", "ch15-generics", "ch15-generics", "Chapter 15. A Look at the Future: Generics in Go", "Generics in Go", "chapter", 345, 360, 325, "generic types, generic functions, constraints, type lists, and generic design limitations"),
    SectionSpec("back-matter", "back-matter", "back-matter", "Back Matter", "Back Matter", "back-matter", 361, 374, None, "index, author information, and publisher back matter"),
]


OFFICIAL_SOURCES = [
    OfficialSource("go-spec", "The Go Programming Language Specification", "language specification", "https://go.dev/ref/spec"),
    OfficialSource("module-reference", "Go Modules Reference", "modules", "https://go.dev/ref/mod"),
    OfficialSource("gomod-reference", "go.mod file reference", "modules", "https://go.dev/doc/modules/gomod-ref"),
    OfficialSource("workspaces", "Go workspaces", "workspaces", "https://go.dev/doc/workspaces"),
    OfficialSource("go-command", "Command go", "toolchain", "https://go.dev/cmd/go/"),
    OfficialSource("testing", "Package testing", "testing", "https://pkg.go.dev/testing"),
    OfficialSource("context", "Package context", "context", "https://pkg.go.dev/context"),
    OfficialSource("net-http", "Package net/http", "standard library", "https://pkg.go.dev/net/http"),
    OfficialSource("encoding-json", "Package encoding/json", "standard library", "https://pkg.go.dev/encoding/json"),
    OfficialSource("log-slog", "Package log/slog", "logging", "https://pkg.go.dev/log/slog"),
    OfficialSource("crypto-tls", "Package crypto/tls", "security", "https://pkg.go.dev/crypto/tls"),
    OfficialSource("go-security", "Go security policy and docs", "security", "https://go.dev/doc/security/"),
    OfficialSource("go-fuzzing", "Fuzzing", "testing security", "https://go.dev/doc/security/fuzz/"),
    OfficialSource("vuln", "Vulnerability management", "security", "https://go.dev/doc/security/vuln/"),
    OfficialSource("compat", "Go 1 and the Future of Go Programs", "compatibility", "https://go.dev/doc/go1compat"),
]


THEMES = [
    ThemeSpec(
        slug="theme-lang-spec",
        skill_slug="theme-lang-spec",
        title="Language Specification and Core Semantics",
        summary="Core language rules for declarations, types, blocks, control flow, methods, interfaces, and generics.",
        section_keys=("ch02", "ch03", "ch04", "ch07", "ch15"),
        keywords=("specification", "declarations", "types", "interfaces", "generics", "control flow"),
        query_terms=("declaration", "identifier", "type declaration", "interface", "method", "generic", "constraint", "underlying type", "control structure"),
        official_keys=("go-spec",),
    ),
    ThemeSpec(
        slug="theme-modules-workspaces",
        skill_slug="theme-modules-workspaces",
        title="Modules, Workspaces, and Packages",
        summary="Package organization, imports, module files, dependency versions, proxy behavior, and workspace workflows.",
        section_keys=("ch01", "ch09"),
        keywords=("modules", "packages", "imports", "go.mod", "workspaces", "dependencies"),
        query_terms=("module", "go.mod", "package", "workspace", "dependency", "version", "import", "go.sum"),
        official_keys=("module-reference", "gomod-reference", "workspaces"),
    ),
    ThemeSpec(
        slug="theme-tooling-build",
        skill_slug="theme-tooling-build",
        title="Tooling, Build, and Project Workflow",
        summary="Go command usage, formatting, linting, vetting, tests, benchmarks, profiling, and local workflow habits.",
        section_keys=("ch01", "ch09", "ch13"),
        keywords=("go command", "build", "test", "vet", "fmt", "benchmark", "profiling"),
        query_terms=("go build", "go test", "go vet", "go fmt", "go generate", "benchmark", "profiling", "lint", "Makefile"),
        official_keys=("go-command", "testing"),
    ),
    ThemeSpec(
        slug="theme-types-interfaces-generics",
        skill_slug="theme-types-interfaces-generics",
        title="Types, Interfaces, and Generics",
        summary="Type design, methods, receivers, interfaces, type assertions, constraints, and generic data structures.",
        section_keys=("ch02", "ch07", "ch15"),
        keywords=("types", "methods", "interfaces", "type assertions", "constraints", "generics"),
        query_terms=("type declaration", "method", "receiver", "interface", "type assertion", "generic", "constraint", "type parameter", "type set"),
        official_keys=("go-spec",),
    ),
    ThemeSpec(
        slug="theme-errors-testing",
        skill_slug="theme-errors-testing",
        title="Errors, Testing, and Verification",
        summary="Error values, wrapping, panic boundaries, table-driven tests, coverage, benchmarks, fuzzing, and race checks.",
        section_keys=("ch08", "ch13"),
        keywords=("errors", "wrapping", "panic", "testing", "benchmarks", "fuzzing"),
        query_terms=("error", "errors.Is", "errors.As", "panic", "recover", "testing", "table-driven", "benchmark", "coverage", "fuzz"),
        official_keys=("testing", "go-fuzzing"),
    ),
    ThemeSpec(
        slug="theme-concurrency-context",
        skill_slug="theme-concurrency-context",
        title="Concurrency and Context",
        summary="Goroutines, channels, select, synchronization, cancellation, deadlines, request scope, and graceful shutdown.",
        section_keys=("ch10", "ch12", "ch13"),
        keywords=("goroutines", "channels", "select", "context", "cancellation", "timeouts"),
        query_terms=("goroutine", "channel", "select", "context", "cancel", "deadline", "timeout", "WaitGroup", "mutex"),
        official_keys=("context",),
    ),
    ThemeSpec(
        slug="theme-stdlib-io-http-json",
        skill_slug="theme-stdlib-io-http-json",
        title="Standard Library: I/O, HTTP, JSON, and Utilities",
        summary="Common standard-library APIs for files, streams, HTTP, JSON, time, regex, sorting, and templates.",
        section_keys=("ch11",),
        keywords=("standard library", "I/O", "HTTP", "JSON", "time", "templates"),
        query_terms=("io.Reader", "io.Writer", "net/http", "http", "json", "encoding", "time", "regexp", "template", "file"),
        official_keys=("net-http", "encoding-json", "log-slog"),
    ),
    ThemeSpec(
        slug="theme-services-grpc-observability",
        skill_slug="theme-services-grpc-observability",
        title="Services, gRPC, and Observability",
        summary="Service construction, RPC boundaries, logging, metrics, tracing, configuration, and operational concerns.",
        section_keys=("ch11", "ch12", "ch13"),
        keywords=("services", "gRPC", "logging", "metrics", "tracing", "observability"),
        query_terms=("service", "server", "gRPC", "RPC", "logging", "metrics", "tracing", "configuration", "observability"),
        official_keys=("net-http", "log-slog"),
    ),
    ThemeSpec(
        slug="theme-distributed-systems",
        skill_slug="theme-distributed-systems",
        title="Distributed Systems and Reliable Services",
        summary="Distributed service structure, commit logs, protocol buffers, discovery, replication, and reliability patterns.",
        section_keys=("ch10", "ch11", "ch12", "ch13"),
        keywords=("distributed systems", "commit logs", "replication", "discovery", "protocol buffers", "reliability"),
        query_terms=("distributed", "commit log", "replication", "consensus", "service discovery", "protocol buffer", "reliable", "scalable"),
        official_keys=("net-http", "context"),
    ),
    ThemeSpec(
        slug="theme-security-compat",
        skill_slug="theme-security-compat",
        title="Security, Compatibility, Unsafe, and Cgo",
        summary="TLS, authentication, vulnerability handling, compatibility policy, unsafe, cgo, and migration boundaries.",
        section_keys=("ch08", "ch14"),
        keywords=("security", "TLS", "auth", "unsafe", "cgo", "compatibility"),
        query_terms=("TLS", "crypto", "authentication", "authorization", "unsafe", "cgo", "vulnerability", "compatibility", "security"),
        official_keys=("crypto-tls", "go-security", "vuln", "compat"),
    ),
]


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


def require_tool(name: str) -> None:
    if shutil.which(name) is None:
        raise RuntimeError(f"Required tool not found on PATH: {name}")


def source_path(spec: SourceSpec) -> Path:
    return SOURCES_ROOT / spec.filename


def pdf_page_count(path: Path) -> int:
    result = subprocess.run(["pdfinfo", str(path)], check=True, capture_output=True, text=True)
    for line in result.stdout.splitlines():
        if line.startswith("Pages:"):
            return int(line.split(":", 1)[1].strip())
    raise RuntimeError(f"Could not read page count from pdfinfo output: {path}")


def extract_pages(path: Path, expected_pages: int) -> dict[int, str]:
    result = subprocess.run(
        ["pdftotext", "-layout", str(path), "-"],
        check=True,
        capture_output=True,
        text=True,
    )
    raw_pages = result.stdout.split("\x0c")
    if raw_pages and raw_pages[-1].strip() == "":
        raw_pages.pop()
    if len(raw_pages) != expected_pages:
        raise RuntimeError(
            f"Expected {expected_pages} pages from pdftotext for {path.name}, got {len(raw_pages)}."
        )
    return {index + 1: normalize_page_text(page_text) for index, page_text in enumerate(raw_pages)}


def ocr_gate(spec: SourceSpec, pages: dict[int, str]) -> None:
    weak: list[str] = []
    for page_number in spec.probe_pages:
        text = pages.get(page_number, "")
        alnum_count = sum(1 for ch in text if ch.isalnum())
        unique_words = len(set(re.findall(r"[A-Za-z_][A-Za-z0-9_]{2,}", text)))
        if alnum_count < 350 or unique_words < 25:
            weak.append(f"p{page_number}: alnum={alnum_count}, unique_words={unique_words}")
    if len(weak) > max(1, len(spec.probe_pages) // 3):
        details = "; ".join(weak)
        raise RuntimeError(
            f"OCR gate failed for {spec.filename}. pdftotext output is too sparse on content probes: {details}"
        )

    total_alnum = sum(sum(1 for ch in page if ch.isalnum()) for page in pages.values())
    if total_alnum < spec.pages * 250:
        raise RuntimeError(
            f"OCR gate failed for {spec.filename}. Average extracted text is too sparse "
            f"({total_alnum // spec.pages} alnum chars/page)."
        )


def load_sources() -> dict[str, LoadedSource]:
    require_tool("pdfinfo")
    require_tool("pdftotext")

    loaded: dict[str, LoadedSource] = {}
    for spec in SOURCES:
        path = source_path(spec)
        if not path.exists():
            raise RuntimeError(f"Missing source PDF: {path}")
        actual_hash = pdf_sha256(path)
        if actual_hash != spec.sha256:
            raise RuntimeError(
                f"SHA256 mismatch for {path.name}: expected {spec.sha256}, got {actual_hash}"
            )
        page_count = pdf_page_count(path)
        if page_count != spec.pages:
            raise RuntimeError(
                f"Page count mismatch for {path.name}: expected {spec.pages}, got {page_count}"
            )
        pages = extract_pages(path, spec.pages)
        ocr_gate(spec, pages)
        loaded[spec.key] = LoadedSource(spec, path, actual_hash, page_count, pages)
        print(f"loaded {spec.key}: {page_count} pages, OCR gate passed")
    return loaded


def section_ref_path(section: SectionSpec) -> Path:
    return SECTIONS_ROOT / f"{section.slug}.md"


def source_ref_path(source: SourceSpec) -> Path:
    return SOURCE_EXTRACTS_ROOT / f"{source.key}.md"


def theme_ref_path(theme: ThemeSpec) -> Path:
    return THEMES_ROOT / f"{theme.slug}.md"


def skill_path(skill_slug: str) -> Path:
    return SKILLS_ROOT / skill_slug / "SKILL.md"


def rel(path: Path) -> str:
    return str(path.relative_to(PLUGIN_ROOT))


def render_source_extract(loaded: LoadedSource) -> str:
    spec = loaded.spec
    lines = [
        render_frontmatter(
            {
                "title": f"{spec.title} Source Extract",
                "slug": spec.key,
                "kind": "source-extract",
                "source_key": spec.key,
                "source_role": spec.role,
                "source_pdf": str(loaded.path),
                "source_pdf_sha256": loaded.sha256,
                "pdf_pages": loaded.page_count,
                "build_script": str(Path(__file__).resolve()),
            }
        ),
        "",
        f"# Source Extract: {spec.title}",
        "",
        f"Role: `{spec.role}`.",
        "",
        f"Source PDF: `{loaded.path}`",
        "",
        f"Source SHA256: `{loaded.sha256}`",
        "",
        f"Pages: {loaded.page_count}",
        "",
        f"Scope: {spec.summary}.",
        "",
    ]
    for page_number in range(1, loaded.page_count + 1):
        page_text = loaded.pages[page_number]
        lines.extend(
            [
                f"## PDF Page {page_number}",
                "",
                page_text if page_text else "[No text extracted on this page.]",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def render_section(section: SectionSpec, learning: LoadedSource) -> str:
    lines = [
        render_frontmatter(
            {
                "title": section.display_title,
                "slug": section.slug,
                "kind": section.kind,
                "source_key": learning.spec.key,
                "source_title": learning.spec.title,
                "source_pdf": str(learning.path),
                "source_pdf_sha256": learning.sha256,
                "pdf_page_start": section.pdf_start,
                "pdf_page_end": section.pdf_end,
                "toc_page_start": section.toc_start,
                "source_extract": rel(source_ref_path(learning.spec)),
                "build_script": str(Path(__file__).resolve()),
            }
        ),
        "",
        f"# {section.display_title}",
        "",
        f"Source: `{learning.spec.title}`.",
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
            f"Full source extract: [{learning.spec.title}](../sources/{learning.spec.key}.md).",
            "",
        ]
    )
    for page_number in range(section.pdf_start, section.pdf_end + 1):
        lines.extend(
            [
                f"## PDF Page {page_number}",
                "",
                learning.pages[page_number] if learning.pages[page_number] else "[No text extracted on this page.]",
                "",
            ]
        )
    return "\n".join(lines).rstrip() + "\n"


def score_page(text: str, query_terms: tuple[str, ...]) -> int:
    lower = text.lower()
    score = 0
    for term in query_terms:
        needle = term.lower()
        weight = max(1, len(needle.split()))
        score += lower.count(needle) * weight
    return score


def compute_theme_hits(
    theme: ThemeSpec,
    loaded_sources: dict[str, LoadedSource],
    per_source_limit: int = 8,
) -> dict[str, list[dict[str, int]]]:
    refs: dict[str, list[dict[str, int]]] = {}
    for key, loaded in loaded_sources.items():
        scored: list[tuple[int, int]] = []
        for page_number, text in loaded.pages.items():
            if len(text) < 200:
                continue
            score = score_page(text, theme.query_terms)
            if score > 0:
                scored.append((score, page_number))
        top = sorted(scored, key=lambda item: (-item[0], item[1]))[:per_source_limit]
        refs[key] = [{"page": page, "score": score} for score, page in sorted(top, key=lambda item: item[1])]
    return refs


def render_theme(
    theme: ThemeSpec,
    loaded_sources: dict[str, LoadedSource],
    theme_hits: dict[str, list[dict[str, int]]],
) -> str:
    section_lookup = {section.key: section for section in SECTIONS}
    official_lookup = {source.key: source for source in OFFICIAL_SOURCES}
    lines = [
        render_frontmatter(
            {
                "title": theme.title,
                "slug": theme.slug,
                "kind": "theme",
                "keywords": list(theme.keywords),
                "section_keys": list(theme.section_keys),
                "source_keys": [source.key for source in SOURCES],
                "official_source_keys": list(theme.official_keys),
                "build_script": str(Path(__file__).resolve()),
            }
        ),
        "",
        f"# Theme: {theme.title}",
        "",
        theme.summary,
        "",
        "## Learning Go Spine Sections",
        "",
    ]
    for section_key in theme.section_keys:
        section = section_lookup[section_key]
        lines.append(
            f"- [{section.display_title}](../sections/{section.slug}.md) "
            f"(PDF {section.pdf_start}-{section.pdf_end})"
        )
    lines.extend(["", "## Suggested Local Source Pages", ""])
    for source in SOURCES:
        refs = theme_hits.get(source.key, [])
        lines.append(f"### {source.title}")
        lines.append("")
        lines.append(f"Source extract: [full extract](../sources/{source.key}.md).")
        if refs:
            lines.append("")
            for ref in refs:
                page = ref["page"]
                score = ref["score"]
                lines.append(f"- [PDF page {page}](../sources/{source.key}.md#pdf-page-{page}) (keyword score {score})")
        else:
            lines.append("")
            lines.append("- No high-signal keyword pages found by the v1 extractor.")
        lines.append("")
    lines.extend(["## Official Go References", ""])
    for official_key in theme.official_keys:
        official = official_lookup[official_key]
        lines.append(f"- [{official.title}]({official.url}) - {official.topic}")
    lines.extend(["", "## Keywords", ""])
    for keyword in theme.keywords:
        lines.append(f"- {keyword}")
    lines.extend(
        [
            "",
            "## Usage",
            "",
            "Use this theme to route broad Go questions. For exact local book text, continue into the linked chapter section or source extract pages. Official go.dev entries are URL catalog references, not vendored snapshots.",
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def render_index(
    loaded_sources: dict[str, LoadedSource],
    all_theme_hits: dict[str, dict[str, list[dict[str, int]]]],
) -> str:
    lines = [
        render_frontmatter(
            {
                "title": "Go Library Index",
                "slug": "library-index",
                "kind": "index",
                "plugin": PLUGIN_NAME,
                "version": PLUGIN_VERSION,
                "generated_on": CATALOG_DATE,
                "build_script": str(Path(__file__).resolve()),
            }
        ),
        "",
        "# Go Library Index",
        "",
        "Local Go reference plugin generated from pinned PDFs in `plugins/go-library/sources/`.",
        "",
        "Official go.dev material is represented as a URL catalog. The local build does not require network access.",
        "",
        "## Source Catalog",
        "",
    ]
    for source in SOURCES:
        loaded = loaded_sources[source.key]
        lines.extend(
            [
                f"### {source.title}",
                "",
                f"- Role: `{source.role}`",
                f"- Author: {source.author}",
                f"- Publisher/year: {source.publisher}, {source.year}",
                f"- PDF pages: {loaded.page_count}",
                f"- SHA256: `{loaded.sha256}`",
                f"- Extract: [references/sources/{source.key}.md](sources/{source.key}.md)",
                "",
            ]
        )

    lines.extend(["## Learning Go Chapter Spine", ""])
    for section in SECTIONS:
        lines.append(f"- [{section.display_title}](sections/{section.slug}.md): PDF {section.pdf_start}-{section.pdf_end}")

    lines.extend(["", "## Theme References", ""])
    for theme in THEMES:
        hit_count = sum(len(refs) for refs in all_theme_hits[theme.slug].values())
        lines.append(f"- [{theme.title}](themes/{theme.slug}.md): {hit_count} suggested source pages")

    lines.extend(["", "## Official Go URL Catalog", ""])
    for official in OFFICIAL_SOURCES:
        lines.append(f"- [{official.title}]({official.url}) - {official.topic}")

    lines.extend(
        [
            "",
            "## Skill Roots",
            "",
            "- `../skills/reference-navigation`",
            "- `../skills/index`",
            "- `../skills/ch*`, `../skills/front-matter`, `../skills/back-matter`",
            "- `../skills/theme-*`",
            "",
        ]
    )
    return "\n".join(lines).rstrip() + "\n"


def source_metadata(loaded: LoadedSource) -> dict[str, object]:
    spec = loaded.spec
    return {
        "key": spec.key,
        "role": spec.role,
        "title": spec.title,
        "author": spec.author,
        "publisher": spec.publisher,
        "year": spec.year,
        "path": str(loaded.path),
        "reference_path": rel(source_ref_path(spec)),
        "pages": loaded.page_count,
        "sha256": loaded.sha256,
        "summary": spec.summary,
    }


def section_metadata(section: SectionSpec) -> dict[str, object]:
    return {
        "key": section.key,
        "slug": section.slug,
        "display_title": section.display_title,
        "kind": section.kind,
        "source_key": "learning-go",
        "source_title": "Learning Go",
        "pdf_page_start": section.pdf_start,
        "pdf_page_end": section.pdf_end,
        "toc_page_start": section.toc_start,
        "summary": section.summary,
        "reference_path": rel(section_ref_path(section)),
        "skill_path": rel(skill_path(section.skill_slug)),
    }


def theme_metadata(
    theme: ThemeSpec,
    hits: dict[str, list[dict[str, int]]],
) -> dict[str, object]:
    return {
        "slug": theme.slug,
        "title": theme.title,
        "summary": theme.summary,
        "keywords": list(theme.keywords),
        "query_terms": list(theme.query_terms),
        "section_keys": list(theme.section_keys),
        "source_roles": [source.role for source in SOURCES],
        "source_refs": hits,
        "official_source_keys": list(theme.official_keys),
        "reference_path": rel(theme_ref_path(theme)),
        "skill_path": rel(skill_path(theme.skill_slug)),
    }


def render_library_json(
    loaded_sources: dict[str, LoadedSource],
    all_theme_hits: dict[str, dict[str, list[dict[str, int]]]],
) -> str:
    payload = {
        "plugin": {
            "name": PLUGIN_NAME,
            "version": PLUGIN_VERSION,
            "display_title": "Go Library",
            "description": "Local Go reference plugin built from pinned PDF sources plus official go.dev URL routing.",
        },
        "generated_on": CATALOG_DATE,
        "build_script": str(Path(__file__).resolve()),
        "sources": [source_metadata(loaded_sources[source.key]) for source in SOURCES],
        "official_sources": [
            {
                "key": source.key,
                "title": source.title,
                "topic": source.topic,
                "url": source.url,
                "retrieval_mode": "url-catalog-only",
                "retrieved_on": None,
                "cataloged_on": CATALOG_DATE,
            }
            for source in OFFICIAL_SOURCES
        ],
        "sections": [section_metadata(section) for section in SECTIONS],
        "themes": [theme_metadata(theme, all_theme_hits[theme.slug]) for theme in THEMES],
        "skills": {
            "navigation": {"reference-navigation": rel(skill_path("reference-navigation"))},
            "index": {"index": rel(skill_path("index"))},
            "sections": {section.skill_slug: rel(skill_path(section.skill_slug)) for section in SECTIONS},
            "themes": {theme.skill_slug: rel(skill_path(theme.skill_slug)) for theme in THEMES},
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def render_section_skill(section: SectionSpec) -> str:
    lines = [
        render_frontmatter(
            {
                "name": section.skill_slug,
                "description": f"Use when the user wants {section.short_title} from Learning Go or a narrow answer grounded in that section.",
            }
        ),
        "",
        f"# {section.display_title}",
        "",
        "Use this skill for requests that should stay grounded in this exact extracted section.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/sections/{section.slug}.md`",
        "- `../../references/index.md` only if you need to route elsewhere in the Go library",
        "",
        f"Section scope: {section.summary}.",
        "",
    ]
    return "\n".join(lines)


def render_theme_skill(theme: ThemeSpec) -> str:
    lines = [
        render_frontmatter(
            {
                "name": theme.skill_slug,
                "description": f"Use for broad Go questions about {theme.title.lower()} across local book extracts and official Go docs.",
            }
        ),
        "",
        f"# {theme.title}",
        "",
        "Use this skill for cross-cutting Go questions that span chapters or sources.",
        "",
        "Read these references in order:",
        "",
        f"- `../../references/themes/{theme.slug}.md`",
        "- `../../references/index.md` if you need the whole source catalog",
        "",
        f"Theme scope: {theme.summary}.",
        "",
    ]
    return "\n".join(lines)


def render_index_skill() -> str:
    return "\n".join(
        [
            "---",
            'name: "index"',
            'description: "Use when a request needs the Go Library source catalog, chapter spine, theme list, or generated metadata."',
            "---",
            "",
            "# Go Library Index",
            "",
            "Use this skill when the request is about navigating the whole local Go library plugin.",
            "",
            "Read these references in order:",
            "",
            "- `../../references/index.md`",
            "- `../../references/metadata/library.json` when exact generated paths or source hashes matter",
            "",
        ]
    )


def render_navigation_skill() -> str:
    lines = [
        "---",
        'name: "reference-navigation"',
        'description: "Use when a request broadly references Go and needs routing to the right local chapter, source extract, theme, or official go.dev URL."',
        "---",
        "",
        "# Go Reference Navigation",
        "",
        "Use this skill as the router for broad questions about the generated Go library.",
        "",
        "Read these references in order:",
        "",
        "- `../../references/index.md`",
        "- `../../references/themes/<theme>.md` for cross-source topic groupings",
        "- `../../references/sections/<section>.md` for authoritative Learning Go chapter text",
        "- `../../references/sources/<source>.md` when the theme points at exact pages in an overlay source",
        "",
        "Available theme references:",
        "",
    ]
    for theme in THEMES:
        lines.append(f"- `../../references/themes/{theme.slug}.md`")
    lines.extend(["", "Available section references:", ""])
    for section in SECTIONS:
        lines.append(f"- `../../references/sections/{section.slug}.md`")
    lines.append("")
    return "\n".join(lines)


def clean_generated_outputs() -> None:
    for path in (REFERENCES_ROOT, SKILLS_ROOT):
        if path.exists():
            shutil.rmtree(path)
    for path in (SOURCE_EXTRACTS_ROOT, SECTIONS_ROOT, THEMES_ROOT, METADATA_ROOT, SKILLS_ROOT):
        path.mkdir(parents=True, exist_ok=True)


def generate(loaded_sources: dict[str, LoadedSource]) -> None:
    all_theme_hits = {theme.slug: compute_theme_hits(theme, loaded_sources) for theme in THEMES}
    clean_generated_outputs()

    for source in SOURCES:
        loaded = loaded_sources[source.key]
        write_text(source_ref_path(source), render_source_extract(loaded))

    learning = loaded_sources["learning-go"]
    for section in SECTIONS:
        write_text(section_ref_path(section), render_section(section, learning))
        write_text(skill_path(section.skill_slug), render_section_skill(section))

    for theme in THEMES:
        write_text(theme_ref_path(theme), render_theme(theme, loaded_sources, all_theme_hits[theme.slug]))
        write_text(skill_path(theme.skill_slug), render_theme_skill(theme))

    write_text(REFERENCES_ROOT / "index.md", render_index(loaded_sources, all_theme_hits))
    write_text(METADATA_ROOT / "library.json", render_library_json(loaded_sources, all_theme_hits))
    write_text(skill_path("index"), render_index_skill())
    write_text(skill_path("reference-navigation"), render_navigation_skill())


def validate_generated() -> None:
    required_paths = [
        PLUGIN_ROOT / ".codex-plugin" / "plugin.json",
        REFERENCES_ROOT / "index.md",
        METADATA_ROOT / "library.json",
        skill_path("index"),
        skill_path("reference-navigation"),
    ]
    required_paths.extend(source_ref_path(source) for source in SOURCES)
    required_paths.extend(section_ref_path(section) for section in SECTIONS)
    required_paths.extend(theme_ref_path(theme) for theme in THEMES)
    required_paths.extend(skill_path(section.skill_slug) for section in SECTIONS)
    required_paths.extend(skill_path(theme.skill_slug) for theme in THEMES)
    missing = [path for path in required_paths if not path.exists()]
    if missing:
        raise RuntimeError("Missing generated files:\n" + "\n".join(str(path) for path in missing))

    skill_slugs = ["index", "reference-navigation"]
    skill_slugs.extend(section.skill_slug for section in SECTIONS)
    skill_slugs.extend(theme.skill_slug for theme in THEMES)
    too_long = [f"{PLUGIN_NAME}:{slug}" for slug in skill_slugs if len(f"{PLUGIN_NAME}:{slug}") > 64]
    if too_long:
        raise RuntimeError("Generated skill names exceed 64 characters:\n" + "\n".join(too_long))

    manifest = json.loads((PLUGIN_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    if manifest.get("name") != PLUGIN_NAME:
        raise RuntimeError(f"plugin.json name mismatch: expected {PLUGIN_NAME}, got {manifest.get('name')}")
    if manifest.get("skills") != "./skills/":
        raise RuntimeError("plugin.json must point skills to ./skills/")

    metadata = json.loads((METADATA_ROOT / "library.json").read_text(encoding="utf-8"))
    if len(metadata["sources"]) != len(SOURCES):
        raise RuntimeError("metadata source count mismatch")
    if len(metadata["sections"]) != len(SECTIONS):
        raise RuntimeError("metadata section count mismatch")
    if len(metadata["themes"]) != len(THEMES):
        raise RuntimeError("metadata theme count mismatch")


def main() -> int:
    try:
        loaded_sources = load_sources()
        generate(loaded_sources)
        validate_generated()
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        f"generated {len(SOURCES)} source extracts, {len(SECTIONS)} sections, "
        f"{len(THEMES)} themes, and {len(list(SKILLS_ROOT.glob('*/SKILL.md')))} skills"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
