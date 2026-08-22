"""Deterministic, GitHub-safe SVG panels for the bilingual profile README."""

from __future__ import annotations

from html import escape
import json
from pathlib import Path
import re


WIDTH = 720
# System tokens: restrained EVA palette. Green is an interaction/state accent only;
# violet builds depth; sans-serif names things, monospace labels the system.
PALETTE = {
    "ink": "#07050c",
    "surface": "#120c22",
    "raised": "#1a1230",
    "violet": "#7d45ff",
    "violet_text": "#cfc2f5",
    "violet_dim": "#3a2a5e",
    "green": "#a6ff00",
}

MONO = "ui-monospace, SFMono-Regular, Menlo, monospace"
SANS = "ui-sans-serif, system-ui, sans-serif"
# Shared structural grid: main column starts x=24, metadata column x=476, separator hairline x=468.
GUTTER_X = 24
META_X = 476
META_RULE_X = 468

PROJECTS = (
    {
        "name": "JAJAJA",
        "slug": "jajaja",
        "url": "https://github.com/DannyBaanks/JAJAJA",
        "es": "Lenguaje de reescritura unario cuyo alfabeto son repeticiones de ja, Turing-completo y acompañado de una prueba ejecutable.",
        "en": "A unary rewriting language whose alphabet is repetitions of ja, Turing-complete and accompanied by an executable proof.",
        "tag": "PYTHON · REESCRITURA · SEMÁNTICA",
    },
    {
        "name": "Autobolge",
        "slug": "autobolge",
        "url": "https://github.com/DannyBaanks/Autobolge",
        "es": "Sintetizador relacional para Malbolge que ejecuta cada candidato y verifica casos explícitos de entrada y salida.",
        "en": "A relational synthesizer for Malbolge that executes each candidate and verifies explicit input and output cases.",
        "tag": "PYTHON · ZIG · SÍNTESIS",
    },
    {
        "name": "MEOW-ENGINE",
        "slug": "meow-engine",
        "url": "https://github.com/DannyBaanks/MEOW-ENGINE",
        "es": "Una misma especificación ejecutada sobre múltiples lenguajes y sustratos para observar qué comportamiento permanece invariante.",
        "en": "One specification executed across multiple languages and substrates to observe which behavior remains invariant.",
        "tag": "SISTEMAS MULTILENGUAJE · EQUIVALENCIA",
    },
    {
        "name": "Malbolge-Translator",
        "slug": "malbolge-translator",
        "url": "https://github.com/DannyBaanks/Malbolge-Translator",
        "es": "Toolkit experimental de traducción y síntesis de programas Malbolge con verificación de la salida producida.",
        "en": "An experimental toolkit for translating and synthesizing Malbolge programs, with verification of the produced output.",
        "tag": "PYTHON · MALBOLGE · SÍNTESIS",
    },
    {
        "name": "Malbolge-Engine",
        "slug": "malbolge-engine",
        "url": "https://github.com/DannyBaanks/Malbolge-Engine",
        "es": "Intérprete independiente en C disponible como CLI, servidor JSONL y librería embebible sin dependencias.",
        "en": "An independent C interpreter available as a CLI, JSONL server, and dependency-free embeddable library.",
        "tag": "C · RUNTIME · JSONL",
    },
    {
        "name": "Walbolge",
        "slug": "walbolge",
        "url": "https://github.com/DannyBaanks/Walbolge",
        "es": "Instrumentación estructural de ejecución Malbolge con evidencia reproducible del quine de Lutter.",
        "en": "Structural instrumentation of Malbolge execution with reproducible evidence of Lutter's quine.",
        "tag": "PYTHON · INSTRUMENTACIÓN · ANÁLISIS",
    },
)

RESEARCH_LINKS = (
    {"name": "FLOW", "slug": "flow", "url": "https://github.com/DannyBaanks/FLOW"},
    {"name": "H1", "slug": "h1", "url": "https://github.com/DannyBaanks/H1_hostile_language"},
    {"name": "intent-lang", "slug": "intent-lang", "url": "https://github.com/DannyBaanks/intent-lang"},
    {"name": "malbolge-differential", "slug": "malbolge-differential", "url": "https://github.com/DannyBaanks/malbolge-differential"},
)


