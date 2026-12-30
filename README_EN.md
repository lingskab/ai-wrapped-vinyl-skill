<div align="center">

# AI Wrapped Vinyl — Perpluml AI Year-in-Review Agent Skill

[中文](README.md) | **English**

Turn a full year of your local **Codex / Claude Code / Antigravity** logs (or any AI usage stats) into a **Spotify Wrapped × Vinyl Record** interactive 9:16 HTML deck — complete with a live 4-track Web Audio groove and witty roasts.

[![Live Demo](https://img.shields.io/badge/Live_Demo-Play_Interactive_Deck-ff6654?style=for-the-badge)](https://lingskab.github.io/ai-wrapped-vinyl-skill/)
[![License: MIT](https://img.shields.io/badge/License-MIT-111111?style=for-the-badge)](LICENSE)

<br />

![AI Wrapped Vinyl Preview](assets/preview-banner.png)

</div>

---

## One-Prompt Setup (Zero Config)

Paste this prompt into **Claude Code / Codex / Antigravity / Cursor**:

```text
Clone https://github.com/lingskab/ai-wrapped-vinyl-skill and follow its SKILL.md to scan my local AI usage logs and build my perpluml 2026 AI Wrapped Vinyl report.
```

> **100% local & private.** Zero telemetry, zero external runtime dependencies, single self-contained `.html` output. No local CLI logs? Just tell your AI your rough numbers or paste a billing screenshot and it still builds the full vinyl deck in 1 minute.

---

## Highlights

- **Live 4-Track Web Audio Groove (Drums + Synth Bass + Rhodes Lead + Jazz Chords)**: Sonifies your real monthly token curve into a playable Neo-Soul / Jav-Hop track while the 3D-style mixer faders bounce to the beat.
- **No Generic Cyber-Blue Gradients**: Warm cotton paper (`#F3EFE6`), Matisse-inspired gouache paper cut-outs, and Blue Note jazz sleeve typography. Includes built-in crisp geometric SVG cover art if your agent has no image generator.
- **8 Punchy 9:16 Slides**:
  - `00` Cut-paper vinyl album sleeve
  - `01` Dark-stage spinning vinyl + exact billed tokens & cache-loop roast
  - `02` 3-channel physical mixer console + playable monthly waveform
  - `03` Interactive Matisse-style treemap (tap any genre block for chords & roasts)
  - `04` Side A / Side B project tracklist (main grind vs. secret side quests)
  - `05` 24-hour radial vinyl clock + latest night-owl timestamp
  - `06` Prompt catchphrase stickers + raw iconic quotes
  - `07` 4-color keepsake ticket stub + one-click "Copy Skill Prompt" viral CTA

---

## Quick CLI Test

```bash
# 1. Build an instant preview from sample data
python3 scripts/build_report.py --data assets/sample_report_data.json --out demo-report.html

# 2. Collect your real local logs (Codex / Claude Code / Antigravity)
python3 scripts/collect_ai_usage.py --year 2026 --out my-stats.json
```

If this made you smile, drop a **Star ⭐** and share your final ticket stub!

---

### Credits

Crafted by [@lingskab](https://github.com/lingskab) · Inspired by **COMO**
