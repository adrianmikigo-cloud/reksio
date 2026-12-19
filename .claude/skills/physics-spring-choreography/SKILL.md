---
name: physics-spring-choreography
description: Compute exact RK4 damped spring physics and cubic-bezier easing curves, exporting CSS linear(), Framer Motion, Remotion, and GSAP parameters. Use instead of guessing easing numbers or animation durations.
---

# Physics Spring Choreography Skill

Never guess arbitrary `cubic-bezier` or spring duration numbers. Always solve real damped harmonic motion (`stiffness`, `damping`, `mass`) first.

## Workflow
1. **Solve exact spring curve:**
   - Call `solve_spring_physics` via MCP, or run:
     ```bash
     python cli.py spring --stiffness 220 --damping 18 --mass 1.0 --fps 60
     ```
   - Inspect `damping_ratio` (`< 1` = snappy overshoot, `~1` = critically damped), `overshoot_percent`, and `duration_ms`.
2. **Sample cubic-bezier curves when strict duration is required:**
   - Call `compile_cubic_bezier_frames` via MCP, or run:
     ```bash
     python cli.py bezier 0.16 1 0.3 1 --frames 30
     ```
3. **Apply exported framework configs directly:**
   - Use `exports.css_linear` for zero-JS CSS transitions, `exports.framer_motion` for React UI, `exports.remotion` for React video, and `exports.gsap` for timeline choreography.
