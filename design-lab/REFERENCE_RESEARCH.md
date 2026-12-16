# Reference research / 16 December 2026

Research distinguishes **live browser probe**, **documented case study**, and **candidate**. The aim is to adapt principles, not reproduce someone else's designs. No third-party artwork or scripts are bundled in the prototypes.

## Live browser pass

A new headless Chromium instance on the owner's PC opened the actual sites, captured initial screenshots, moved the pointer, sent a scroll gesture and captured again. Each returned HTTP 200. The short waiting window means loading states must not be mistaken for finished experiences. No measured comparative FPS or load budget is claimed.

| Project | Actual observations | Design inference / next experiment |
|---|---|---|
| [Lusion](https://lusion.co/) | 3 canvas, 41 SVG; title and editorial project index in DOM. Native document height stayed at viewport; the short wheel gesture did not change native scrollY. | Separate spatial rendering from readable editorial DOM. Check scene progress after full startup; do not adopt custom scroll unless justified. |
| [NASA Eyes on Solar System](https://eyes.nasa.gov/apps/solar-system/) | Initial LOADING; canvas appeared after the first gesture. Not a complete interaction test. | Spatial objects should encode real data and navigable relationships, not just decorative orbits. Inspect object selection and camera reset after ready. |
| [Bruno Simon](https://bruno-simon.com/) | 1 canvas, 7 SVG; first probe caught sparse loading-state text. Actual site describes drivable navigation, keyboard/mobile/gamepad, quality setting, map and recovery. | Interaction can itself explain a world, but product information should never require gaming skill. Investigate its source and static information access. |
| [Cyber City Orion](https://orion.adrianred.com/) | 1 canvas, 2 SVG; loader at 23%, ENTER control, no native scroll. Source-visible interface documents quality presets, FPS counter, optional intro. | Explicit performance controls and skip intro are useful. Do not require a vehicle or entry gate for core content. |
| [Codrops Infinite Circular Gallery](https://codrops.com/Tutorials/InfiniteCircularGallery/) | 1 canvas; OGL + shaders caption; captures before/after wheel, viewport-sized document. | Circular gallery can connect chapters spatially; preserve conventional index and keyboard path. Only use for visual exhibition. |

Raw captures and browser probe logs remain local. Headless Chromium may use software rendering; GPU and long interaction comparisons remain open. A remote command exceeded its initial deadline; the completed output was subsequently read from disk, no repeated command was necessary.

## Reference shortlist / documented case studies

| Reference | Technique / relevant design question |
|---|---|
| [EnduroSat Space Service — CSSDA](https://www.cssdesignawards.com/sites/endurosat-space-service/50293/) | Mission narrative rather than generic space images. Candidate for full live comparison. |
| [Inside the Burj Al Arab — CSSDA](https://cssdesignawards.com/sites/inside-the-burj-al-arab/50746/) | Scroll and freely orbitable architecture. Compare controlled camera vs user exploration. |
| [Brain Canada — Buy a Neuron — CSSDA](https://www.cssdesignawards.com/sites/brain-canada-buy-a-neuron/50798/) | Science made legible via interactive 3D, with a practical call to action. |
| [Bleu de CHANEL L'Exclusif — CSSDA](https://cssdesignawards.com/sites/bleu-de-chanel-lexclusif/48216/) | Luxury restraint, material and movement as identity. |
| [The Saltcraft Studio — CSSDA](https://www.cssdesignawards.com/sites/the-saltcraft-studio/47204) | A single atmosphere built around one material language. |
| [Gen-02 SMSY Portfolio — CSSDA](https://www.cssdesignawards.com/sites/gen-02-smsy-portfolio/48018/) | Distinct zones for individual work; candidate for optional laboratory exhibition. |
| [The Sleepers — Codrops](https://tympanus.net/codrops/2026/07/10/the-sleepers-creating-an-atmospheric-webgl-experience-with-lightweight-techniques/) | Atmospheric treatment with comparatively lightweight methods; study layer decomposition. |
| [More Than a Portfolio — Codrops](https://tympanus.net/codrops/2026/04/28/more-than-a-portfolio-building-a-scroll-driven-3d-world-with-something-to-say/) | Architecture as narrative space; camera and scroll should have a storytelling function. |
| [KODE Immersive — Codrops](https://tympanus.net/codrops/2025/06/16/inside-the-frontier-of-ai-webxr-real-time-3d-crafting-kode-immersive/) | Real-time 3D in a technology presentation; study scene purpose and interaction. |
| [OFF SPACE — Behance](https://www.behance.net/gallery/231834013/OFF-SPACE-Identity-Editorial) | Spatial identity through typography, form, boundaries and editorial structure. |
| [HALATION — Behance](https://www.behance.net/gallery/254706455/HALATION-Interactive-Archive-Data-System) | Observatory archive and data states. Keep fictional states distinguishable from product telemetry. |
| [Lusion design case — Marco Grimaldi](https://www.thenerodesign.com/project/lusion) | A compact recognisable identity can unify varied creative scenes. |
| [CSSDA Website of the Year 2023](https://www.cssdesignawards.com/blog/2023-website-of-the-year-winners/394/) | Lusion design recognition and further agency leads. |

Discovery channels: [FWA](https://thefwa.com/) and [Siteinspire](https://www.siteinspire.com/) opened in web retrieval; Siteinspire's typographic and unusual-layout categories are useful for the editorial alternative. [Awwwards](https://www.awwwards.com/websites/) and [Godly](https://godly.website/) did not return their direct gallery pages in web retrieval. They remain open research tasks, not falsely recorded as completed. Award scores are not used as evidence of suitability or performance.

## Technology and license decision

| Technology | Assessment / license |
|---|---|
| [Three.js](https://threejs.org/license/) | MIT. Primary candidate for a real station model, with a pinned version and license notice. Prefer mature WebGL2 baseline; optional WebGPU after validation. |
| [OGL](https://github.com/oframe/ogl) | Minimal shader-focused candidate; package metadata on master reports Unlicense, older versions and some indexes report MIT. Verify exact pinned commit and full license before redistribution; not bundled. |
| [meshoptimizer](https://github.com/zeux/meshoptimizer/blob/master/LICENSE.md) | MIT. Candidate for geometry compression and optimization; only introduce when asset profile justifies it. |
| [Bruno Simon source](https://bruno-simon.com/) | Creator's site states portfolio source MIT and some soundtrack tracks CC0. Treat separate dependencies/assets independently; no reuse yet. |
| [IntersectionObserver](https://developer.mozilla.org/en-US/docs/Web/API/Intersection_Observer_API), [Page Visibility](https://developer.mozilla.org/en-US/docs/Web/API/Page_Visibility_API), [reduced motion](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/%40media/prefers-reduced-motion) | Browser primitives for lifecycle and accessibility. Preserve protections from Universe. |
| [Chrome scrollytelling guidance](https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/scrollytelling) | Native scroll, progressive enhancement and respect for motion preferences. |

Decision for NG-01: zero added runtime libraries. Canvas2D projected polygons and procedural curves demonstrate composition and interaction; SVG handles the exploded atlas. This is a deliberate low-risk sketch, not an assertion that Canvas2D is the final rendering engine. Pin any third-party library and record its LICENSE, attribution and bundled assets during NG-03. No proprietary shader, screenshot, font file or 3D model has been copied from reference sites.

## Research gap / next pass

Complete fully loaded interaction on at least six references, capture desktop and mobile flows, note how navigation, pointer, quality, intro and reduced-motion behave. Compare first usable text, payload, frame time under identical device settings. Inspect official case studies and original code of reusable techniques. Select creative principles against the real ARKHANGEL narrative, not a checklist of fashionable effects. Add a separate asset and license register before production art.
