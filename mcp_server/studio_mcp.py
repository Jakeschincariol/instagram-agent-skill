#!/usr/bin/env python3
"""MAE Academy studio MCP server (FastMCP, stdio).

Tools
-----
propose_next_topic()                         -> {"title", "prompt_for_auto1"}
verify_video_with_gemini(video_path, title)  -> {"approved", "issues"}

Both tools shell out to the local `gemini` CLI (@google/gemini-cli) in
non-interactive mode and always return strict, JSON-serialisable dicts.
verify_video_with_gemini fails CLOSED: any error => approved=False.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parent.parent
BACKLOG = ROOT / "topics_backlog.md"
HISTORY = ROOT / "published_history.json"
GEMINI_BIN = os.environ.get("GEMINI_BIN", "gemini")
GEMINI_MODEL = "gemini-2.5-pro"  # pinned; credentials come only from env (GEMINI_API_KEY)
GEMINI_TIMEOUT = int(os.environ.get("GEMINI_TIMEOUT", "600"))
N_FRAMES = int(os.environ.get("QA_FRAME_COUNT", "12"))

mcp = FastMCP("studio")


# --------------------------------------------------------------------------- helpers
def _log(msg: str) -> None:
    print(f"[studio_mcp] {msg}", file=sys.stderr, flush=True)


def _run_gemini(prompt: str, cwd: Path | None = None) -> str:
    """Run `gemini -p <prompt>` headlessly; return stdout. Raises RuntimeError."""
    if not shutil.which(GEMINI_BIN):
        raise RuntimeError(f"`{GEMINI_BIN}` CLI not found on PATH (npm i -g @google/gemini-cli)")
    cmd = [GEMINI_BIN, "-m", GEMINI_MODEL, "-p", prompt]
    try:
        proc = subprocess.run(
            cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True,
            timeout=GEMINI_TIMEOUT, stdin=subprocess.DEVNULL,
        )
    except subprocess.TimeoutExpired as e:
        raise RuntimeError(f"gemini timed out after {GEMINI_TIMEOUT}s") from e
    if proc.returncode != 0:
        raise RuntimeError(f"gemini exited {proc.returncode}: {(proc.stderr or proc.stdout)[-800:]}")
    return proc.stdout


def _extract_json(text: str) -> dict:
    """Pull the first balanced JSON object out of model output (handles ``` fences/chatter)."""
    text = re.sub(r"```(?:json)?", "", text)
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj
    raise ValueError(f"no JSON object in model output: {text[:300]!r}")


def _load_history() -> list[dict]:
    if not HISTORY.exists():
        return []
    try:
        data = json.loads(HISTORY.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    items = data.get("reels", []) if isinstance(data, dict) else data
    return [i for i in items if isinstance(i, dict)]


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def _is_duplicate(title: str, history: list[dict]) -> bool:
    n = _norm(title)
    return any(n and n == _norm(h.get("title", "")) for h in history)


# --------------------------------------------------------------------------- tool 1
@mcp.tool()
def propose_next_topic() -> dict:
    """Propose the next non-duplicate MAE Academy Reel topic.

    Reads topics_backlog.md + published_history.json, asks Gemini for a novel idea.
    Returns {"title": str, "prompt_for_auto1": str}. On failure returns
    {"title": "", "prompt_for_auto1": "", "error": str}.
    """
    backlog = BACKLOG.read_text(encoding="utf-8") if BACKLOG.exists() else ""
    history = _load_history()
    past = [{"title": h.get("title"), "concept": h.get("concept")} for h in history]

    base = f"""You are the content strategist for MAE Academy, an engineering/math education brand
(Instagram Reels, 9:16, 15-45 s, animated explainers, mascot MAE).

BACKLOG + GUIDELINES (markdown):
{backlog}

ALREADY PRODUCED (never repeat the title OR the core concept, even reworded):
{json.dumps(past, ensure_ascii=False, indent=1)}

Task: choose ONE topic. Prefer an unused backlog item; if the backlog is exhausted or
heavily overlaps history, invent a fresh one following the guidelines.
Return ONLY a JSON object, no prose, no code fences:
{{"title": "<short English hook title>",
  "prompt_for_auto1": "<complete, self-contained English brief for the video-generation
   command: hook, exact equations/values to show (must be mathematically correct), scene
   beats with timing, on-screen text, a clear takeaway, and an English Instagram caption
   request with hashtags>"}}"""

    last_err = ""
    for attempt in range(3):
        prompt = base if attempt == 0 else base + (
            f"\n\nYour previous answer was rejected: {last_err}. Return a different, valid topic.")
        try:
            obj = _extract_json(_run_gemini(prompt))
            t, b = obj.get("title"), obj.get("prompt_for_auto1")
            if not isinstance(t, str) or not isinstance(b, str):
                last_err = "title/prompt_for_auto1 must be strings"
                continue
            title, brief = t.strip(), b.strip()
            if not title or not brief:
                last_err = "missing title or prompt_for_auto1"
                continue
            if _is_duplicate(title, history):
                last_err = f"title '{title}' duplicates published history"
                continue
            return {"title": title, "prompt_for_auto1": brief}
        except (RuntimeError, ValueError) as e:
            last_err = str(e)
            _log(f"propose attempt {attempt + 1} failed: {last_err}")
    return {"title": "", "prompt_for_auto1": "", "error": last_err}


# --------------------------------------------------------------------------- tool 2
def _extract_frames(video: Path, out_dir: Path) -> list[str]:
    """Evenly sampled JPEG frames (best effort; needs ffmpeg/ffprobe)."""
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        return []
    try:
        dur = float(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
             "default=nw=1:nk=1", str(video)], capture_output=True, text=True, timeout=60,
        ).stdout.strip())
    except (ValueError, subprocess.SubprocessError):
        return []
    names = []
    for i in range(N_FRAMES):
        t = dur * (i + 0.5) / N_FRAMES
        name = f"frame_{i:02d}_t{t:05.2f}s.jpg"
        r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(video),
                            "-frames:v", "1", "-q:v", "3", str(out_dir / name)],
                           capture_output=True, timeout=60)
        if r.returncode == 0 and (out_dir / name).exists():
            names.append(name)
    return names