LOCALIZED = {
    "es": {
        "operating": {
            "title": "SISTEMAS EN EJECUCIÓN",
            "kicker": "OPERATING MODEL / 01",
            "lines": (
                "Lenguajes experimentales, runtimes y sistemas computacionales.",
                "Trabajo con representación, ejecución y comportamiento observable.",
                "Lo raro no es decoración: se convierte en experimento ejecutable.",
            ),
            "method": "PREGUNTA → EXPERIMENTO EJECUTABLE → EVIDENCIA → SIGUIENTE PREGUNTA.",
        },
        "signal": {
            "title": "SEÑAL EJECUTABLE",
            "kicker": "NIGHT SECTOR / VERIFIED AUDIO",
            "lines": (
                "BEAT source → audio original verificable → signal trace.",
                "FLOW real → execution trace → GIF derivado de la traza.",
                "23.73 s · mono PCM · 44.1 kHz · sin autoplay.",
            ),
            "button": "▶ REPRODUCIR SEÑAL",
        },
        "research": {
            "title": "INVESTIGACIÓN Y EXPERIMENTOS",
            "kicker": "RESEARCH / 04",
            "lines": (
                "FLOW · H1 · intent-lang · malbolge-differential · herramientas.",
                "Representaciones inusuales, ejecución diferencial e instrumentación.",
                "Los resultados negativos, divergencias y afirmaciones sin soporte",
                "se documentan junto a las ejecuciones exitosas.",
            ),
        },
        "public-work": {
            "title": "TRABAJO PÚBLICO",
            "kicker": "MAP / 05",
            "lines": (
                "Lenguajes y semántica → JAJAJA · H1 · intent-lang",
                "Malbolge → Autobolge · Translator · Engine · Walbolge",
                "Sistemas multi-sustrato → MEOW-ENGINE",
                "Representaciones inusuales → FLOW",
            ),
        },
        "tools-footer": {
            "title": "ÁREAS / HERRAMIENTAS",
            "kicker": "TOOLCHAIN / 06",
            "lines": (
                "Lenguajes · runtimes · síntesis de programas · instrumentación",
                "Python · C · Zig · Rust · TypeScript · sistemas gráficos",
                "GitHub → github.com/DannyBaanks",
            ),
        },
        "projects_tab_title": "PROYECTOS SELECCIONADOS",
    },
    "en": {
        "operating": {
            "title": "SYSTEMS IN EXECUTION",
            "kicker": "OPERATING MODEL / 01",
            "lines": (
                "Experimental languages, runtimes and computational systems.",
                "I work with representation, execution and observable behavior.",
                "The unusual is not decoration: it becomes an executable experiment.",
            ),
            "method": "QUESTION → EXECUTABLE EXPERIMENT → EVIDENCE → NEXT QUESTION.",
        },
        "signal": {
            "title": "EXECUTABLE SIGNAL",
            "kicker": "NIGHT SECTOR / VERIFIED AUDIO",
            "lines": (
                "BEAT source → verifiable original audio → signal trace.",
                "Real FLOW → execution trace → GIF derived from the trace.",
                "23.73 s · mono PCM · 44.1 kHz · no autoplay.",
            ),
            "button": "▶ PLAY SIGNAL",
        },
        "research": {
            "title": "RESEARCH & EXPERIMENTS",
            "kicker": "RESEARCH / 04",
            "lines": (
                "FLOW · H1 · intent-lang · malbolge-differential · tools.",
                "Unusual representations, differential execution and instrumentation.",
                "Negative results, divergences and unsupported claims are documented",
                "alongside successful runs.",
            ),
        },
        "public-work": {
            "title": "PUBLIC WORK",
            "kicker": "MAP / 05",
            "lines": (
                "Languages & semantics → JAJAJA · H1 · intent-lang",
                "Malbolge → Autobolge · Translator · Engine · Walbolge",
                "Cross-language systems → MEOW-ENGINE",
                "Unusual representations → FLOW",
            ),
        },
        "tools-footer": {
            "title": "AREAS / TOOLCHAIN",
            "kicker": "TOOLCHAIN / 06",
            "lines": (
                "Languages · runtimes · program synthesis · instrumentation",
                "Python · C · Zig · Rust · TypeScript · graphic systems",
                "GitHub → github.com/DannyBaanks",
            ),
        },
        "projects_tab_title": "SELECTED PROJECTS",
    },
}


