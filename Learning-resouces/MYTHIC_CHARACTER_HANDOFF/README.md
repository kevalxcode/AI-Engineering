# MYTHIC CHARACTER HANDOFF — Yama V5 foundation
Version 1.0 | 2026-12-03 | Independent cinematic articulated SVG character development

## Start here
Give this entire folder to Claude Code and Codex. Read `AGENTS.md` first, then `workflow/CHARACTER_PRODUCTION.md`. Do not generate a new episode until the character approval gates pass. The baseline is original independently authored SVG research, NOT the purchased Janimea product, NOT the old History Talks / 2D Puppet Mark 3 Tholu Bommalata pipeline. Do not import purchased source, proprietary assets, or third-party channel frames into the production project. Keep reference evidence separate from publishable artwork.

## What the owner approved
Yama V4 portrait artwork, V5 head/neck assembly in both three-quarter and profile views. Both are retained. Owner observed incorrect feet orientation in V5; body direction, full turnarounds, walking, seated/kneeling poses, female kit and general-purpose rig are NOT approved or completed. Krishna/Arjuna V2 rejected (especially Krishna eye alignment, face construction). Do not reuse rejected shapes. This package preserves the actual working source rather than a textual approximation of it.

## Files
- `baseline/`: original V4 Python portrait generator, exact standalone face SVGs, face study, original V5 assembly generator with dependencies, scene SVGs, actual PNGs, motion MP4 and sampled motion QA. `README.txt` here is the historical archive README, not the new master instructions.
- `react/YamaPortrait.tsx`: new exact geometry JSX export from V4 portrait groups, separate rear hair, head, neck, shoulders, and full portrait. `export_yama.py` reproduces it. Palette override is a literal color substitution demonstration, not a new character system or semantic material map. Default paths unchanged. No external image use. TSX syntax transpilation checked, React/browser/Remotion runtime not checked. Static portrait neck is not the V5 torso-integrated animated neck.
- `workflow/CHARACTER_PRODUCTION.md`: full research, art construction, rig design, reuse, and QA workflow.
- `workflow/CHARACTER_SPEC.example.json`: proposed schema and starter brief, not an approved new character.
- `review/`: rejected Krishna/Arjuna artwork for diagnosis only; verification evidence; approved checksums.
- `verify_baseline.py`: rerun original V4/V5 generator checks in safe isolated paths. Original scripts retained unmodified; original V4 generator writes to `/mnt/data`, so use wrapper rather than invoking directly on your machine. Original V5 script without options renders a full MP4; wrapper tests just stills.

## Run verification
Python 3 with `pip install -r requirements.txt` (local libraries, no paid API). From this folder run `python verify_baseline.py`. Optional `python react/export_yama.py`. For actual Remotion integration install/use the host repo's existing React/Remotion versions; do not add a new paid service. Inspect rendered SVG images visually, not only hashes. Original V5 motion demo 720x1280, 24fps, 6s, no audio. Original scene stills 1080x1920. Source uses CairoSVG, not a verified Remotion runtime.

## Integration
Use a new isolated lab branch/folder. Freeze approved assets and compare hashes; use the original art as the reference, not the rejected portraits. Read AGENTS.md. Claude owns review, Codex builds assets/components, Gemini researches if useful within free/subscription limits. Owner approves neutral portraits before full body, then neutral rigs before animation, then stage/effects. No automatic approval from agent consensus. The proposed architecture and future art kits must be validated, not treated as implemented.
