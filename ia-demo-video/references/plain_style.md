# Visual guide v2: plain full-screen student style

This is the default look for every IA video from now on. It comes from studying three real student IA videos (about 9:20 each, 1920×1080, 30 fps). We copy their structure and the kind of visuals they use, not their fonts, colours or clips, and we make it cleaner.

## What the three examples have in common (measured)

| Observation | Detail |
|---|---|
| Every shot is full screen | Stock footage, a news clip, a scrolled source page, a survey chart screenshot or a plain card. Nothing is boxed, framed or floating. |
| One small label top-left | The current section name in plain white text ("Introduction", "Analysis and Evaluation", "Trends and Future Development", "Conclusion"). It stays on the whole section. |
| Plain subtitles at the bottom | White, centred, one or two lines, a dark outline or shadow, no box, no karaoke highlight. |
| Real sources on screen | The paper or web page fills the frame and scrolls slowly. The key sentence gets a highlighter (blue or yellow). A large "Source A/B/C" tag sits on the page. |
| Primary research as screenshots | Survey pie and bar charts shown as they came out of the form tool, full screen on white. |
| Plain title cards | The inquiry question on black or a plain colour, centred white text. A references card at the end. A stock-footage credit card last. |
| Pacing | A new picture every 2 to 5 seconds (median shot about 2 to 4 s). Hard cuts. No fancy transitions. |
| Little animation | Footage moves by itself. Graphics barely move: a scroll, a slow push, a highlighter. No springs, no kinetic type. |

## What we keep, what we change

| Keep | Change to make it cleaner |
|---|---|
| Full-screen shots, cut often | One clean sans (Inter) everywhere, never Impact or condensed display fonts, never neon colour blocks |
| Section label top-left | Sentence case, 34 px SemiBold, never all caps, never "SECTION 3 – Part B:" numbering |
| Plain subtitles | Fixed one-line band at the bottom (baseline y 1018), 42 px SemiBold, max 42 characters. White with a thin outline on footage, plain ink on white shots |
| Real source pages with highlight | Pages scroll inside the top 900 px; the band below stays white for the subtitle, so text never sits on text. Tag "Source A" top-right on a white chip. Small honest caption bottom-left ("Pew Research Center (2025), p. 1") |
| Survey screenshots | Centred on white, slow 3% push, tag top-right, response count visible in the chart title |
| Title card for the question | Black, centred, 76 px Medium, fades in once |
| Hand-drawn concept maps (one example) | Replaced by a plain white diagram: dark outlined boxes, arrows that draw on, the node being explained tinted pale yellow |
| News-channel lower thirds, logos, memes, cartoon clip art | Not used. Real footage only, no broadcaster graphics, no AI-generated video |

## Shot menu (all in `scripts/plainstyle.py`)

| Shot | Function | When |
|---|---|---|
| Footage | `footage()` with `clip=` | Default between evidence shots; people, places, devices matching the population |
| Source page | `doc_page(path, stops, hl, tag, caption)` | First mention of every source and whenever a number is quoted from it |
| Chart | `chart(path, tag, caption)` | Survey results, official statistics |
| Diagram | `diagram(nodes, edges, active)` | How the system works (input → processing → output → who uses it / who controls it) |
| Title card | `title_card(text)` | Inquiry question, start of D, the answer line |
| End card | `end_card('References', lines)` | References, then the footage credit |

## Rules

1. Every shot fills the frame. No cards floating on a background, no picture-in-picture.
2. Cut on sentence ends, every 3 to 6 seconds. Hard cut inside a section; a 0.3 s crossfade only between sections.
3. On-screen text is only: the section label, the subtitle, the source tag and caption, chart labels and the title cards. No extra headlines repeating the narration.
4. Every evidence shot shows its source (tag on the page or chart, or a caption).
5. Keep graphics above y 900. The subtitle band belongs to subtitles.
6. Colours: white, black, ink #15171A, grey #6B7078, highlighter light blue #8EC5FF (yellow #FFE066 as a second one). Footage keeps its own colour, lightly muted by `prep_footage.sh`.
7. No grain, no vignette, no progress bar, no corner heading, no motion-graphics flourishes.
8. Section labels (top-left), suggested set: "Introduction", "How the system works", "Analysis: <short impact name>", "Weighing the evidence", "Answer", "Emerging trends and future developments", "Closing insight". Never the word "theme".
9. Closing order: closing insight → References card → "Stock footage: Mixkit (free licence)" card.

## How to switch it on

`IA_VIDEO_STYLE=plain` is the default in `engine_core.py`. Set `plainstyle.SCENE_LABEL = {'s01': 'Introduction', ...}` in `build.py`, and build each scene from the shot menu with `S.add(S.T("spoken phrase"), plainstyle.<shot>(...), clip=...)`. The older motion-graphics look is still there with `IA_VIDEO_STYLE=premium`.