def _verified_duration_label() -> str:
    metadata_path = Path(__file__).resolve().parents[2] / "tracks" / "night-sector" / "build" / "beat.execution.json"
    try:
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        return f"{float(metadata['duration_seconds']):.2f} s"
    except (FileNotFoundError, KeyError, TypeError, ValueError, json.JSONDecodeError):
        return "23.73 s"


def _svg_text(x: int, y: int, value: str, size: int, fill: str, *, weight: int = 500, family: str = MONO) -> str:
    return (
        f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}">{escape(value)}</text>'
    )


def _wrap(value: str, width: int = 58) -> tuple[str, ...]:
    words = value.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return tuple(lines)


def _document(title: str, description: str, height: int, body: str) -> str:
    """One fixed-width SVG document with the shared two-column grid baseline."""
    return "\n".join(
        (
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">',
            f"  <title id=\"title\">{escape(title)}</title>",
            f"  <desc id=\"desc\">{escape(description)}</desc>",
            body,
            "</svg>",
            "",
        )
    )


def _hairline(x1: int, y: int, x2: int, color: str | None = None) -> str:
    return f'  <line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{color or PALETTE["violet_dim"]}" stroke-width="1"/>'


def _meta_column(lines: tuple[str, ...], *, y_start: int = 40, step: int = 20) -> str:
    """Right-side system coordinates/metadata column with a shared vertical hairline."""
    pieces = [f'  <line x1="{META_RULE_X}" y1="34" x2="{META_RULE_X}" y2="218" stroke="{PALETTE["violet_dim"]}" stroke-width="1"/>']
    for index, line in enumerate(lines):
        pieces.append(_svg_text(META_X, y_start + index * step, line, 10, PALETTE["violet_dim"], weight=500))
    return "\n".join(pieces)


def _masthead(locale: str) -> str:
    nav_es = "ESPAÑOL" if locale == "es" else "ENGLISH"
    nav_en = "ENGLISH" if locale == "es" else "ESPAÑOL"
    pieces = [
        f'  <rect width="{WIDTH}" height="236" fill="{PALETTE["ink"]}"/>',
        _svg_text(GUTTER_X, 96, "▮", 34, PALETTE["green"], weight=700, family=SANS),
        _svg_text(46, 98, "DANNY BANKS", 40, PALETTE["violet_text"], weight=700, family=SANS),
        _svg_text(46, 128, "EXPERIMENTAL LANGUAGES, RUNTIMES & SYSTEMS", 13, PALETTE["green"], weight=700),
        _svg_text(46, 150, "REPRESENTATION · EXECUTION · BEHAVIOR", 13, PALETTE["violet_text"], weight=500),
        _svg_text(46, 174, "Evidence before narrative. Jajaja :P", 13, PALETTE["violet_text"], weight=700),
        _meta_column(("PROFILE / 00", "LAB: PROFILE-SIGNAL", "MODE: PUBLIC", "LANG: ES · EN")),
        f'  <rect x="{GUTTER_X}" y="214" width="672" height="2" fill="{PALETTE["green"]}"/>',
        _svg_text(GUTTER_X, 230, f"[ {nav_es} ]", 11, PALETTE["green"], weight=700),
        _svg_text(108, 230, f"[ {nav_en} ]", 11, PALETTE["violet_text"], weight=700),
        _svg_text(472, 230, "DANNYBAANKS / PROFILE-01", 10, PALETTE["violet_dim"], weight=500),
    ]
    return _document("Danny Banks profile identity", "Editorial masthead with system coordinates and the evidence-first statement.", 236, "\n".join(pieces))


