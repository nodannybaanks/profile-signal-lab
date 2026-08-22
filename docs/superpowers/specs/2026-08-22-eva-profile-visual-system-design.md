# EVA profile visual system — design specification

## Goal

Replace the GitHub-native-looking profile body with a continuous modular visual system. Preserve all existing bilingual content, links, selected-project order, Night Sector evidence, and the intentionally absurd GitHub self-link.

## Approved direction

- Modular layout, not one monolithic image.
- Palette: near-black, deep purple, violet, and acid green only. No red pixels or red CSS/SVG colors.
- A continuous 10–12 px left energy rail gradients between acid green and purple across the composition.
- Dense panels with their own dark backgrounds so no prose appears as unframed GitHub Markdown.
- EVA-01-inspired color relationship only; no characters, logos, typography, imagery, or copyrighted franchise assets.

## GitHub-compatible architecture

GitHub strips arbitrary README CSS, so the visual system uses repository-owned SVG assets rendered through Markdown/HTML. Text that must appear inside a panel is embedded in its SVG; every interactive destination remains a real outer `<a>` link. The animated Night Sector GIF remains the real trace-derived artifact and is placed between a visual section header and a linked visual metadata/control strip.

Assets are modular:

1. Hero / identity and language navigation.
2. Operating model / introduction / how-I-work.
3. Executable signal header and Night Sector metadata/control.
4. Six individually linked selected-work cards, arranged two columns on desktop and allowed to stack/narrow safely.
5. Research and negative-results panel.
6. Public-work map.
7. Areas/toolchain and GitHub footer.

Spanish and English READMEs share identical geometry and palette but use localized SVG assets where prose differs. Short labels may remain English where they function as system UI.

## Interaction and accessibility

- No autoplay, scripts, iframes, external badge services, or fake audio controls.
- Night Sector GIF and `PLAY SIGNAL` panel both link to the static WAV.
- Project cards link to their existing repositories.
- Every SVG image has meaningful Markdown/HTML alternative text.
- Text contrast targets WCAG AA for normal-size copy.
- The layout must remain readable around 405 px and must not create horizontal overflow around 375 px.

## Content invariants

- Preserve the six projects and order: JAJAJA, Autobolge, MEOW-ENGINE, Malbolge-Translator, Malbolge-Engine, Walbolge.
- Preserve FLOW, H1, intent-lang, malbolge-differential, tools, evidence/negative-results language, and bilingual navigation.
- Preserve `Evidence before narrative. Jajaja :P` exactly once per language page.
- Preserve the final GitHub self-link.
- Do not create or claim a second music track.

## Verification

- Automated scan rejects red-family colors in all new SVGs.
- Parse every SVG and verify link targets/assets.
- Compare Spanish/English structural sections and project order.
- Validate WAV/GIF hashes remain provenance-identical.
- Render SVGs and inspect the complete README at desktop and 375/405 px widths.
- Verify live GitHub after publishing and confirm no horizontal overflow, missing assets, or broken destinations.
