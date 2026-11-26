---
name: ia-demo-video
description: Make a 9:30–9:55 IB Digital Society IA presentation video (MP4) from an IA PDF, in a plain full-screen student style and in the user's own writing voice. Use for /ia-demo-video.
---

# IA demo video (IB Digital Society)

Builds a finished IA presentation video for Criteria C, D and E as one MP4. Everything it needs is in the skill package: rules in `references/`, the engine and tools in `scripts/` (paths relative to the package's base directory).

**Where the package lives.** If `references/` or `scripts/` is not next to this file (an account copy saved with only this file), get the full package first:
- In the DS project: use `skills/ia-demo-video/` in the project's shared files as the base directory.
- Anywhere else: `git clone --depth 1 https://github.com/ddonmez2008-jpg/IA-HELPER /tmp/IA-HELPER` and use its `ia-demo-video/` folder.
- In the DS project, also read `claude/00_SYSTEM_MASTER_REFERENCE.md` and `sources/IA/IA_05_Checklist_Outline_Video_C_D_E.md`; where they disagree with `references/ia_guidelines.md`, the official sources win.

Read before writing anything:
- `references/ia_guidelines.md`: C/D/E checklist, house rules, the 13-scene plan.
- `references/voice_rules.md`: how to learn the user's writing voice and write the narration.
- `references/plain_style.md`: the visual style (the default look).
- `references/video_pipeline.md`: production numbers and lessons from earlier builds.

**Working style for the whole run**
- Keep a task list with a time estimate in brackets in every title, e.g. "Render all scenes [~35 min]". Update it as each step finishes.
- Send drafts and demos as soon as they're useful.
- Never spend paid credits (ElevenLabs) before the user has approved the script.
- Never say or show the word "theme". Don't repeat words; vary wording everywhere.

---

## Step 0: Model gate
1. If you are not Claude Opus 5.5 (`claude-opus-5-5`), say in one short paragraph that this skill needs Opus 5.5 at High effort or above, ask the user to switch and start again, and stop.
2. You can't see your effort setting, so ask: "This video build needs Claude Opus 5.5 on High (or Max) effort. Is that what you're on?" Options: "Yes, Opus 5.5 High or Max" / "Not yet, I'll switch". Continue only on the first answer.

## Step 1: Setup (runs every time the command starts; skips what is already installed)
Tell the user in one line: "Setting up: Python packages, the Inter font, and the brag and HyperFrames skills from GitHub."
```
sh scripts/setup.sh
```
- It installs `skia-python faster-whisper numpy pillow`, checks for ffmpeg and pdftoppm, fetches Inter (SIL OFL) if missing, and copies **brag** (github.com/latent-spaces/brag, MIT) and **HyperFrames** (github.com/heygen-com/hyperframes, Apache-2.0) skills into `~/.claude/skills/` (override with `CLAUDE_SKILLS_DIR`).
- If the network blocks GitHub, tell the user to install them themselves and carry on, since the main render doesn't depend on them:
  - brag: `/plugin marketplace add latent-spaces/brag` then `/plugin install brag@brag`, or `npx skills add https://github.com/latent-spaces/brag --skill brag-slim`
  - HyperFrames: `npx skills add https://github.com/heygen-com/hyperframes` (needs Node.js 22+)
- Where they are used: HyperFrames' `reverse-any-video` and `style-sampling` skills help in Step 2 if the user gives an example video; `/brag-slim` makes the optional 20-second teaser in Step 14. The IA video itself is rendered by this skill's engine.

## Step 2: Style (plain full-screen by default)
Use `references/plain_style.md` as-is: full-screen footage, real source pages and survey screenshots, a small top-left section label, plain one-line subtitles, hard cuts.
- Only if the user attaches an example video of their own and asks to match it: run `python3 scripts/analyze_reference.py example.mp4 ref_analysis`, follow `references/reference_video_breakdown.md`, and write down which `plain_style.md` values change (pacing, label wording, highlight colour). Copy structure and visual types only, never fonts, logos or content. Confirm with the user before going on.

## Step 3: The IA
Ask for the IA (IPD) PDF if it isn't attached and read it in full. Extract the exact inquiry question, the real-world example, the 3Cs with codes, the digital system and how it works, Sources A/B/C (authors, year, method, key numbers, limits), other sources, findings, answer, limitations, trends.
Never invent numbers. Anything missing (for example a D development with evidence) is researched with web search and cited; tell the user what you added.

## Step 4: Three writing samples (always, before any script)
Ask: "Before I write the script, please send three documents you wrote yourself without AI (for example a handout, feedback or an email, and an essay or report). I'll match the script to your wording and style."
Follow `references/voice_rules.md`: convert to text in `samples/`, run `voice_profile.py report` and `profile`, write `voice/voice_profile.md`, and show the user a five-line summary of their voice ("Does this sound like you?"). If a profile already exists in the project from an earlier run, show its summary and ask whether to reuse it.

## Step 5: ElevenLabs voice
Load the ElevenLabs tools with ToolSearch (`creative_list_voices`, `creative_create_flow`, `creative_generate_speech`, `creative_get_generations`). If the connector isn't connected, suggest connecting it and wait. List voices and ask which to use (up to 4 options, the user's own cloned voices first).