def _tab(locale: str, key: str, title: str, description: str) -> str:
    hint = "TOCA PARA ABRIR" if locale == "es" else "TAP TO OPEN"
    pieces = [
        f'  <rect width="{WIDTH}" height="64" fill="{PALETTE["ink"]}"/>',
        _svg_text(GUTTER_X, 42, key, 16, PALETTE["violet_text"], weight=700, family=MONO),
        _svg_text(72, 42, title, 15, PALETTE["violet_text"], weight=700, family=SANS),
        _svg_text(604, 42, hint, 9, PALETTE["violet_dim"], weight=500, family=MONO),
        _svg_text(676, 42, "▾", 16, PALETTE["green"], weight=700, family=MONO),
        _hairline(GUTTER_X, 63, WIDTH - GUTTER_X),
    ]
    return _document(title, description, 64, "\n".join(pieces))


def _content_panel(title: str, kicker: str, lines: tuple[str, ...], *, description: str, meta: tuple[str, ...], method: str | None = None, button: str | None = None) -> str:
    height = 272 if method else 248 if button else 226
    pieces = [
        f'  <rect width="{WIDTH}" height="{height}" fill="{PALETTE["ink"]}"/>',
        _svg_text(GUTTER_X, 30, kicker, 10, PALETTE["green"], weight=700, family=MONO),
        _svg_text(GUTTER_X, 68, title, 22, PALETTE["violet_text"], weight=700, family=SANS),
        _hairline(GUTTER_X, 88, 468),
        ]
    y = 122
    for line in lines:
        pieces.append(_svg_text(GUTTER_X, y, line, 14, PALETTE["violet_text"], weight=400, family=MONO))
        y += 30
    if method:
        pieces.extend(
            (
                f'  <rect x="{GUTTER_X}" y="{y - 4}" width="408" height="40" fill="{PALETTE["surface"]}" stroke="{PALETTE["green"]}" stroke-width="1"/>',
                _svg_text(GUTTER_X + 12, y + 17, method, 11, PALETTE["green"], weight=700, family=MONO),
            )
        )
    if button:
        pieces.extend(
            (
                f'  <rect x="{GUTTER_X}" y="{y - 4}" width="180" height="38" fill="{PALETTE["green"]}"/>',
                _svg_text(GUTTER_X + 16, y + 16, button, 12, PALETTE["ink"], weight=700, family=MONO),
                _svg_text(232, y + 16, "TRACE-DERIVED / STATIC WAV", 10, PALETTE["green"], weight=700, family=MONO),
            )
        )
    pieces.append(_meta_column(meta))
    return _document(title, description, height, "\n".join(pieces))


def _card(locale: str, index: str, project: dict[str, str]) -> str:
    pieces = [
        f'  <rect width="{WIDTH}" height="192" fill="{PALETTE["ink"]}"/>',
        _svg_text(GUTTER_X, 40, index, 12, PALETTE["green"], weight=700, family=MONO),
        _svg_text(64, 44, project["name"], 24, PALETTE["violet_text"], weight=700, family=SANS),
        _svg_text(64, 78, project["tag"], 10, PALETTE["green"], weight=700, family=MONO),
        _hairline(GUTTER_X, 94, 468),
        ]
    for index, line in enumerate(_wrap(project[locale], 58)):
        pieces.append(_svg_text(GUTTER_X, 120 + index * 22, line, 13, PALETTE["violet_text"], weight=400, family=MONO))
    pieces.append(_svg_text(588, 172, "OPEN →", 11, PALETTE["green"], weight=700, family=MONO))
    return _document(project["name"], f"{project['name']} selected project card.", 192, "\n".join(pieces))


def _chip(name: str, kicker: str, description: str) -> str:
    pieces = [
        f'  <rect width="{WIDTH}" height="80" fill="{PALETTE["ink"]}"/>',
        _svg_text(GUTTER_X, 48, "→", 16, PALETTE["green"], weight=700, family=MONO),
        _svg_text(56, 48, name, 18, PALETTE["violet_text"], weight=700, family=SANS),
        _svg_text(640, 48, "OPEN", 10, PALETTE["violet_dim"], weight=500, family=MONO),
        _hairline(GUTTER_X, 78, WIDTH - GUTTER_X),
    ]
    return _document(name, description, 80, "\n".join(pieces))


