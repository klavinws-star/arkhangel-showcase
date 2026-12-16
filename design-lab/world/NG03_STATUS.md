# NG-03 / THE ARK — open-wing sculpture
16.12.2026. Baseline archived as archive/ng-02 (e57b2df1f33fa773cb643f054f3fe46ca0bf8b6c). Public Universe untouched.

## Direction
Replaced the two ring decks with four sweeping wings in two offset independent groups around a faceted tapered spine. Open silhouettes and visible gaps express separation more clearly than concentric rings. The spine has a central glazed chamber, fins and heat sinks; wings have ceramic shells, alloy reinforcement, inset glass-like panels, seams, functional pods, rails and vents. No external models, textures or product UI simulations. Original parametric geometry and deterministic generated bump/roughness maps; glass-like material uses clearcoat, not physical transmission. Studio reflections and restrained lights, no heavy postprocessing. The model is an architectural metaphor; independent multi-chat work remains a research target.

Native scrolling moves through four chapters: intent, space, action, proof. Desktop sticky scene, independent manual override, visible button to restore scroll linkage. Mobile ordinary scrolling and manual controls. Atlas remains the light editorial explainer; Signal gains three selectable optical treatments. Chose integrated sequence over duplicating entire alternative sites; NG-01 alternatives and NG-02 preserved. More shape and lighting explorations still needed before final art direction.

## Research consulted
- Codrops, Building a Scroll-Driven 3D Gallery Using a Blender Camera Path with Three.js and GSAP (2026-07-07): https://tympanus.net/codrops/2026/07/07/building-a-scroll-driven-3d-gallery-using-a-blender-camera-path-with-three-js-and-gsap/ — authored camera path instead of arbitrary spins; use chapter composition and native scrolling.
- Codrops, More Than a Portfolio (2026-04-28): https://tympanus.net/codrops/2026/04/28/more-than-a-portfolio-building-a-scroll-driven-3d-world-with-something-to-say/ — repeat geometry efficiently, let each scene serve the message.
- Three.js BufferGeometry and InstancedMesh documentation: https://threejs.org/docs/pages/BufferGeometry.html and https://threejs.org/docs/pages/InstancedMesh.html — merge compatible static vertex attributes within independently animated groups; instancing is an alternative for future repeated modules.
No external artwork copied; Three.js 0.180.0 MIT license retained, no new library. Fully loaded live reference re-testing and independent art review not completed this stage.

## Implementation and acceptance
sculpt.js defines original geometry/materials; world.js runs renderer. Batch meshes per material, with local transforms baked separately for spine, each wing group, pathways and halo. UVs/normals preserved; triangles reduced by redesign, not by batching alone. Two independently movable groups retained. Rebuild procedural PMREM after restoration. Native CSS sticky layout and IntersectionObserver for chapters; keyboard button access, reduced motion, static fallback, explicit quality settings remain.

Same headless Chromium browser and physical ANGLE D3D11 NVIDIA GeForce GTX 1050 Ti; DPR 1, viewport 1366×900. Baseline source served from archived commit via request interception; initial state sampled.
|Metric|NG-02|NG-03|
|---|---:|---:|
|Draw calls|195|22|
|Triangles|46368|9184|
|Canvas pixels|701×628|701×690|
|GPU backend|NVIDIA D3D11|NVIDIA D3D11|
Draw calls −88.7%, triangles −80.2%. Canvas size differs, no controlled FPS comparison or frame-time claim.

Primary QA after correcting an erroneous single-element selector: 0 page errors, 0 HTTP errors; motion detected; deck separation ±1.4; pause identical frames; STATIC visible and return to WebGL; Atlas selected; 5 evidence PNG loaded; widths 390/768/1366/1920 matched; reduced motion; anchors valid. Extended QA: keyboard Enter, scroll selects action, simulated context loss and restoration, Signal mode, browser launched with --disable-webgl and mobile SVG/Atlas still works. Final fallback poster updated to wing silhouette and export tested. Desktop hero thumbnail reviewed, final full-size/mobile visual assessment incomplete. First failed QA preserved in local output; final pass supersedes it. No GPU benchmark claim beyond actual renderer identity and telemetry.

## Deliverables
node serve.cjs (or START-WORLD.cmd) local site; node export.cjs <output.html> builds fully offline single HTML including pinned library, original PNG and inline app; --compact produces HTML with inline app and external pinned Three.js and original images. Both exported file:// versions tested in Windows Chrome: WebGL initialized, cutaway 1.4, final evidence loaded, no errors. Compact requires network for 3D and evidence images. Generated HTML remains outside public docs. Scripts qa.cjs, qa-extended.cjs, qa-export.cjs reproduce tests (the latter uses local output filenames). Public main and core unchanged.

## Open work
High-end lighting/material and silhouette alternatives, different lab compositions, actual full-size mobile review, bilingual narrative, no-JS usability, accessibility and controlled GPU profiling. No claim of completed NG-06 or publication approval.