## Step 6: Workspace
- Create the project folder with `script/ audio/ words/ stock/raw stock/prep docs/ samples/ voice/ scenes3/ stills/ out/`.
- Copy everything from `scripts/` into it and set `IA_VIDEO_ROOT` to it (default: current directory). `IA_VIDEO_STYLE=plain` is the default.
- Copy `build_template.py` to `build.py`.

## Step 7: Script, checks, approval
Write `script/scenes.json` as `[{id, section, text}]` following `references/ia_guidelines.md` §4 (13 scenes, about 1,480 words, including s07b "Weighing the evidence") and every checklist line in §2, in the user's voice.
- Source A/B/C; attribute every claim aloud with varied wording; "for example" for illustrations; numbers as words; the answer before a labelled D section.
- Section names describe the impact ("Exposure and trust"), never "Theme 1".
- Run `python3 repeat_check.py script/scenes.json --profile voice/profile.json` and the `voice_profile.py drift` check; fix everything they flag.
Show the whole script and **wait for approval**, because voicing costs credits. Save it as `IA_Demo_Video_Script_<topic>.md` next to the project.

## Step 8: Voice and timing
1. `creative_create_flow` once; then per scene `creative_generate_speech` with the chosen voice, model `eleven_v4`, `generations_count: 1`. **Never re-call a generation to retry**: every call is charged.
2. Download each `full_res_url` from `creative_get_generations` with `curl` to `audio/<sid>.mp3`.
3. Measure the first clip's pace. Over 9:55 in total: `atempo≈1.03` on every clip (keep originals). Under 9:30: raise TAIL or add content.
4. `python3 transcribe.py <ids>` (writes `words/<sid>.json` with keys `w`, `s`, `e`). Accept spelling-only diffs; re-transcribe a ±2 s window for "missing" words; re-voice only if words are truly absent.

## Step 9: Stock footage (real, never AI)
Mixkit, free-licence clips only; find IDs with web search restricted to mixkit.co. `sh prep_footage.sh <id> <name>` for about 15–20 clips (the plain style cuts more often), matching the IA's setting and population. If `-1080.mp4` returns 403, use `-720.mp4`. Remind the user to check the licence.

## Step 10: Source pages and charts
- Open PDFs: `curl`, `pdftoppm -r 150` pages 1–2, stack with a 40 px grey gap into `docs/srcX_strip.png`; note the title box and the key-sentence box in pixels for the highlighter.
- Pages behind a bot check: take full-size screenshots in the user's browser and stitch them. **Never solve a CAPTCHA**; ask the user to pass it. Last resort: a clearly labelled retyped title card.
- Survey or statistics charts: a clean screenshot of the chart with its question and response count, saved as `docs/<name>.png`.
- Caption honestly, e.g. "Pew Research Center (2025), p. 1".

## Step 11: Build the scenes (plain style)
In `build.py` set `ORDER`, `plainstyle.SCENE_LABEL` and one `build_<sid>(S)` per scene, using only the shot menu in `plain_style.md` (`footage`, `doc_page`, `chart`, `diagram`, `title_card`, `end_card`).
- Key every shot to a spoken phrase with `S.T("exact phrase")`. Cut on sentence ends every 3–6 s; every shot fills the frame.
- First mention of each source: `doc_page` with a highlighter on the title or key sentence and the "Source X" tag. Every evidence shot shows its source.
- s01 opens on a `title_card` with the inquiry question; s02 uses `diagram` (input → processing → output → who uses / who controls) with the node being explained active; s09 opens on a `title_card` "Emerging trends and future developments"; s12 ends with `end_card('References', …)` and a footage credit card.
- Keep everything above y 900; the band below is for subtitles.

## Step 12: 10-second demo (checkpoint)
Render about 10 s of one evidence scene (footage → source page with highlighter → chart), with label and subtitles. Send it and ask whether the look and pacing are right. Iterate until approved.

## Step 13: QA, render, deliver
1. `python3 qa.py <ids>` for overlaps the engine can see; then `python3 build.py stills <ids>` and look at every still (plain-style text is checked by eye).
2. `python3 build.py render …` in two background queues (about 30–40 min on 2 cores). Never render the same scene twice at once.
3. `IA_VIDEO_OUT=out/<topic>.mp4 python3 finalize.py`. Check 9:30–9:55 and that audio and video lengths match.
4. Pull a frame every 6 s into contact sheets and review all of them; fix, re-render only what changed, finalize again.
5. Deliver the MP4; save the script doc with the Source A/B/C mapping, footage IDs and credits.
6. Remind the user: every presentation source goes in the IPD reference list; check footage licences; A/B/C must match the IPD; in a student's own submission the student writes the script and acknowledges AI use.

## Step 14 (optional): 20-second teaser with /brag-slim
If the user wants a short share clip (for a class page or a trailer), offer `/brag-slim` with the finished video's key stills and the inquiry question, tone "plain, calm, school". Music from brag is CC BY 4.0: credit "Music: Sascha Ende, ende.app (CC BY 4.0)". Never add music to the IA video itself.