def _work_map(locale: str) -> str:
    rows = (
        ("LANGUAGES / SEMANTICS", "JAJAJA · H1 · intent-lang"),
        ("MALBOLGE", "Autobolge · Translator · Engine · Walbolge"),
        ("CROSS-LANGUAGE SYSTEMS", "MEOW-ENGINE"),
        ("UNUSUAL REPRESENTATIONS", "FLOW"),
    )
    pieces = [
        f'  <rect width="{WIDTH}" height="330" fill="{PALETTE["ink"]}"/>',
        _svg_text(GUTTER_X, 30, "MAP / 05", 10, PALETTE["green"], weight=700, family=MONO),
        _svg_text(GUTTER_X, 68, "TRABAJO PÚBLICO" if locale == "es" else "PUBLIC WORK", 22, PALETTE["violet_text"], weight=700, family=SANS),
        _hairline(GUTTER_X, 88, 468),
        ]
    y = 126
    for label, items in rows:
        pieces.append(_svg_text(GUTTER_X, y, label, 11, PALETTE["green"], weight=700, family=MONO))
        pieces.append(_svg_text(252, y, items, 14, PALETTE["violet_text"], weight=400, family=MONO))
        y += 50
    pieces.append(_meta_column(("MAP / PM-05", "NODES: 9", "DOMAINS: 4", "EDGE: FLOW")))
    return _document("Public work map", "Categorized public repositories map.", 330, "\n".join(pieces))


def _toolchain(locale: str) -> str:
    domains = ("Languages · runtimes · program synthesis · instrumentation",)
    stack = ("Python · C · Zig · Rust · TypeScript · graphics systems",)
    pieces = [
        f'  <rect width="{WIDTH}" height="230" fill="{PALETTE["ink"]}"/>',
        _svg_text(GUTTER_X, 30, "TOOLCHAIN / 06", 10, PALETTE["green"], weight=700, family=MONO),
        _svg_text(GUTTER_X, 68, "ÁREAS / HERRAMIENTAS" if locale == "es" else "AREAS / TOOLCHAIN", 22, PALETTE["violet_text"], weight=700, family=SANS),
        _hairline(GUTTER_X, 88, 468),
        _svg_text(GUTTER_X, 130, "DOMAINS", 11, PALETTE["green"], weight=700, family=MONO),
        _svg_text(180, 130, domains[0], 14, PALETTE["violet_text"], weight=400, family=MONO),
        _svg_text(GUTTER_X, 176, "STACK", 11, PALETTE["green"], weight=700, family=MONO),
        _svg_text(180, 176, stack[0], 14, PALETTE["violet_text"], weight=400, family=MONO),
        _meta_column(("TOOLCHAIN / TC-06", "STACK: NATIVE", "GIT: GH-CLI", "MODE: PUBLIC")),
    ]
    return _document("Areas and toolchain", "Domains and technical stack as an editorial toolchain.", 230, "\n".join(pieces))


def _footer() -> str:
    pieces = [
        f'  <rect width="{WIDTH}" height="96" fill="{PALETTE["ink"]}"/>',
        _hairline(GUTTER_X, 18, WIDTH - GUTTER_X),
        _svg_text(GUTTER_X, 52, "RECURSIVE SELF-REFERENCE", 10, PALETTE["green"], weight=700, family=MONO),
        _svg_text(GUTTER_X, 76, "github.com/DannyBaanks", 14, PALETTE["violet_text"], weight=700, family=SANS),
        _svg_text(668, 74, "↻", 20, PALETTE["green"], weight=700, family=MONO),
    ]
    return _document("GitHub profile self-link", "Recursive self-reference footer linking to the profile itself.", 96, "\n".join(pieces))


