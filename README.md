# skills

This repo lists the public AI skills I use. It shows where each skill comes from and gives you a script to set them up again. I use it like a dotfiles repo: it records my setup without storing copies of the skills.

I share my own public skills in separate repos. Private skills I built up through daily work and skills that come with an app are not part of this list.

## Choose how to install

| App | What to do |
|---|---|
| Muse | Run the script to add the skill folders. |
| ChatGPT Dot | Paste this repo's URL into your Dot chat and ask it to install the public skills. You can also make a ZIP and attach it. |
| Claude Code | Run the script to add the skill folders. |
| Claude Web | Make one ZIP per skill with the script, then upload each one. |
| Gemini CLI | Run the script to add the skill folders. |
| Gemini Web | Upload each skill in the web app. |

To use the script, install Python 3 and `curl`, then run:

```sh
git clone https://github.com/freddiefujiwara/skills.git
cd skills
./install.sh --list
```

`--list` shows the skill names. It does not download or install them. The script does not run code from the skills it downloads.

## Muse

```sh
./install.sh --target muse
```

This is the default target. It adds skills to `~/workspace/custom-skills`. To use a different folder, set `SKILLS_DIR`.

The script keeps skills that already have the same name. To replace them, run `./install.sh --target muse --replace`. The script saves the old skills in a backup folder outside the install folder.

The [Muse install history](docs/muse-history.md) describes an older setup. This script does not add or replace `skill-creator`, `agentic-actions-auditor`, `ai-video-to-shorts-repurposing-engine`, `tiktok-script`, or `youtube-scripts`. It does not remove any of them if you already have them.

## ChatGPT Dot

In your Dot chat, paste this request:

> Please install the public skills from https://github.com/freddiefujiwara/skills

Tell Dot if you want it to update skills you already have.

If you prefer to use a file, install PyYAML in the Python environment that runs the script. Then run:

```sh
./install.sh --target dot
```

Attach the new `dot-skills.zip` to your Dot chat and ask Dot to install the skills in it. The script makes the ZIP. It does not install anything in your Dot account. Set `DOT_SKILLS_ZIP` to use a different ZIP path. The script will not overwrite an existing ZIP.

Run `./install.sh --target both` to install the Muse folders and create the Dot ZIP in one step. This target only covers Muse and Dot.

## Claude Code

```sh
./install.sh --target claude-code
```

The script adds the skill folders directly to `~/.claude/skills/`. No ZIP is needed. It keeps skills with the same name unless you use `--replace`. With that flag, it backs up the old skills outside the install folder before replacing them.

To install for just one project, set the path to that project's `.claude/skills` folder:

```sh
CLAUDE_CODE_SKILLS_DIR=/path/to/project/.claude/skills ./install.sh --target claude-code
```

