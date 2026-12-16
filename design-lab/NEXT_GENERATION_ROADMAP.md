# ARKHANGEL NEXT GENERATION
## Art direction & production roadmap · 16.12.2026

This is a development lab, not the public product release. The approved Universe 14 site and bilingual README remain unchanged. Base: 9db60c97e16358a3b0424936eac278aab2a75756. New work lives outside the GitHub Pages docs/ directory, in design-lab/.

## 1. Audit / what is already valuable

The public site has a distinctive visual lineage: Orchestrator V4, Orbital Atlas, Flight Log, Parallel Studio, Observatory, System Atlas and Research Atlas. It is not a generic dashboard. Preserve the original illustrations and the editorial evidence in a historical exhibition, and retain the identity and the distinct statuses of actual execution, QA, research and product goals.

Actual live check in headless Chromium on 16 December: HTTP 200; all six main iframe scenes loaded an SVG and changed between same-format screenshot captures. Mobile document width 390/390. Original screenshot provenance is documented in docs/assets/project-demo/PROVENANCE.md and docs/assets/qa-038c/PROVENANCE.md. This audit is not a new engineering acceptance test.

Russian scene source sizes and motion mechanisms:
| Scene | HTML bytes | CSS keyframes | SMIL elements |
|---|---:|---:|---:|
| Orchestrator | 248597 | 28 | 0 |
| Orbital roadmap | 1191081 | 8 | 17 |
| Flight log | 197334 | 20 | 0 |
| Parallel studio | 413911 | 15 | 2 |
| Architecture | 567215 | 16 | 0 |
| Laboratories | 933903 | 14 | 10 |

The current implementation already uses IntersectionObserver, page visibility, a pause toggle, prefers-reduced-motion, lazy iframes and an intentionally static star field. Do not discard these protections. The six Russian scene documents total roughly 3.55 MB uncompressed; the Russian main HTML is another ~0.51 MB. This is source size, not transferred bytes or a measured runtime GPU cost. Separate scenes reduce interference, but embedded static imagery and duplicated HTML/SVG assets invite further consolidation. The page has a strong exhibition style; the next direction needs more spatial continuity, fewer repeated framing conventions and a faster path from the headline to an actual proof.

Public narrative anchor: one ordinary chat, one scoped offline JSON editor, two verified operations, result read back. Local QA and later engineering development do not establish live multi-chat autonomy, universal Windows access or professional skills. Update the product narrative only from reviewed public evidence, not internal logs. The local roadmap has newer engineering milestones; no private material is reproduced here.

## 2. Creative thesis

Not "a space-themed AI site". A digital instrument that reveals the transition from intention to work to proof. Space is a metaphor for independent workspaces and ownership boundaries, not decoration. 2035 is a fictional design horizon, never a release date.

Three competing prototypes (open index.html directly):
- **Station / A01**: dark mineral teal, warm ceramic details, a monumental asymmetrical composition, an original segmented orbital object with perspective and depth sorting. Pointer shifts the viewing angle. Three clearly labelled status columns. In full production, station geometry should convey actual logical topology; the current object is a Canvas2D projected model, not WebGL or a real product UI.
- **Atlas / A02**: off-white technical publication with a serif headline, rule-based editorial grid, copper and sage material codes. Interactive exploded axonometry with accessible HTML buttons and keyboard-activatable SVG layers. The information—not the graphic—is the navigation. This is a potential low-power main site, not merely a fallback.
- **Signal / A03**: warm copper optical installation, dark wine-black environment, cinematic typography, three selectable narrative phases. Original procedural curves and gradients in Canvas2D. The visual form changes with the chosen phase; this is artistic interpretation, not telemetry.

The three deliberately use different visual hierarchies and interaction metaphors rather than a palette swap. Current prototypes are first compositions, not finished website alternatives. Proposed direction for the next iteration: Station as the entrance and spatial model; Atlas as the information architecture and evidence vocabulary. Signal is a candidate for one optional transition or installation, not an excuse to add effects to every block. Select by test, not by default blending.