def scan_for_red_family(svg_text: str) -> tuple[str, ...]:
    """Return red-family colour tokens, rejecting names and dominant red hues."""
    findings: list[str] = []
    if re.search(r"(?<![A-Za-z])red(?![A-Za-z])", svg_text, re.IGNORECASE):
        findings.append("red")
    for token in re.findall(r"#[0-9a-fA-F]{3,8}\b", svg_text):
        rgb = _hex_to_rgb(token)
        if rgb is not None and _is_red_dominant(rgb):
            findings.append(token)
    for token in re.findall(r"rgb\(\s*([^)]+)\)", svg_text, re.IGNORECASE):
        channels = [part.strip() for part in token.split(",")]
        if len(channels) == 3 and all(part.isdigit() for part in channels):
            if _is_red_dominant(tuple(int(part) for part in channels)):
                findings.append(f"rgb({token})")
    for token in re.findall(r"hsl\(\s*([-+]?\d+(?:\.\d+)?)", svg_text, re.IGNORECASE):
        hue = float(token) % 360
        if hue <= 20 or hue >= 340:
            findings.append(f"hsl({token})")
    return tuple(findings)


def _hex_to_rgb(token: str) -> tuple[int, int, int] | None:
    value = token[1:]
    if len(value) in (3, 4):
        value = "".join(char * 2 for char in value[:3])
    elif len(value) in (6, 8):
        value = value[:6]
    else:
        return None
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def _is_red_dominant(rgb: tuple[int, int, int]) -> bool:
    red, green, blue = rgb
    return red >= 128 and red > green * 1.35 and red > blue * 1.35


def build_profile_visuals(output_dir: Path) -> tuple[Path, ...]:
    """Write the complete stable SVG bundle and return paths in deterministic order."""
    for stale in output_dir.rglob("*.svg") if output_dir.exists() else ():
        stale.unlink()
    documents: dict[str, str] = {
        "common/hero.svg": _masthead("es"),
        "common/github-footer.svg": _footer(),
    }
    duration_label = _verified_duration_label()
    for locale, copy in LOCALIZED.items():
        documents[f"{locale}/operating.svg"] = _content_panel(
            copy["operating"]["title"], copy["operating"]["kicker"], copy["operating"]["lines"],
            description="Operating model and evidence-first working method.",
            meta=("MODEL / OP-01", "METHOD: EVIDENCE-FIRST", "STACK: LABS", "MODE: PUBLIC"),
            method=copy["operating"]["method"],
        )
        signal_lines = (*copy["signal"]["lines"][:2], f"{duration_label} · mono PCM · 44.1 kHz · {'sin autoplay' if locale == 'es' else 'no autoplay'}.")
        documents[f"{locale}/signal.svg"] = _content_panel(
            copy["signal"]["title"], copy["signal"]["kicker"], signal_lines,
            description="Verified Night Sector audio evidence with static playback link label.",
            meta=("SIGNAL / NS-01", "SRC: BEAT → FLOW", "OUT: GIF · WAV", "AUDIO: STATIC"),
            button=copy["signal"]["button"],
        )
        documents[f"{locale}/research.svg"] = _content_panel(
            copy["research"]["title"], copy["research"]["kicker"], copy["research"]["lines"],
            description="Research panel documenting both successful and negative experimental results.",
            meta=("RESEARCH / RS-01", "DOC: NEGATIVE RESULTS", "TOOLS: INSTRUMENTATION", "SRC: OPEN"),
        )
        documents[f"{locale}/public-work.svg"] = _work_map(locale)
        documents[f"{locale}/tools-footer.svg"] = _toolchain(locale)
        for index, project in enumerate(PROJECTS, start=1):
            documents[f"{locale}/card-{project['slug']}.svg"] = _card(locale, f"{index:02d}", project)
        for link in RESEARCH_LINKS:
            description = f"Research link to the {link['name']} repository."
            documents[f"{locale}/chip-{link['slug']}.svg"] = _chip(link["name"], "RESEARCH / LINK", description)
        tabs = {
            "01": (copy["projects_tab_title"], "Selected projects section with six linked repository cards."),
            "02": (copy["research"]["title"], "Research section with linked repositories and negative results evidence."),
            "03": ("MAPA Y HERRAMIENTAS" if locale == "es" else "MAP & TOOLCHAIN", "Public work map and toolchain section."),
        }
        for key, (title, description) in tabs.items():
            documents[f"{locale}/tab-{key}.svg"] = _tab(locale, key, title, description)

    paths: list[Path] = []
    for relative in sorted(documents):
        destination = output_dir / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(documents[relative], encoding="utf-8", newline="\n")
        paths.append(destination)
    return tuple(paths)
