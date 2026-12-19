---
name: storyboard-timeline-director
description: Convert product scripts into BPM-snapped, frame-accurate multi-scene motion storyboards with camera moves, stagger timings, and aspect-ratio framing (9:16, 16:9, 1:1, 4:5). Use when planning launch videos, Reels, or motion reels.
---

# Storyboard & Timeline Director Skill

Use this skill to architect full multi-scene motion graphics sequences before writing animation code or rendering frames.

## Workflow
1. **Break the narrative into beat-locked scenes:**
   - Hook (`0–3s`): Pattern interrupt + bold kinetic statement
   - Proof / UI Demo: Tight `push-in` or `orbital-tilt` showcase
   - Payoff / CTA: High-contrast lockup
2. **Compile frame-accurate storyboard:**
   - Call `build_motion_storyboard` via MCP, or run:
     ```bash
     python cli.py storyboard "Launch Reel" "Hook: Ship 10x Faster" "Engine: Pure RK4 Physics" "CTA: Star on GitHub" --bpm 128 --aspect 9:16 --fps 60
     ```
3. **Chain with downstream skills:** Feed each scene's `stagger_step_ms` and `start_frame`/`end_frame` into `kinetic-typography`, `physics-spring-choreography`, and `broadcast-export-qa`.