## 3. Production map
| Gate | Work | Definition of done |
|---|---|---|
| NG-01 / Discovery | Audit Universe and public evidence; survey studios, digital exhibitions and open techniques; create three prototypes. | Three locally runnable concepts, references with status, desktop/mobile browser checks, explicit research gaps. Current stage: first pass delivered; full external interaction and GPU audit not finished. |
| NG-02 / Material & interaction | Deepen three alternatives into distinct 2–3-section experiences. Create one physical material sample and one scroll transition per candidate; compare live with Universe. | Same content and test tasks in all three; readable at 390px; recorded motion/pointer/keyboard paths; no forced 3D tour. Choose art direction by evidence. |
| NG-03 / Scene engine | One reusable graphics runtime, genuine 3D geometry for the selected concept, static fallback, quality presets and context loss recovery. | Original model and source, texture budget, licensed dependencies pinned, pause/no-GPU path works, real Windows GPU measurement. |
| NG-04 / Editorial architecture | Compose the full narrative: intention → action → verification → parallel environments → laboratory → roadmap → access. Create a real evidence gallery and bilingual content model. | Each section has a distinct composition and a purpose; statuses explicit, genuine screenshots with provenance, semantic navigation works without JS. |
| NG-05 / Art production | Original hero object, environment lighting, animated diagrams, individual laboratory visuals, transitions. Use Blender if available, SVG for semantic diagrams, procedural shader art only where justified; render posters locally. | Consistent art bible, reusable source and asset manifest, no fake application screenshots, no third-party copied artwork. |
| NG-06 / Acceptance | Local full website, performance profiling, accessibility, reduced-motion, no-WebGL, mobile, both languages, link and screenshot verification. | All required gates pass on reference PC and mobile test; user sees local visual preview; unresolved items recorded. |
| NG-07 / Release | After owner approval only: integrate into docs/, align README and links, retain archive/universe-14, smoke test Pages and rollback. | Main updated only after consent; deployed version checked from real URL; archive still reachable. |

## 4. Proposed information architecture and asset plan

Entrance: one hero model, one concise proposition, one primary CTA (see actual evidence), quiet navigation. The main proof must be within one scroll or one click. The concept model then reveals how the request enters the coordinator, how the work happens, and how the result is checked. Real evidence uses original unretouched frames and plain-language captions. History and laboratories are distinct chapters, not duplicate status dashboards. The roadmap is a destination with status legend and dated context, not a visual progress meter implying certainty.

3D: a custom modular station, no imported generic sci-fi kitbash. Block out in Blender or parametric geometry; physically based ceramic, brushed alloy and dark glass; use baked lighting selectively. Export glTF/GLB only if real-time scene improves understanding. SVG: flow diagram, cutaways, timeline, accessible labels, icons. Canvas/WebGL: optical experiment or interactive hero, not the entire text layer. Image generation: optional environment texture or editorial background, never product screenshots or engineering evidence. Keep source, prompt/version, authorship and license for every generated or third-party asset. Audio: optional off by default, only if it contributes to a specific narrative moment. Video: short evidence clips with consent and sanitized data, not a decorative autoplay full-screen loop.

## 5. Quality targets (proposed, not current measurements)

- Text-first LCP target <=2.5s on agreed reference connection; CLS <=0.1; INP <=200ms where measurable. Baseline actual transfer and timing on the same device/conditions before claiming an improvement.
- First critical route target <=500 KB compressed excluding optional lazy 3D; hero poster <=200 KB; optional 3D first-load target <=2 MB compressed; measure rather than inflate scope.
- Single active renderer; DPR cap 1.5 desktop / 1.0 low preset; 30 FPS low target, 60 FPS high target on owner's reference GPU if achievable, no mandatory WebGPU. Adaptive render scaling with hysteresis; no per-frame DOM layout; dispose textures/geometries on scene exit; stop loops when hidden or offscreen.
- Native scroll and anchors; keyboard focus, readable contrast, no scroll trap; all content and navigation usable with reduced motion and without WebGL. Provide pause and quality controls. Test 390, 768, 1366, 1920 widths plus 200% zoom and RU/EN length variation.
- Actual Playwright evidence: screenshots, JS errors, width, controls; later Chrome performance trace and real hardware measurements. Headless screenshot hashes establish change, not frame rate or artistic quality.
- Privacy: no private engineering material, paths, tokens, chat captures or live user information in public commits. Do not touch engineering core or live connections.

## 6. Next concrete gate

NG-02: compare actual interactions in external references after loading; design station material system and animated cutaway, a full editorial Atlas evidence panel, and a restrained Signal transition. Produce local working prototypes of the same narrative across all three. Evaluate meaning/legibility (30%), art direction (25%), interaction (20%), performance (15%), maintainability (10%). Reject weak decorative solutions. Do not modify docs/ or main; only advance design/next-generation. See REFERENCE_RESEARCH.md for research ledger and QA.md for measured prototype checks.
