"""Deterministic, GitHub-safe SVG panels for the bilingual profile README."""

from __future__ import annotations

from html import escape
import json
from pathlib import Path
import re


WIDTH = 720
PALETTE = {
    "ink": "#08060d",
    "purple": "#21143f",
    "violet": "#7d45ff",
    "violet_light": "#ddd0ff",
    "violet_dim": "#503184",
    "green": "#a6ff00",
}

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


def _svg_text(x: int, y: int, value: str, size: int, fill: str, *, weight: int = 500, family: str = "ui-monospace, SFMono-Regular, Menlo, monospace") -> str:
    return (
        f'<text x="{x}" y="{y}" fill="{fill}" font-family="{family}" '
        f'font-size="{size}" font-weight="{weight}">{escape(value)}</text>'
    )


def _wrap(value: str, width: int = 82) -> tuple[str, ...]:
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
    """Return one fixed-width SVG document with the shared energy rail."""
    return "\n".join(
        (
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="title desc" width="{WIDTH}" height="{height}" viewBox="0 0 {WIDTH} {height}">',
            f"  <title id=\"title\">{escape(title)}</title>",
            f"  <desc id=\"desc\">{escape(description)}</desc>",
            "  <defs>",
            '    <linearGradient id="energy-rail" x1="0" y1="0" x2="0" y2="1">',
            f'      <stop offset="0%" stop-color="{PALETTE["green"]}"/>',
            f'      <stop offset="52%" stop-color="{PALETTE["violet"]}"/>',
            f'      <stop offset="100%" stop-color="{PALETTE["green"]}"/>',
            "    </linearGradient>",
            "  </defs>",
            f'  <rect width="{WIDTH}" height="{height}" fill="{PALETTE["ink"]}"/>',
            f'  <rect data-role="energy-rail" width="11" height="{height}" fill="url(#energy-rail)"/>',
            f'  <rect x="22" y="1" width="697" height="{height - 2}" fill="{PALETTE["purple"]}" fill-opacity="0.52" stroke="{PALETTE["violet_dim"]}"/>',
            body,
            "</svg>",
            "",
        )
    )


def _section_panel(title: str, kicker: str, lines: tuple[str, ...], *, description: str, method: str | None = None, button: str | None = None) -> str:
    height = 264 if method else 242 if button else 226
    pieces = [
        f'  <path d="M35 45 H685" stroke="{PALETTE["violet_dim"]}" stroke-width="1"/>',
        _svg_text(43, 28, kicker, 11, PALETTE["green"], weight=700),
        _svg_text(43, 70, title, 24, PALETTE["violet_light"], weight=700),
    ]
    y = 105
    for line in lines:
        pieces.append(_svg_text(43, y, line, 15, PALETTE["violet_light"]))
        y += 28
    if method:
        pieces.extend(
            (
                f'  <rect x="43" y="{y + 4}" width="632" height="37" fill="{PALETTE["ink"]}" stroke="{PALETTE["green"]}" stroke-width="1"/>',
                _svg_text(55, y + 28, method, 12, PALETTE["green"], weight=700),
            )
        )
    if button:
        pieces.extend(
            (
                f'  <rect x="43" y="{y + 2}" width="210" height="35" fill="{PALETTE["green"]}"/>',
                _svg_text(57, y + 25, button, 13, PALETTE["ink"], weight=700),
                _svg_text(278, y + 25, "TRACE-DERIVED / STATIC WAV", 12, PALETTE["green"], weight=700),
            )
        )
    return _document(title, description, height, "\n".join(pieces))


def _hero() -> str:
    body = "\n".join(
        (
            f'  <rect x="43" y="39" width="116" height="116" fill="{PALETTE["green"]}"/>',
            _svg_text(57, 111, "DB", 48, PALETTE["ink"], weight=700, family="ui-sans-serif, system-ui, sans-serif"),
            _svg_text(185, 54, "DANNY BANKS", 32, PALETTE["violet_light"], weight=700, family="ui-sans-serif, system-ui, sans-serif"),
            _svg_text(185, 83, "EXPERIMENTAL LANGUAGES, RUNTIMES & SYSTEMS", 13, PALETTE["green"], weight=700),
            _svg_text(185, 108, "REPRESENTATION · EXECUTION · BEHAVIOR", 13, PALETTE["violet_light"], weight=700),
            _svg_text(185, 137, "Evidence before narrative. Jajaja :P", 13, PALETTE["violet_light"]),
            f'  <path d="M43 180 H675" stroke="{PALETTE["violet_dim"]}" stroke-width="1"/>',
            _svg_text(43, 211, "[ ESPAÑOL ]", 12, PALETTE["green"], weight=700),
            _svg_text(180, 211, "[ ENGLISH ]", 12, PALETTE["violet_light"], weight=700),
            _svg_text(474, 211, "DANNYBAANKS / PROFILE", 11, PALETTE["violet_light"], weight=700),
        )
    )
    return _document("Danny Banks profile identity", "Identity panel with language navigation and the profile's evidence-first statement.", 238, body)


