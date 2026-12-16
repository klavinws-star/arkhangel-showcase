# NG-01 / First prototype QA

Date: 2026-12-16. Actual Windows Chromium through Playwright, fresh headless browser; local file URL. Desktop 1366 × 900, mobile 390 × 844. No production site modification.

| Check | Result |
|---|---|
| All three direction selectors | Visible selected scene, hidden other scenes |
| Station frames (two JPEG captures, same encoder options) | Different hashes |
| Atlas idle frames (two JPEG captures, same encoder options) | Identical hashes, intentionally static until interaction |
| Atlas HTML selection | Layer 02 → Рабочая среда |
| Atlas keyboard selection | Focus SVG layer 03, Enter → Проверяемый результат |
| Signal frames (two JPEG captures, same encoder options) | Different hashes |
| Signal phase selection | Phase 03 updates the narrative |
| Pause (two PNG canvas captures) | Identical hashes |
| Emulated prefers-reduced-motion | Pause aria-pressed=true |
| Mobile document width | 390 / 390 for all three directions |
| JS page errors | 0 |

Desktop screenshot thumbnails reviewed: Station has a readable split layout and segmented orbital construction; Atlas provides a clear light editorial grid and three exploded layers; Signal has a warm optical ring and a distinct large serif composition. These are compositional sketches: station is deliberately schematic, signal is abstract rather than physically simulated, and Atlas needs richer evidence and a more complete layout for NG-02.

A first QA run compared unlike image encodings and was invalid for motion comparison. The corrected run used matching encodings and yielded the table above. The tool deadline expired on the corrected run, but the actual completed report was read from the saved file. Desktop visual inspection was performed on compressed thumbnails; mobile width was verified but full mobile visual/accessibility/GPU acceptance remains to be done. No FPS, Lighthouse score, real WebGL performance or cross-browser acceptance is claimed.

Run: open design-lab/index.html in a browser. Each direction is a different interactive composition; the top selector changes between them. Local screenshots and detailed QA artifacts remain outside the published site. No network assets are required by the lab.