@mcp.tool()
def verify_video_with_gemini(video_path: str, topic_title: str) -> dict:
    """Multimodal visual QA of a rendered Reel via the gemini CLI.

    Checks: math/equation accuracy, English text legibility, zero overlapping elements,
    Instagram Reels safe zones, smooth motion. Returns {"approved": bool, "issues": [str]}.
    Fails closed (approved=False) on any tool/parse error.
    """
    video = Path(video_path).expanduser().resolve()
    if not video.is_file():
        return {"approved": False, "issues": [f"video file not found: {video}"]}

    with tempfile.TemporaryDirectory(prefix="qa_") as td:
        work = Path(td)
        shutil.copy2(video, work / "video.mp4")  # gemini only reads files inside its cwd
        frames = _extract_frames(video, work)
        frame_refs = " ".join(f"@{f}" for f in frames)
        prompt = f"""You are a strict QA reviewer for Instagram Reels from MAE Academy
(engineering/math education). Topic: "{topic_title}".
Watch the full video @video.mp4{(' and inspect these evenly spaced still frames: ' + frame_refs) if frames else ''}.

Check every item and report concrete problems with timestamps:
1. MATH: every equation, value, unit, derivation step and graph is correct and consistent.
2. TEXT: all on-screen text is English, spelled correctly, large and high-contrast enough to read on a phone.
3. OVERLAP: no element overlaps, clips, or is cut off at frame edges.
4. SAFE ZONES (9:16): key text/visuals avoid top ~14% (250px of 1920), bottom ~35% (~670px) and right ~12% where Instagram UI sits.
5. MOTION: animation is smooth (no jumps, flicker, abrupt cuts, frozen frames, timing too fast to read).
Be strict: approve only if there are no real defects.
Reply with ONLY this JSON, no prose, no fences:
{{"approved": true|false, "issues": ["<timestamp> - <specific problem and suggested fix>", ...]}}
"issues" must be empty when approved is true."""
        try:
            obj = _extract_json(_run_gemini(prompt, cwd=work))
            approved, issues = obj.get("approved"), obj.get("issues")
            # Strict schema validation — anything off-spec is a rejection (fail closed)
            if not isinstance(approved, bool) or not isinstance(issues, list) \
                    or not all(isinstance(i, str) for i in issues):
                raise ValueError(f"response violates schema: {json.dumps(obj)[:300]}")
            if approved and issues:
                return {"approved": False, "issues": issues}
            if not approved and not issues:
                issues = ["Gemini rejected the video without listing issues; re-check math, overlaps, safe zones and motion"]
            return {"approved": approved, "issues": issues}
        except (RuntimeError, ValueError) as e:
            _log(f"verify failed: {e}")
            return {"approved": False, "issues": [f"QA tooling error (fail-closed): {e}"]}


if __name__ == "__main__":
    mcp.run()  # stdio