This is separate from the `--target claude` option for Claude Web. See the [Claude Code guide](https://code.claude.com/docs/en/skills).

## Claude Web

```sh
./install.sh --target claude
```

The script makes one ZIP per skill in `claude-skills/`. For example, `local-song-reel.zip` contains `local-song-reel/SKILL.md` and any files that go with it.

In Claude, open **Customize**, then **Skills**. Choose **+**, **Create skill**, then **Upload a skill**. Pick one ZIP at a time. The script makes the files but does not upload them. See the [Claude Web guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

Set `CLAUDE_SKILLS_DIR` to use a different output folder. The script will not overwrite an existing output folder. You do not need PyYAML for these ZIPs.

## Gemini CLI

```sh
./install.sh --target gemini-cli
```

The script adds the skill folders directly to `~/.gemini/skills/`. No ZIP is needed. It keeps files and folders with the same name unless you use `--replace`. With that flag, it backs up the old skill before replacing it.

Set `GEMINI_CLI_SKILLS_DIR` to use another path, such as a project's `.gemini/skills/` folder.

Restart Gemini CLI or run `/skills reload`. Then run `/skills list` to check which skills it found. If Gemini CLI finds the same name in more than one place, it decides which copy to use. See the [Gemini CLI guide](https://geminicli.com/docs/cli/skills/).

## Gemini Web

In Gemini, open **Customize**, then **Skills**. Choose **Create**, then **Upload**. Add one skill at a time:

- Choose an unpacked skill folder or one ZIP with that skill's `SKILL.md`.
- If the skill has no other files, you can upload `SKILL.md` by itself.

Do not use the Dot ZIP, which contains all 20 skills. See the [Gemini Web guide](https://support.google.com/gemini/answer/17094296?co=GENIE.Platform%3DDesktop&hl=ja).

## Public skills

These are the skills in the shared list. Installing a skill does not set up any external service it needs. For example, to make music, you still need access to Suno.

<!-- BEGIN GENERATED SKILLS -->
| Skill | What it does | Source |
|---|---|---|
| `cn-content-matrix` | Adapt post ideas for Chinese-language social media | [LeoYeAI/openclaw-master-skills](https://github.com/LeoYeAI/openclaw-master-skills) |
| `design-review` | Review how a web page looks and how its parts are laid out | [jezweb/claude-skills](https://github.com/jezweb/claude-skills) |
| `find-skills` | Find and install agent skills from the open skills ecosystem | [vercel-labs/skills](https://github.com/vercel-labs/skills) |
| `gourmet-reel` | Make short videos about restaurants, with on-screen text only | [freddiefujiwara/gourmet-reel-skill](https://github.com/freddiefujiwara/gourmet-reel-skill) |
| `humanizer` | Make awkward writing sound more natural | [blader/humanizer](https://github.com/blader/humanizer) |
| `ig-hook-extractor` | Find patterns in how Instagram posts start | [sergebulaev/instagram-skills](https://github.com/sergebulaev/instagram-skills) |
| `ig-profile` | Review an Instagram profile | [Jakeschincariol/instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) |
| `local-song-reel` | Turn walking videos into Reels with an original song and lyrics on screen | [freddiefujiwara/local-song-reel](https://github.com/freddiefujiwara/local-song-reel) |
| `memory-curator` | Organize an AI assistant's long-term memory, deleting only with approval | [Rick-newbit/memory-curator](https://github.com/Rick-newbit/memory-curator) |
| `muse-active-learning` | When stuck, search for existing solutions and learn before lowering the bar | [shuo4476-ship-it/muse-active-learning](https://github.com/shuo4476-ship-it/muse-active-learning) |
| `social-creative-builder` | Draft posts and multi-image ideas for each social platform | [melanyss/seo-geo-claude-skills](https://github.com/melanyss/seo-geo-claude-skills) |
| `songwriting-and-ai-music` | Write lyrics and describe the style of music to make | [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) |
| `spreadsheet-model-auditor` | Check spreadsheet formulas, references, and totals | [OneWave-AI/claude-skills](https://github.com/OneWave-AI/claude-skills) |
| `studio-script` | Write short video scripts and opening lines | [Melvynx/video-agent-skills](https://github.com/Melvynx/video-agent-skills) |
| `threads-growth` | Plan what to post on Threads and how to run the account | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `thumbnail-design` | Try different thumbnail layouts and text | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `tiktok-photo-mode` | Plan TikTok posts with several photos | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `topic-chats` | Split work with an AI assistant into one chat per topic | [freddiefujiwara/topic-chats](https://github.com/freddiefujiwara/topic-chats) |
| `viral-reverse-engineering` | Study popular posts to see why people reacted | [social-media-skills/skills](https://github.com/social-media-skills/skills) |
| `voice2text-minutes` | Turn voice recordings in a folder into plain-text minutes | [freddiefujiwara/voice2text-minutes](https://github.com/freddiefujiwara/voice2text-minutes) |
| `writing-plans` | Turn a specification into steps for coding and testing | [obra/superpowers](https://github.com/obra/superpowers) |
| `x-post-reader` | Read public posts and threads on X | [escape9th/x-post-reader](https://github.com/escape9th/x-post-reader) |
| `yt-hook-scripter` | Write opening lines for YouTube videos | [sergebulaev/youtube-skills](https://github.com/sergebulaev/youtube-skills) |
<!-- END GENERATED SKILLS -->

## Update the list

Edit [skills.json](skills.json). It records each skill's name, what it does, its public source, and where to download it. Do not edit the generated table by hand.

```sh
./install.sh --update-readme
./install.sh --check-readme
```

Include both file changes in the same pull request. GitHub Actions fails if the README table is out of date. Neither command downloads the skills.

## Run the tests

GitHub Actions checks the README table and runs the Python tests for the skill list and the installer. To run the same Python tests, install the packages in `requirements-test.txt` and run:

```sh
python3 -m unittest discover -s test -v
```

The tests use temporary folders and sample files. They do not install real skills. Test each skill's output and any external services separately.

## License

The list and scripts in this repo use the MIT license. Each skill keeps the license from its own source.
