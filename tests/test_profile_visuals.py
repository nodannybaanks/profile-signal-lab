"""Contract tests for the deterministic GitHub-safe EVA profile panel bundle."""

from __future__ import annotations

from hashlib import sha256
from pathlib import Path
import re
import xml.etree.ElementTree as ET

import pytest

from signal_lab.profile_visuals import PROJECTS, RESEARCH_LINKS, build_profile_visuals, scan_for_red_family


SVG = "{http://www.w3.org/2000/svg}"
ROOT = Path(__file__).resolve().parents[1]


def _files_by_relative_path(paths: tuple[Path, ...], root: Path) -> dict[str, Path]:
    return {path.relative_to(root).as_posix(): path for path in paths}


@pytest.fixture()
def bundle(tmp_path: Path) -> tuple[Path, dict[str, Path]]:
    paths = build_profile_visuals(tmp_path)
    return tmp_path, _files_by_relative_path(paths, tmp_path)


def test_build_is_byte_deterministic(tmp_path: Path) -> None:
    first = build_profile_visuals(tmp_path / "first")
    second = build_profile_visuals(tmp_path / "second")
    first_bytes = {path.relative_to(tmp_path / "first").as_posix(): path.read_bytes() for path in first}
    second_bytes = {path.relative_to(tmp_path / "second").as_posix(): path.read_bytes() for path in second}
    assert first_bytes == second_bytes
    assert all(sha256(data).digest() for data in first_bytes.values())


def test_bundle_contains_the_complete_localized_modular_system(bundle: tuple[Path, dict[str, Path]]) -> None:
    _, files = bundle
    common = {"common/hero.svg", "common/github-footer.svg"}
    localized = {"operating.svg", "signal.svg", "research.svg", "public-work.svg", "tools-footer.svg", "tab-01.svg", "tab-02.svg", "tab-03.svg"}
    cards = {f"card-{project['slug']}.svg" for project in PROJECTS}
    chips = {f"chip-{link['slug']}.svg" for link in RESEARCH_LINKS}
    expected = common | {f"{locale}/{name}" for locale in ("es", "en") for name in localized | cards | chips}
    assert set(files) == expected


def test_every_panel_is_parseable_accessible_and_narrow_enough(bundle: tuple[Path, dict[str, Path]]) -> None:
    _, files = bundle
    for relative, path in files.items():
        root = ET.fromstring(path.read_bytes())
        assert root.tag == f"{SVG}svg", relative
        assert root.attrib["viewBox"].split()[2] == "720", relative
        assert root.find(f"{SVG}title") is not None, relative
        assert root.find(f"{SVG}desc") is not None, relative
        assert root.attrib.get("role") == "img", relative
        svg_text = path.read_text(encoding="utf-8")
        assert not re.search(r"<\s*script\b|javascript\s*:", svg_text, re.IGNORECASE), relative
        assert "href=" not in path.read_text(encoding="utf-8"), relative


def test_every_panel_has_a_continuous_green_to_purple_energy_rail(bundle: tuple[Path, dict[str, Path]]) -> None:
    _, files = bundle
    for relative, path in files.items():
        root = ET.fromstring(path.read_bytes())
        rail = root.find(f".//{SVG}rect[@data-role='energy-rail']")
        assert rail is not None, relative
        assert rail.attrib["width"] in {"10", "11", "12"}, relative
        assert "url(#energy-rail)" == rail.attrib["fill"], relative
        gradient = root.find(f".//{SVG}linearGradient[@id='energy-rail']")
        assert gradient is not None, relative
        stops = gradient.findall(f"{SVG}stop")
        colors = {stop.attrib["stop-color"] for stop in stops}
        assert "#a6ff00" in colors and "#7d45ff" in colors, relative


def test_project_cards_preserve_the_approved_order(bundle: tuple[Path, dict[str, Path]]) -> None:
    _, files = bundle
    expected_names = ["JAJAJA", "Autobolge", "MEOW-ENGINE", "Malbolge-Translator", "Malbolge-Engine", "Walbolge"]
    assert [project["name"] for project in PROJECTS] == expected_names
    for locale in ("es", "en"):
        for project in PROJECTS:
            data = files[f"{locale}/card-{project['slug']}.svg"].read_text(encoding="utf-8")
            assert project["name"] in data


def test_localized_copy_contains_required_research_and_signal_evidence(bundle: tuple[Path, dict[str, Path]]) -> None:
    _, files = bundle
    es = "\n".join(path.read_text(encoding="utf-8") for name, path in files.items() if name.startswith("es/"))
    en = "\n".join(path.read_text(encoding="utf-8") for name, path in files.items() if name.startswith("en/"))
    for marker in ("FLOW", "H1", "intent-lang", "malbolge-differential", "resultados negativos", "Night Sector"):
        assert marker.casefold() in es.casefold()
    for marker in ("FLOW", "H1", "intent-lang", "malbolge-differential", "negative results", "Night Sector"):
        assert marker.casefold() in en.casefold()


def test_generated_assets_are_free_of_red_family_colours(bundle: tuple[Path, dict[str, Path]]) -> None:
    _, files = bundle
    for relative, path in files.items():
        assert scan_for_red_family(path.read_text(encoding="utf-8")) == (), relative


@pytest.mark.parametrize(
    "value",
    ("fill='red'", "#f00", "#ff0040", "rgb(255, 2, 10)", "hsl(0 100% 50%)"),
)
def test_red_family_scanner_rejects_named_hex_rgb_and_hsl_reds(value: str) -> None:
    assert scan_for_red_family(value)


def test_red_family_scanner_allows_the_approved_palette() -> None:
    approved = "#08060d #21143f #7d45ff #a6ff00 rgb(166,255,0) hsl(266 100% 64%)"
    assert scan_for_red_family(approved) == ()
