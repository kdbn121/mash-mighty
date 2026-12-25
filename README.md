# MASH-mighty

![A reel of 327 skill names spins and stops on the right one for each request](assets/media/hero.webp)

**The Triad toolkit for AI agents: short answers, proven playbooks, best skill wins.**

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Skills](https://img.shields.io/badge/skills-328-6366f1)
![Agents](https://img.shields.io/badge/agents-77-f97316)
![Commands](https://img.shields.io/badge/commands-119-22c55e)

<!-- space:start -->
## Step inside

https://github.com/user-attachments/assets/b5cfd44c-3a5d-46a0-8b1b-a6347da582ce

Turn the sound on. 24 seconds. [Download it in full size](https://github.com/kdbn121/mash-mighty/raw/main/assets/media/space.mp4).

| | |
|---|---|
| ![A galaxy of 327 stars turns slowly](assets/media/space-1.webp) | ![The stars fly together and spell nextjs-build-fix inside a target](assets/media/space-2.webp) |
| **1. 327 skills**<br>Every star is a skill: code, web, video, Bangla, research, business. | **2. It locks on**<br>You ask in your own words. It compares the skills that fit and keeps one. |
| ![The real search page floats in space and shows matching tools](assets/media/space-3.webp) | ![A glowing shield with a tick](assets/media/space-4.webp) |
| **3. Search it yourself**<br>The playground lets you look through every tool before you install. | **4. A guard on duty**<br>Risky commands are stopped or asked about first. |

The light shapes are drawn. The floating screen is the real one, with real clicks.

<!-- space:end -->

## Watch it

https://github.com/user-attachments/assets/f554ef6f-009a-4247-a7ff-a767bc5fb096

1 minute, no sound. [Download it in full size](https://github.com/kdbn121/mash-mighty/raw/main/assets/media/film.mp4).

## Every prompt goes through three stages

![Stage 1 drops the padding from a long reply. Stage 2 opens the toolbox of 522 tools. Stage 3 compares four and keeps one](assets/media/triad.webp)

| Stage | What it does |
|---|---|
| **1. MASHWOOD** (always first) | Shortest reply that keeps every fact, error, path, number and command. Levels: TIGHT, STANDARD, BARE. |
| **2. FORGE** | Picks the right tool from 328 skills, 77 agents and 119 commands. |
| **3. SELECT** | Compares that pick with every other skill, plugin and tool the agent has (fit, access, freshness, depth, cost). The best one wins. |

Every reply opens with a trace, so you see what ran:

```
Triad: MASHWOOD bare > FORGE nextjs-build-fix > SELECT nextjs-build-fix
```

## New: glass promo films

![Broken blue glass, a click, ribbed light and the words mash-tube-glass-effect-promo on a frosted pane](assets/media/glass-promo.webp)

`/mash-mighty:mash-tube-glass-effect-promo` makes a film like this one for your own repo, app, website or channel: real 3D glass, a moving mouse, your real screen inside and glass sound. [Watch it with sound](assets/media/glass-promo.mp4).

## Try it before you install

```bash
node demo/playground.mjs     # then open http://localhost:4327
```

| Find a tool | Safety guard |
|---|---|
| ![Searching the toolbox for video and react](assets/media/find.webp) | ![A safe command passes, a risky push asks first, and wiping the home folder is blocked](assets/media/guard.webp) |
| Search every skill, agent and command. | The real guard. Commands are checked, never run. |

**Left a password in your code?** The secret scan points to the line.

![A password in a config file is found on line 3](assets/media/scan.webp)

## What's inside

| Part | Count | Highlights |
|---|---|---|
| Stack skills | 180 | patterns, review, testing and build-fix for 45 stacks: TypeScript, React, Next.js, Vue, Angular, Svelte, Node, NestJS, Python, Django, FastAPI, Flask, Tkinter, PyTorch, pandas, Spring, Kotlin, Swift, Flutter, React Native, Go, Rust, C/C++, .NET, Laravel, Rails, PostgreSQL, MySQL, MongoDB, Redis, Prisma, Supabase, Firebase, Docker, Kubernetes, Terraform, GitHub Actions, AWS, Vercel, Tailwind, Electron, MATLAB, LaTeX |
| Task skills | 146 | **mash-tube-glass-effect-promo (new)**, **text-to-video, auto-video-edit, bangla-music-subtitles, one-prompt-website, animated-premium-website, search-console-questions, design-director**, reels, storyboards, ffmpeg recipes, code review, security audit, deploy, RAG, agents, literature review, reviewer responses, pitch decks, pricing, social calendars, Bangla Unicode and translation, PDFs, CVs, lesson plans and more |
| Core skills | 2 | `mash-mighty` (Triad router), `mashwood-mode` |
| Agents | 77 | 45 stack reviewers + 32 specialists (architect, security guardian, video producer, subtitle specialist, web builder, research scientist, academic editor, grant advisor and more) |
| Commands | 119 | `check-STACK` (build + tests + review), `start-TASK` (launch a workflow) and `mash-tube-glass-effect-promo` |
| Hooks | 4 | Triad reminder each prompt, shell safety guard (blocks disk wipes, asks before force-push or DROP), secret scan after file edits |

Full list: [`skills/mash-mighty/references/catalog.md`](skills/mash-mighty/references/catalog.md)

## Install

### Claude Code (full toolkit with hooks)
```
/plugin marketplace add kdbn121/mash-mighty
/plugin install mash-mighty@mash-mighty
/reload-plugins
```

### Claude app (web or desktop)
1. Download `mash-mighty.plugin` from [Releases](../../releases).
2. Open **Settings > Plugins > Add > Upload a plugin** and choose the file.
3. In a new chat type `/mash-mighty`.

### MiniMax (MiniMax Code, Mini-Agent, MiniMax Agent)
MiniMax Code reads skills from `~/.agents/skills` and `~/.claude/skills`. Windows PowerShell:
```
git clone https://github.com/kdbn121/mash-mighty.git
Copy-Item -Recurse mash-mighty\skills\* $HOME\.agents\skills\
```
Mac and Linux: `cp -R mash-mighty/skills/* ~/.agents/skills/`

### Just the router skill (any agent that reads SKILL.md)
Copy `skills/mash-mighty` (and optionally `skills/mashwood-mode`) into your agent's skills folder, for example `~/.claude/skills/`.

## Use

| You type | What happens |
|---|---|
| `/mash-mighty fix the build` | MASHWOOD > stack build-fix skill > best match |
| `/mash-mighty:start-text-to-video 30s reel about our app` | Script, scenes, prompts, voice, music, captions |
| `/mash-mighty:start-bangla-music-subtitles song.mp3` | Timed Bangla SRT or karaoke ASS |
| `/mash-mighty:start-one-prompt-website bakery in Leeds` | Complete responsive site |
| `/mash-mighty:check-nextjs` | Build, tests and review for a Next.js app |
| `/mash-mighty:mash-tube-glass-effect-promo my app` | A glass promo film with your real screen, a moving mouse and glass sound |
| `/mash-mighty:start-search-console-questions mysite.com` | Question regex + ranked content plan from real Google queries |
| `/mash-mighty:start-animated-premium-website law firm in Manchester` | Agency-level animated site, deploy-ready |
| `mashwood tight` / `mashwood standard` / `mashwood bare` | Change reply length |
| `mashwood off` or `normal mode` | Turn MASHWOOD off |

Turn off the per-prompt reminder hook with the environment variable `MASH_MIGHTY=off`.

## Personalise

Copy `skills/mash-mighty/references/project-profiles-template.md` to `project-profiles.md` and add your projects, stacks and house rules. Keep private details out of public copies.

## Repository layout

```
.claude-plugin/   plugin.json, marketplace.json
skills/           328 skills (one folder each, SKILL.md inside)
agents/           77 agents
commands/         119 commands
hooks/            hooks.json
scripts/hooks/    triad-context.js, guard-bash.js, secret-scan.js
assets/media/     film and moving pictures
demo/             playground, and the code that films it
LICENSE           MIT
```

## License

[MIT](LICENSE) © 2026 MASH. Free to use, change and share. Keep the copyright notice.
