# IA-HELPER: the ia-demo-video Claude skill for IB Digital Society IA videos

`/ia-demo-video` turns an IB Digital Society IA (the inquiry process document, as a PDF) into a finished 9:30–9:55 presentation video for Criteria C, D and E: narration in an ElevenLabs voice, real stock footage, real source pages, word-timed subtitles, one MP4.

- **Plain full-screen student style.** Every shot fills the frame: footage, the real source page scrolling with a highlighter, survey charts, plain title cards. One small section label, one line of plain subtitles, hard cuts. See [`plain_style.md`](ia-demo-video/references/plain_style.md).
- **Sounds like you.** Before writing, it asks for three documents you wrote yourself, measures your word choice and sentence style, and writes the script in that voice. It never uses the word "theme" and checks the script for repeated words.
- **Follows the IA structure.** 13 scenes: inquiry focus, how the system works, three impacts, weighing the evidence, the answer, three emerging trends, closing insight.

## Install

Give Claude this repo's link and ask it to install the skill, or do it yourself:

**Claude Code**
```bash
git clone https://github.com/ddonmez2008-jpg/IA-HELPER
cp -R IA-HELPER/ia-demo-video ~/.claude/skills/
```
**Any agent with the skills CLI**
```bash
npx skills add https://github.com/ddonmez2008-jpg/IA-HELPER --skill ia-demo-video
```
**Claude.ai / Claude desktop:** zip the `ia-demo-video` folder and upload it under Settings → Capabilities → Skills.

Then run `/ia-demo-video`.

## What it installs when it runs

`scripts/setup.sh` runs at the start of every `/ia-demo-video` and skips anything already there:
- Python: `skia-python`, `faster-whisper`, `numpy`, `pillow` (plus ffmpeg and poppler, which you install yourself if missing)
- the Inter font ([rsms/inter](https://github.com/rsms/inter), SIL Open Font License)
- the **brag** skills from [latent-spaces/brag](https://github.com/latent-spaces/brag) (MIT) and the **HyperFrames** skills from [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) (Apache-2.0), into `~/.claude/skills/`

You can also install them yourself first:
```bash
npx skills add https://github.com/latent-spaces/brag --skill brag-slim
npx skills add https://github.com/heygen-com/hyperframes
```
They are downloaded from their own repositories and keep their own licences; nothing from them is copied into this repo. brag's bundled music is CC BY 4.0 by Sascha Ende (ende.app) and needs the credit "Music: Sascha Ende, ende.app (CC BY 4.0)" wherever it is used.

## You will need
- Claude Opus 5.5 on High effort or above (the skill checks)
- an ElevenLabs connector for the voice (paid credits are only spent after you approve the script)
- your IA PDF, and three samples of your own writing

## Folder layout
```
ia-demo-video/
  SKILL.md                     the workflow Claude follows
  references/
    ia_guidelines.md           C/D/E checklist, house rules, 13-scene plan
    voice_rules.md             learning the writer's voice from 3 samples
    plain_style.md             the visual style
    video_pipeline.md          production numbers and lessons
    reference_video_breakdown.md   optional: matching your own example video
  scripts/
    setup.sh                   dependencies + brag + HyperFrames
    engine_core.py plainstyle.py ...   the renderer (skia + ffmpeg)
    transcribe.py cues.py      word timing (faster-whisper)
    voice_profile.py repeat_check.py   voice and repetition checks
    build_template.py          starting point for build.py
```

## Academic integrity
This makes teacher models and demos. A student submitting their own IA must write their own script and acknowledge any AI use under IB policy. Check footage licences and put every source shown in the video in the IPD reference list.

## Licence
MIT (see `LICENSE`). Third-party tools fetched at run time keep their own licences.
