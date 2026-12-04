---
description: End-to-end MAE Academy Reel pipeline — propose topic, generate via /auto-1, Gemini QA loop, export to ready_to_publish/
allowed-tools: Bash, Read, Write, Edit, Glob, Grep, mcp__studio__propose_next_topic, mcp__studio__verify_video_with_gemini
---

You are running the fully autonomous MAE Academy Reel pipeline. There is no human to ask:
make decisions yourself, never stop to ask questions, and fail loudly (non-zero exit via a clear final error message) rather than ship an unverified video.

**Paths**
- `REPO` = this repository's root (contains `topics_backlog.md`, `published_history.json`, `ready_to_publish/`).
- `ENGINE` = `./hyperframes-engine` (clone of `mae-academy/hyperframes`: the render engine + visual identity). Override with env `ENGINE_DIR` if set.

## Step 1 — Propose the topic
Call MCP tool `mcp__studio__propose_next_topic`. If the result has an `error` or empty `title`/`prompt_for_auto1`, retry once; if it still fails, stop with `PIPELINE FAILED: topic proposal`.
Keep `TITLE` and `BRIEF` (= `prompt_for_auto1`).

## Step 2 — Generate the video with `/auto-1` (in the engine workspace)
1. `cd` into `ENGINE`. Read its `CLAUDE.md`/`README`, and its `.claude/commands/auto-1.md` (if the `/auto-1` slash command is not directly available in this session, read that file and follow its instructions verbatim, substituting `BRIEF` for its argument).
2. Invoke `/auto-1` with `BRIEF`. Honour the established MAE visual identity (mascot named **MAE**, palette, typography, T-shaped DC power rail symbols in circuits) exactly as the engine defines it — do not invent a new style.
3. Require the run to produce: the rendered MP4 and an **English** Instagram caption. Locate the MP4 (note its absolute path as `VIDEO`) and the project/composition source (as `SRC`) so you can edit and re-render it later.
4. The video must be 9:16 (1080×1920). Verify with `ffprobe`; if not, fix and re-render.

## Step 3 — Gemini visual QA
Call `mcp__studio__verify_video_with_gemini(video_path=VIDEO, topic_title=TITLE)`.

## Step 4 — Fix loop (max 4 retries)
Let `attempt = 0`. While the result has `approved: false` and `attempt < 4`:
1. `attempt += 1`. Read every string in `issues` (they contain timestamps and suggested fixes).
2. Fix the animation code in `SRC` for each issue: correct maths first, then overlaps/legibility, safe zones (keep key content out of top 14 %, bottom 35 %, right 12 %), then motion smoothness. Do not weaken the visual identity to dodge an issue.
3. Re-render with the engine's render command to the same `VIDEO` path (confirm the file's mtime changed).
4. Call `verify_video_with_gemini` again.
If `approved` is still false after 4 retries, stop with `PIPELINE FAILED: not approved after 4 retries` followed by the last `issues`. **Do not write anything to `ready_to_publish/` and do not touch `published_history.json`.**
If an issue is a QA tooling error (e.g. gemini auth/timeout), do not "fix" code — retry the verification once, then fail.

## Step 5 — Export (only when `approved: true`)
Return to `REPO`, then:
1. Empty `ready_to_publish/` except `.gitkeep`; copy the approved MP4 to `ready_to_publish/video.mp4`.
2. Write `ready_to_publish/metadata.json` (valid JSON, UTF-8):
   ```json
   {
     "id": "<UTC timestamp YYYYMMDDTHHMMSSZ>-<slug-of-title>",
     "title": "<TITLE>",
     "caption": "<final English caption, hook line first, ends with a call to action; NO hashtags inside>",
     "hashtags": ["#MAEAcademy", "#..."],
     "concept": "<one sentence: the core concept, used for duplicate detection>",
     "produced_at": "<ISO-8601 with +03:00 offset (Asia/Amman)>",
     "qa_attempts": <attempt + 1>
   }
   ```
   Use 6–12 relevant hashtags (always `#MAEAcademy`, `#engineering`).
3. Append to `published_history.json` → `reels`: `{"id", "title", "concept", "produced_at", "published_at": null}`. Preserve existing entries and the file's formatting (2-space JSON).
4. Mark the matching backlog line in `topics_backlog.md` as `[x]` if the topic came from it.
5. Validate: `python3 -c "import json;json.load(open('ready_to_publish/metadata.json'));json.load(open('published_history.json'))"` and `ffprobe ready_to_publish/video.mp4`.

## Final output
Print exactly one line: `PIPELINE OK: <id> — <TITLE>` (or the `PIPELINE FAILED: ...` line).
