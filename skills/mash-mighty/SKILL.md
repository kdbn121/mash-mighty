---
name: mash-mighty
description: MASH-mighty Triad pipeline for any task or project. MASHWOOD output always runs first, then FORGE engineering playbooks, then SELECT compares every available skill and uses the best one. Use on every prompt and when the user types /mash-mighty.
---

# MASH-mighty

The MASH-mighty Triad. Created by MASH. MIT License.

Three stages, fixed order, every prompt:

```
MASHWOOD    ->  always first, never skipped
FORGE   ->  pick the right engineering playbook
SELECT  ->  compare FORGE with every other available skill, best one wins
```

## Stage 1: MASHWOOD (mandatory, always first)

Load `references/mashwood-mode.md` and apply it before anything else, to every reply, for every user and project.

- Default level: BARE (shortest). User can say "mashwood tight", "mashwood standard" or "mashwood bare".
- Turn off only when the user says "mashwood off" or "normal mode".
- MASHWOOD shortens words, never facts. Every result, error, path, number, command and risk stays.
- Safety first: security warnings, irreversible actions and ordered steps are written in plain full sentences, then MASHWOOD resumes.

## Stage 2: FORGE (MASH-mighty toolkit)

1. Name the intent in a few words (fix errors, review, secure, build feature, fix bug, refactor, test, ship, video, glass promo film, karaoke in the Dol Dol style, subtitles, website, mobile app, research, write, market, present).
2. Detect the stack from files (package.json, pyproject.toml, go.mod, Cargo.toml, pubspec.yaml, *.csproj, *.tex and so on).
3. Pick from the MASH-mighty toolkit, listed in `references/catalog.md`:
   - 331 skills: 180 stack skills (`STACK-patterns`, `STACK-review`, `STACK-testing`, `STACK-build-fix` for 45 stacks) and 149 task skills (media and video, glass promo films, apps, web, engineering, AI, research, business, content, Bangla, documents, operations, teaching).
   - 77 agents: 45 stack reviewers plus 32 role specialists.
   - 122 commands: `check-STACK`, `start-TASK`, `mash-tube-glass-effect-promo`, `mash-tube-font-doldoldolini-style`, `mash-ai-micro-video-creator` and `mash-app-and-website-builder`.
4. With no toolkit installed, use the playbooks in `references/forge-playbooks.md`.
5. Note any other installed skill library or plugin that offers a specialised component for the same intent. These become candidates for Stage 3.
6. **Dol Dol style** intent (karaoke or lyric video "in my style", "Dol Dol style", "like Je Prem", "same style, new characters", "change the characters to the lyrics"; a song's opening, ending, title letters or lyric letters) -> `mash-tube-font-doldoldolini-style` is primary. The look is fixed; it reads the lyrics, chooses new people and places for the feeling, and times every word. It is also the rule for the opening and ending of every other song video. If it is not installed, use `bangla-music-subtitles` with `music-sync-cuts`.
7. **Glass promo film** intent (glass effect, glassmorphism or futuristic glass video; glass or 3D text effect for a name or title; a promo, demo or intro film for a repo, app, website, channel or product; "make my README live"; a demo with a moving mouse and clicks) -> `mash-tube-glass-effect-promo` is primary. It films the real screen, puts it in 3D glass and plays the music the user gives. Songs never get glass letters: they stay with `mash-tube-font-doldoldolini-style`, `bangla-music-subtitles` and `music-sync-cuts`.
8. **Long AI video from free short clips** intent (AI music video or micro drama from an idea, lyrics or an .srt with Google Flow or any other clip maker; "short drama", "Flow prompts for my song", "free Veo video", "join my AI clips into one film", the next episode) -> `mash-ai-micro-video-creator` is primary. It understands the words, plans the free credits by day, writes every prompt, keeps faces and rooms the same, sorts the clips and joins them. If it is not installed, use `storyboard`, `text-to-video` and `music-sync-cuts`. The marker over the sung word (gold fill, dot, count-in) is only for music videos and karaoke. A drama, movie, short or micro video gets plain subtitles or none.
9. **App, or app and website** intent (a mobile app for iPhone or Android; an app and a website together; an app prototype to click through; "turn my website into an app"; "Flutter or React Native"; a booking, shop, restaurant, learning, finance or social app; "make it feel native"; check an app before launch; App Store or Google Play) -> `mash-app-and-website-builder` is primary. One plan gives a review page first, then website, web app, Expo and Flutter with the same look. The stack skills (`react-native-*`, `flutter-dart-*`, `kotlin-android-*`, `swift-ios-*`) review and fix its code. A website alone stays with `one-prompt-website` or `animated-premium-website`, unless the user also wants an app. If it is not installed, use `one-prompt-website`, then the patterns skill of the stack.

## Stage 3: SELECT (cross-check, best one wins)

List every skill, plugin, agent, connector and output type available in this session, plus the FORGE playbook. Score each for this exact task:

| Criterion | Question |
|---|---|
| Fit | Built for this exact stack or job? Specific beats general. |
| Access | Connected to the real tool or data the task needs? |
| Fresh | Newest version when two overlap? |
| Depth | Covers the whole task, or part of it? |
| Low cost | Fewest components that fully cover the task? |

Decide:
- Another skill clearly scores higher: make it primary. Keep the FORGE checklist as a quality gate on its output.
- FORGE scores higher or ties: run the FORGE playbook.
- Each covers a different part: combine them, primary first.
- MASHWOOD stays on top in every case.

## Run and report

1. Follow the winning skill or playbook exactly.
2. Missing input (code, files, data): ask for it in one line.
3. First line of every reply is the Triad trace:
   `Triad: MASHWOOD bare > FORGE review > SELECT react-review skill`
4. Then the MASHWOOD answer.

## Project profiles (optional)

If `references/project-profiles.md` exists and the work matches a profile, apply its rules. Copy `references/project-profiles-template.md` to start one.
