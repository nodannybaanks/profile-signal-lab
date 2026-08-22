"""Publication checks for the bilingual EVA profile bundle."""

from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from .profile_visuals import PROJECTS, RESEARCH_LINKS, scan_for_red_family


@dataclass(frozen=True)
class ValidationReport:
    errors: tuple[str, ...]

    @property
    def valid(self) -> bool:
        return not self.errors


def _digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def validate_profile(repo: Path, provenance: Path) -> ValidationReport:
    errors: list[str] = []
    expected_assets = {Path("assets/signal/night-sector.gif"), Path("assets/signal/night-sector.wav")}
    expected_assets |= {Path("assets/eva/common/hero.svg"), Path("assets/eva/common/github-footer.svg")}
    for locale in ("es", "en"):
        expected_assets |= {Path(f"assets/eva/{locale}/{name}.svg") for name in ("operating", "signal", "research", "public-work", "tools-footer", "tab-01", "tab-02", "tab-03")}
        expected_assets |= {Path(f"assets/eva/{locale}/card-{p['slug']}.svg") for p in PROJECTS}
        expected_assets |= {Path(f"assets/eva/{locale}/chip-{link['slug']}.svg") for link in RESEARCH_LINKS}
    actual_assets = {path.relative_to(repo) for path in (repo / "assets").rglob("*") if path.is_file()}
    if actual_assets != expected_assets:
        errors.append(f"asset allowlist mismatch: {sorted(actual_assets ^ expected_assets)}")

    readmes = {locale: (repo / ("README.md" if locale == "es" else "README.en.md")).read_text(encoding="utf-8") for locale in ("es", "en")}
    for locale, text in readmes.items():
        if text.count("Evidence before narrative. Jajaja :P") != 1:
            errors.append(f"{locale}: evidence marker count is not one")
        if re.search(r"(?im)^#{1,6} (?!\[|<img|!\[)", text):
            errors.append(f"{locale}: unframed prose heading found")
        if re.search(r"(?i)(autoplay|<script|<iframe|shields\.io|img\.shields)", text):
            errors.append(f"{locale}: forbidden publication feature found")
        card_urls = re.findall(r'<a href="(https://github\.com/DannyBaanks/[^"]+)"><img src="\./assets/eva/' + locale + r'/card-[^"]+\.svg"', text)
        if card_urls != [project["url"] for project in PROJECTS]:
            errors.append(f"{locale}: selected card order or links mismatch")
        chip_urls = re.findall(r'<a href="(https://github\.com/DannyBaanks/[^"]+)"><img src="\./assets/eva/' + locale + r'/chip-[^"]+\.svg"', text)
        if chip_urls != [link["url"] for link in RESEARCH_LINKS]:
            errors.append(f"{locale}: research chip order or links mismatch")
        image_alts = re.findall(r'<img[^>]+alt="([^"]+)"', text)
        if not image_alts or any(len(alt.strip()) < 12 for alt in image_alts):
            errors.append(f"{locale}: missing meaningful image alt text")
        for project in PROJECTS:
            if text.find(project["url"]) == -1:
                errors.append(f"{locale}: missing {project['name']} link")
        for destination in ("FLOW", "H1_hostile_language", "intent-lang", "malbolge-differential", "DannyBaanks"):
            if destination not in text:
                errors.append(f"{locale}: missing destination {destination}")
    for svg in (repo / "assets" / "eva").rglob("*.svg"):
        try:
            root = ET.fromstring(svg.read_bytes())
            if root.find("{http://www.w3.org/2000/svg}title") is None or root.find("{http://www.w3.org/2000/svg}desc") is None:
                errors.append(f"inaccessible SVG {svg}")
        except ET.ParseError:
            errors.append(f"invalid SVG {svg}")
        if scan_for_red_family(svg.read_text(encoding="utf-8")):
            errors.append(f"red-family color in {svg}")
    if readmes["es"].count("card-") != readmes["en"].count("card-"):
        errors.append("locale card structure mismatch")
    for artifact, expected in (("night-sector.wav", "audio_sha256"), ("night-sector.gif", "gif_sha256")):
        path = repo / "assets" / "signal" / artifact
        metadata = provenance / "tracks" / "night-sector" / "build" / "provenance.json"
        if not path.exists() or not metadata.exists():
            errors.append(f"missing provenance artifact: {artifact}")
        else:
            import json
            expected_hash = {"night-sector.wav": "72a7154c9994c596f6c766c3761171c6d3bd2620e6f0237009fbcbd12745d192", "night-sector.gif": "0f5aee9588af98e722f80580c556e5623d824621ec97314191798ba9310f396b"}[artifact]
            if _digest(path) != expected_hash or _digest(path) != json.loads(metadata.read_text(encoding="utf-8"))[expected]:
                errors.append(f"hash mismatch: {artifact}")
    return ValidationReport(tuple(errors))
