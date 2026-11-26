# Writing the narration in the user's own voice

The script must sound like the person who will present or hand out the video, not like an AI. Before any script is written, collect three of their own documents and measure how they write. Keep that profile for every later script in the same project.

## 1. Collect three samples (always ask, never skip)
Ask for **three documents the user wrote themselves, without AI help**, ideally of different kinds: for example a worksheet or handout, feedback or an email, and an essay, report or model answer. Together at least 800 words (1,500+ is better). PDFs, Word files, Google Docs exports or pasted text all work.
- If they send fewer than three, ask once more; if they still can't, use what they sent and say the profile is thinner.
- If a sample is clearly AI-written (uniform sentences, stock phrases), say so and ask for a different one.
- Treat the samples as private: keep them in the working folder, never upload or publish them.

## 2. Measure
```
python3 scripts/voice_profile.py report  samples/*.txt
python3 scripts/voice_profile.py profile samples/*.txt > voice/profile.json
```
Then read the samples yourself and write `voice/voice_profile.md` with:
- **Numbers:** mean sentence length and spread, % long words, hedges and boosters per 1,000 words, first-person use, questions per 1,000 words.
- **Words they reach for:** their favourite connectives (So, But, Also, This means…), how they open sentences, how they introduce evidence, how they hedge, signature phrases.
- **Words they never use:** formal connectives and stock phrases absent from the samples.
- **Rhythm:** short punchy sentences mixed with longer ones? Rhetorical questions? Direct address ("you")?
- **Fixes, not features:** recurring grammar or spelling slips are corrected, not copied.
Show the user a five-line summary of their voice and ask "Does this sound like you?" before writing the script.

## 3. Write
- Use only connectives and sentence openers that appear in the samples. Match mean sentence length within ±20%.
- Fresh, concrete wording: name the system, the group, the number, the source. One idea per sentence. No decorative adjectives, no throat-clearing.
- **Banned:** the word "theme" (and "themes", "thematic") anywhere in narration, labels or file names shown on screen; stock phrases (it is worth noting, plays a crucial role, delve, underscores, pivotal, landscape, foster, moreover, furthermore, navigate the complexities…).
- **No repetition:** no content word in two sentences in a row (topic words from the inquiry question are allowed); no two sentences in a row with the same opening; vary attribution ("Source A found…", "In Source B's survey…", "Source C's interviews show…").
- Keep DS terms accurate (system, stakeholders, the 3Cs codes); they are rewarded.

## 4. Check before showing the script
```
python3 scripts/repeat_check.py script/scenes.json --profile voice/profile.json
python3 scripts/voice_profile.py drift voice/profile.json samples/all.txt script/all.txt
```
Fix every BANNED and OPENER hit, rewrite REPEAT and PHRASE hits, and swap any `stock_phrases_introduced` or connective the writer never uses. Re-run until clean.

## 5. Integrity
The video is a teacher's model or a demo. In a student's own submission, the student writes their own script and acknowledges any AI use, as IB policy requires.
