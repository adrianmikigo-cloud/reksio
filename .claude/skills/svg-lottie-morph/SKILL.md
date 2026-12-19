---
name: svg-lottie-morph
description: Compile valid Bodymovin v5.9.0 Lottie JSON animations with bezier keyframe tangents and trim-path strokes for web, iOS, Android, and Remotion. Use when generating lightweight vector motion assets.
---

# SVG & Lottie Morph Skill

Use this skill to generate deterministic, lightweight Bodymovin `v5.9.0` Lottie JSON animations without external After Effects plugins.

## Workflow
1. **Choose a vector motion primitive:**
   - `scale-pop` — Elastic badge pop + accent burst ring
   - `slide-up-fade` — Masked card entrance
   - `pulse-ring` — Concentric radar/sonar status rings
   - `kinetic-badge` — Continuous orbital geometric emblem
   - `loading-orbit` — Dual counter-rotating trim-path (`tm`) arcs
2. **Compile valid Lottie JSON:**
   - Call `compile_lottie_json` via MCP, or run:
     ```bash
     python cli.py lottie --preset loading-orbit --primary "#6366f1" --accent "#22d3ee" --fps 60 --duration 1.5 --out loader.json
     ```
3. **Validate structure:** Verify `v == "5.9.0"`, matching `fr`, `ip`/`op` frame bounds, and `layers` before embedding in `lottie-web` or React.