def _card(locale: str, project: dict[str, str]) -> str:
    description = f"{project['name']} selected project card."
    pieces = [
        _svg_text(43, 31, project["tag"], 10, PALETTE["green"], weight=700),
        _svg_text(43, 79, project["name"], 29, PALETTE["violet_light"], weight=700, family="ui-sans-serif, system-ui, sans-serif"),
        f'  <path d="M43 97 H675" stroke="{PALETTE["violet_dim"]}" stroke-width="1"/>',
    ]
    for index, line in enumerate(_wrap(project[locale])):
        pieces.append(_svg_text(43, 128 + index * 24, line, 12, PALETTE["violet_light"]))
    pieces.append(_svg_text(43, 185, "OPEN REPOSITORY →", 11, PALETTE["green"], weight=700))
    return _document(project["name"], description, 208, "\n".join(pieces))


def _chip(name: str, kicker: str, description: str) -> str:
    body = "\n".join(
        (
            _svg_text(43, 33, kicker, 10, PALETTE["green"], weight=700),
            _svg_text(43, 68, name, 21, PALETTE["violet_light"], weight=700, family="ui-sans-serif, system-ui, sans-serif"),
            _svg_text(652, 68, "→", 18, PALETTE["green"], weight=700),
        )
    )
    return _document(name, description, 96, body)


def _tab(locale: str, key: str, title: str, description: str) -> str:
    kicker = f"TABS / {key} · {'TOCA PARA ABRIR' if locale == 'es' else 'TAP TO OPEN'}"
    body = "\n".join(
        (
            _svg_text(43, 30, kicker, 10, PALETTE["green"], weight=700),
            _svg_text(43, 56, title, 17, PALETTE["violet_light"], weight=700, family="ui-sans-serif, system-ui, sans-serif"),
            _svg_text(650, 56, "▾", 16, PALETTE["green"], weight=700),
        )
    )
    return _document(title, description, 72, body)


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
        "common/hero.svg": _hero(),
        "common/github-footer.svg": _chip(
            "github.com/DannyBaanks", "PROFILE SELF-LINK",
            "Direct link to the DannyBaanks GitHub profile.",
        ),
    }
    duration_label = _verified_duration_label()
    for locale, copy in LOCALIZED.items():
        documents[f"{locale}/operating.svg"] = _section_panel(
            copy["operating"]["title"], copy["operating"]["kicker"], copy["operating"]["lines"],
            description="Operating model and evidence-first working method.", method=copy["operating"]["method"],
        )
        signal_lines = (*copy["signal"]["lines"][:2], f"{duration_label} · mono PCM · 44.1 kHz · {'sin autoplay' if locale == 'es' else 'no autoplay'}.")
        documents[f"{locale}/signal.svg"] = _section_panel(
            copy["signal"]["title"], copy["signal"]["kicker"], signal_lines,
            description="Verified Night Sector audio evidence with static playback link label.", button=copy["signal"]["button"],
        )
        documents[f"{locale}/research.svg"] = _section_panel(
            copy["research"]["title"], copy["research"]["kicker"], copy["research"]["lines"],
            description="Research panel documenting both successful and negative experimental results.",
        )
        documents[f"{locale}/public-work.svg"] = _section_panel(
            copy["public-work"]["title"], copy["public-work"]["kicker"], copy["public-work"]["lines"],
            description="Map of public languages, Malbolge work, cross-language systems and FLOW.",
        )
        documents[f"{locale}/tools-footer.svg"] = _section_panel(
            copy["tools-footer"]["title"], copy["tools-footer"]["kicker"], copy["tools-footer"]["lines"],
            description="Areas, toolchain and the intentionally direct GitHub self-link.",
        )
        for project in PROJECTS:
            documents[f"{locale}/card-{project['slug']}.svg"] = _card(locale, project)
        chip_kicker = "INVESTIGACIÓN · ENLACE" if locale == "es" else "RESEARCH · LINK"
        for link in RESEARCH_LINKS:
            description = f"Research link to the {link['name']} repository."
            documents[f"{locale}/chip-{link['slug']}.svg"] = _chip(link["name"], chip_kicker, description)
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
