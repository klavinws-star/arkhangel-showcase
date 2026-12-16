# NG-02 QA
16.12.2026, local Chromium/Playwright on Windows; WebGL allowed with explicit software fallback. Report after camera refinement: no page errors, no HTTP errors, all four navigation anchors resolved.

- Real WebGL2 renderer: 195 calls, 46,368 triangles, DPR 1 in sampled frame.
- Same-format consecutive canvas captures changed during rotation.
- Cutaway: positive deck Y=1.25, negative deck Y=-1.25, versus initial ±0.66.
- Links state updated textual explanation.
- Pause: two canvas capture hashes matched.
- Quality selector reached STATIC; SVG visible; cycling back returned WebGL canvas.
- Atlas selection: Рабочая среда.
- Five historical PNG frames loaded; last caption: 05 / Восстановление.
- Document widths at 390, 768, 1366, 1920 matched viewport widths; no overflow.
- Reduced-motion emulation: pause aria-pressed=true.
- Hero, cutaway and atlas thumbnails reviewed before final camera-distance adjustment; final browser test passed after adjustment. Full-resolution inspection of all final scenes and mobile screenshots remains open.
- The first HTTP test failed because root served HTML without redirecting to its actual path; fixed root redirect, rerun passed.
- Renderer telemetry is not a physical GPU benchmark. No measured FPS, no claim of a real Windows hardware acceleration pass. No-WebGL actual launch and context restoration still to be tested.

Reproduce: from world directory set PLAYWRIGHT_CORE to installed playwright-core module path if needed, CHROME_EXE to installed Chrome path, QA_OUT to a dedicated outside-repo output directory, then run node qa.cjs. Default output under temp. QA does not write into published site.
