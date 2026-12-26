#!/usr/bin/env python3
"""Langhuan Forge's study CLI.

The public Forge repo holds common course material and workflow.  A private
overlay repo (``.study/`` by default) holds the learner's profile, personal
mission, notes, learning records, and session progress.  All personal data
reads and writes go through this CLI so the public repo stays clean.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import shutil
import socket
import subprocess
import sys
import time
from datetime import datetime, timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
TRACKS_DIR = ROOT / "tracks"
TEMPLATES_DIR = ROOT / "templates"
LOCAL_CONFIG = ROOT / ".study.local.json"
OUTCOMES = ("completed", "partial", "baseline", "direction")
EVENT_SCHEMA = 1


class StudyError(RuntimeError):
    pass


def relpath(path: Path) -> str:
    """Path relative to the Forge root when possible."""
    try:
        return path.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return os.path.relpath(path.resolve(), ROOT.resolve()).replace(os.sep, "/")


def read_json(path: Path) -> object:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise StudyError(f"missing file: {relpath(path)}")
    except json.JSONDecodeError as exc:
        raise StudyError(f"invalid JSON in {relpath(path)}: {exc}")


def parse_at(value: str) -> datetime:
    if not isinstance(value, str):
        raise StudyError("session time is not a string")
    raw = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        raise StudyError(f"invalid session time: {value!r}")
    if dt.tzinfo is None:
        dt = dt.astimezone()
    return dt


def iso_now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sha256(path: Path) -> str | None:
    if not path.is_file():
        return None
    return hashlib.sha256(path.read_bytes()).hexdigest()


def slug(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "-", value or "").strip("-").lower()
    return cleaned[:48] or "unknown"


def first_markdown_heading(path: Path) -> str | None:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def html_text(raw: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", " ", unescape(raw)).split())


def lesson_title(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    match = re.search(r"<h1\b[^>]*>(.*?)</h1>", text, flags=re.I | re.S)
    return html_text(match.group(1)) if match else path.stem


def track_dirs() -> list[Path]:
    if not TRACKS_DIR.is_dir():
        return []
    return sorted(
        d for d in TRACKS_DIR.iterdir() if d.is_dir() and (d / "COURSE.md").is_file()
    )


def track_title(track: str) -> str:
    p = TRACKS_DIR / track / "COURSE.md"
    return first_markdown_heading(p) or track


def list_lessons(track: str) -> list[dict]:
    lessons_dir = TRACKS_DIR / track / "lessons"
    out = []
    if not lessons_dir.is_dir():
        return out
    for p in sorted(lessons_dir.glob("*.html")):
        lid = p.stem.split("-", 1)[0]
        out.append({"id": lid, "title": lesson_title(p), "path": p})
    return out


def _config() -> dict:
    if not LOCAL_CONFIG.exists():
        return {}
    try:
        data = json.loads(LOCAL_CONFIG.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise StudyError(f"invalid local config: {exc}")
    if not isinstance(data, dict):
        raise StudyError(".study.local.json must be an object")
    return data


def _as_path(value: str | Path) -> Path:
    p = Path(value).expanduser()
    if not p.is_absolute():
        p = ROOT / p
    return p.resolve()


def find_overlay(required: bool = False) -> Path | None:
    env_value = os.environ.get("STUDY_OVERLAY")
    if env_value:
        p = _as_path(env_value)
        if p.is_dir():
            return p
        if required:
            raise StudyError(f"STUDY_OVERLAY points to a missing directory: {p}")
        return None

    cfg = _config().get("overlay")
    if cfg:
        p = _as_path(cfg)
        if p.is_dir():
            return p
        if required:
            raise StudyError(f"configured overlay is missing: {p}")
        return None

    candidates = [ROOT / ".study", ROOT.parent / "langhuan-study"]
    for p in candidates:
        if p.is_dir():
            return p.resolve()
    if required:
        raise StudyError(
            "no study overlay found. Run `./study init`, or set STUDY_OVERLAY "
            "to your private overlay directory."
        )
    return None


def default_init_overlay() -> Path:
    if os.environ.get("STUDY_OVERLAY"):
        return _as_path(os.environ["STUDY_OVERLAY"])
    cfg = _config().get("overlay")
    if cfg:
        return _as_path(cfg)
    return (ROOT / ".study").resolve()


def profile_path(overlay: Path) -> Path:
    return overlay / "profile.md"


def overlay_track(overlay: Path, track: str) -> Path:
    return overlay / "tracks" / track


def sessions_dir(overlay: Path, track: str) -> Path:
    return overlay / "state" / "sessions" / track


def load_events(overlay: Path | None, track: str) -> list[dict]:
    if overlay is None:
        return []
    directory = sessions_dir(overlay, track)
    if not directory.is_dir():
        return []
    events = []
    for path in sorted(directory.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise StudyError(f"invalid session JSON in {relpath(path)}: {exc}")
        if not isinstance(data, dict):
            raise StudyError(f"session is not an object: {relpath(path)}")
        data["_file"] = relpath(path)
        events.append(data)
    events.sort(key=lambda e: (parse_at(e.get("at", "")), e["_file"]))
    return events


def public_event(event: dict | None) -> dict | None:
    if event is None:
        return None
    return {k: v for k, v in event.items() if not k.startswith("_")}


def next_from_raw(raw: dict | None, lookup: dict[str, dict]) -> dict | None:
    if not raw:
        return None
    if not isinstance(raw, dict):
        raise StudyError("session `next` must be an object")
    lid = raw.get("lesson")
    lid = str(lid) if lid is not None else None
    info = lookup.get(lid) if lid else None
    goal = raw.get("goal")
    return {
        "lesson": lid,
        "goal": goal,
        "title": info["title"] if info else None,
        "path": relpath(info["path"]) if info else None,
        "authored": info is not None,
    }


def build_state(track: str, overlay: Path | None) -> dict:
    track_dir = TRACKS_DIR / track
    lessons = list_lessons(track)
    lookup = {lesson["id"]: lesson for lesson in lessons}
    events = load_events(overlay, track)

    completed = sorted(
        {
            str(event["lesson"])
            for event in events
            if event.get("outcome") == "completed" and event.get("lesson")
        }
    )

    next_raw = None
    for event in reversed(events):
        if event.get("next"):
            next_raw = event["next"]
            break
    if next_raw is None:
        for lesson in lessons:
            if lesson["id"] not in completed:
                next_raw = {"lesson": lesson["id"]}
                break

    next_info = next_from_raw(next_raw, lookup)
    latest = events[-1] if events else None
    current_profile_hash = sha256(profile_path(overlay)) if overlay else None
    profile_changed = bool(
        current_profile_hash
        and latest
        and latest.get("profile_hash")
        and latest.get("profile_hash") != current_profile_hash
    )

    return {
        "id": track,
        "title": track_title(track),
        "track_root": relpath(track_dir),
        "lessons": [
            {
                "id": lesson["id"],
                "title": lesson["title"],
                "path": relpath(lesson["path"]),
                "completed": lesson["id"] in completed,
            }
            for lesson in lessons
        ],
        "completed": completed,
        "total": len(lessons),
        "next": next_info,
        "last": public_event(latest),
        "profile_changed": profile_changed,
        "profile_present": bool(overlay and profile_path(overlay).is_file()),
        "overlay": relpath(overlay) if overlay else None,
    }


def _status_next(next_info: dict | None) -> str:
    if not next_info:
        return "-"
    lid = next_info.get("lesson")
    if lid:
        return f"{lid} ({'ready' if next_info.get('authored') else 'to author'})"
    return "goal only"


def print_status(overlay: Path | None) -> None:
    rows = [build_state(d.name, overlay) for d in track_dirs()]
    print("Langhuan Forge - study status")
    print(f"overlay: {relpath(overlay) if overlay else 'not initialized'}")
    print()
    print(f"{'track':<12} {'progress':<8} {'next':<24} last")
    for row in rows:
        last = row["last"]
        last_label = last["at"][:10] if last and last.get("at") else "-"
        progress = f"{len(row['completed'])}/{row['total']}"
        print(
            f"{row['id']:<12} {progress:<8} {_status_next(row['next']):<24} {last_label}"
        )
        if row["profile_changed"]:
            print("             profile changed since last session - ask before continuing")
    if not rows:
        print("(no tracks found)")


def cmd_status(args: argparse.Namespace) -> int:
    overlay = find_overlay(required=False)
    if args.json:
        payload = {
            "root": str(ROOT),
            "overlay": relpath(overlay) if overlay else None,
            "tracks": [build_state(d.name, overlay) for d in track_dirs()],
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print_status(overlay)
    return 0


def _select_track(requested: str | None) -> str:
    ids = [d.name for d in track_dirs()]
    if requested:
        if requested not in ids:
            raise StudyError(
                f"unknown track {requested!r}; choose one of: {', '.join(ids)}"
            )
        return requested

    cwd = Path.cwd().resolve()
    for d in track_dirs():
        if cwd == d or d in cwd.parents:
            return d.name
    raise StudyError(
        "specify a track or run this command from inside a track directory. "
        f"Tracks: {', '.join(ids)}"
    )


def _read_files_for(track: str, overlay: Path) -> list[tuple[str, Path]]:
    track_dir = TRACKS_DIR / track
    out: list[tuple[str, Path]] = []
    seen: set[Path] = set()

    def add(path: Path) -> None:
        resolved = path.resolve()
        if path.is_file() and resolved not in seen:
            seen.add(resolved)
            out.append((relpath(path), path))

    add(track_dir / "COURSE.md")
    add(track_dir / "RESOURCES.md")
    state = build_state(track, overlay)
    if state["next"] and state["next"].get("path"):
        add(ROOT / state["next"]["path"])
    if state["completed"]:
        lookup = {l["id"]: l for l in state["lessons"]}
        last_lesson = lookup.get(state["completed"][-1])
        if last_lesson:
            add(ROOT / last_lesson["path"])
    add(overlay / "profile.md")
    add(overlay_track(overlay, track) / "MISSION.md")
    add(overlay_track(overlay, track) / "NOTES.md")
    records = sorted((overlay_track(overlay, track) / "learning-records").glob("*.md"))
    for p in records[-2:]:
        add(p)
    return out


def _format_last(last: dict | None) -> str:
    if not last:
        return "no sessions yet"
    when = str(last.get("at", ""))[:16].replace("T", " ")
    who = "@".join(
        x for x in (last.get("agent", ""), last.get("device", "")) if x
    )
    outcome = last.get("outcome", "?")
    lesson = last.get("lesson")
    return f"{when} {who} {outcome}" + (f" {lesson}" if lesson else "")


def cmd_resume(args: argparse.Namespace) -> int:
    overlay = find_overlay(required=True)
    track = _select_track(args.track)
    state = build_state(track, overlay)
    read_files = _read_files_for(track, overlay)
    if args.json:
        payload = dict(state)
        payload.pop("lessons", None)
        payload["read"] = [name for name, _ in read_files]
        payload["profile_path"] = relpath(profile_path(overlay))
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return 0

    print(f"Track: {track} - {state['title']}")
    print(f"Public track: {state['track_root']}")
    print(f"Overlay: {state['overlay']}")
    print(f"Completed: {', '.join(state['completed']) or '-'}")
    nxt = state["next"]
    if nxt:
        if nxt.get("lesson"):
            suffix = "" if nxt.get("authored") else " [not authored yet]"
            title = nxt.get("title") or ("authored" if nxt.get("authored") else "not authored yet")
            print(f"Next: {nxt['lesson']} - {title}{suffix}")
        else:
            print("Next: goal only (see below)")
        if nxt.get("goal"):
            print(f"Goal: {nxt['goal']}")
    else:
        print("Next: no lesson set; decide with the learner.")
    print(f"Last session: {_format_last(state['last'])}")
    if state["profile_changed"]:
        print(
            "Profile changed since the last recorded session. Ask the learner whether "
            "the current MISSION and next step still hold before continuing; do not "
            "reset automatically."
        )
    print()
    print("Read before teaching:")
    for name, _ in read_files:
        print(f"  - {name}")
    print()
    print("Use the study skill and the teach skill. Keep personal data out of Forge.")
    return 0


def _default_agent() -> str:
    if os.environ.get("STUDY_AGENT"):
        return os.environ["STUDY_AGENT"]
    if os.environ.get("DSH_SESSION_ID"):
        return "dsh"
    if os.environ.get("CLAUDECODE"):
        return "claude-code"
    if os.environ.get("CODEX_HOME"):
        return "codex"
    if os.environ.get("CURSOR_TRACE_ID"):
        return "cursor"
    return "unknown"


def _default_device() -> str:
    if os.environ.get("STUDY_DEVICE"):
        return os.environ["STUDY_DEVICE"]
    return socket.gethostname().split(".", 1)[0] or "unknown"


def _normalize_record(record: str, overlay: Path, track: str) -> str:
    p = Path(record).expanduser()
    if not p.is_absolute():
        p = overlay_track(overlay, track) / p
    p = p.resolve()
    if not p.is_file():
        raise StudyError(f"learning record does not exist: {p}")
    try:
        return p.relative_to(overlay_track(overlay, track).resolve()).as_posix()
    except ValueError:
        raise StudyError("learning record must be inside the overlay for this track")


def _raw_prev_next(state: dict) -> dict | None:
    nxt = state.get("next")
    if not nxt:
        return None
    out = {}
    if nxt.get("lesson"):
        out["lesson"] = nxt["lesson"]
    if nxt.get("goal"):
        out["goal"] = nxt["goal"]
    return out or None


def cmd_finish(args: argparse.Namespace) -> int:
    overlay = find_overlay(required=True)
    track = _select_track(args.track)
    state = build_state(track, overlay)
    lookup = {lesson["id"]: lesson for lesson in state["lessons"]}

    if args.outcome in ("completed", "partial") and not args.lesson:
        raise StudyError(f"outcome {args.outcome!r} requires --lesson")
    if args.lesson and args.lesson not in lookup:
        raise StudyError(
            f"lesson {args.lesson!r} is not in {state['track_root']}/lessons"
        )

    prev_next = _raw_prev_next(state)
    next_obj: dict | None
    if args.next_lesson is not None or args.goal is not None:
        next_obj = {}
        if args.next_lesson:
            next_obj["lesson"] = args.next_lesson
        if args.goal is not None:
            next_obj["goal"] = args.goal
        if "lesson" not in next_obj and prev_next and prev_next.get("lesson"):
            next_obj["lesson"] = prev_next["lesson"]
        next_obj = next_obj or None
    elif args.outcome == "completed":
        completed = set(state["completed"])
        if args.lesson:
            completed.add(args.lesson)
        candidate = next((l["id"] for l in state["lessons"] if l["id"] not in completed), None)
        next_obj = {"lesson": candidate} if candidate else None
    elif args.outcome == "partial" and args.lesson:
        next_obj = {"lesson": args.lesson}
        if prev_next and prev_next.get("lesson") == args.lesson and prev_next.get("goal"):
            next_obj["goal"] = prev_next["goal"]
    else:
        next_obj = prev_next

    record = _normalize_record(args.record, overlay, track) if args.record else None
    at = parse_at(args.at) if args.at else datetime.now().astimezone()
    agent = args.agent or _default_agent()
    device = args.device or _default_device()

    event: dict = {
        "schema": EVENT_SCHEMA,
        "track": track,
        "at": at.isoformat(timespec="seconds"),
        "agent": agent,
        "device": device,
        "outcome": args.outcome,
    }
    if args.lesson:
        event["lesson"] = args.lesson
    if record:
        event["record"] = record
    if next_obj is not None:
        event["next"] = next_obj
    if args.note:
        event["note"] = args.note
    ph = sha256(profile_path(overlay))
    if ph:
        event["profile_hash"] = ph

    directory = sessions_dir(overlay, track)
    directory.mkdir(parents=True, exist_ok=True)
    stamp = at.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    name = f"{stamp}-{slug(agent)}-{slug(device)}-{secrets.token_hex(3)}.json"
    path = directory / name
    path.write_text(
        json.dumps(event, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Wrote {relpath(path)}")
    if next_obj and next_obj.get("lesson"):
        print(f"Next: {next_obj['lesson']}")
    print("Run `./study save -m \"...\"` to sync both repos.")
    return 0


class PageScanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[str] = []
        self.json_blocks: list[dict[str, str]] = []
        self.quiz_mounts: list[str] = []
        self._json: dict[str, str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        data = {k: (v or "") for k, v in attrs}
        if tag in ("a", "link", "img", "script", "iframe", "source"):
            for key in ("href", "src"):
                if key in data:
                    self.links.append(data[key])
        if "data-quiz" in data:
            self.quiz_mounts.append(data["data-quiz"])
        if tag == "script" and data.get("type") == "application/json":
            self._json = {"id": data.get("id", ""), "body": ""}

    def handle_data(self, data: str) -> None:
        if self._json is not None:
            self._json["body"] += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._json is not None:
            self.json_blocks.append(self._json)
            self._json = None


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)

    def ok(self, msg: str) -> None:
        print(f"[ok] {msg}")


PRIVACY_PATTERNS = [
    (r"/Users/[^/\s\"']+", "absolute macOS user path"),
    (r"/home/[^/\s\"']+", "absolute Linux user path"),
    (r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", "email address"),
    (r"Think Wu", "personal name"),
    (r"yingxinwu", "personal email/name"),
    (r"企业 mobile platform", "work-context phrase"),
    (r"企业移动平台架构师", "personal role"),
    (r"我负责", "first-person work context"),
    (r"我的团队", "first-person work context"),
    (r"DSH 0\.3\.0-rc\.4", "personal setup version"),
    (r"只听过，没动手", "personal learning baseline"),
    (r"AppDynamics 为主", "work-context phrase"),
    (r"本机", "local-machine wording"),
]

SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "AWS access key"),
    (r"gh[pousr]_[A-Za-z0-9]{20,}", "GitHub token"),
    (r"sk-[A-Za-z0-9]{16,}", "API secret"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY", "private key"),
    (r"Bearer [A-Za-z0-9._-]{20,}", "Bearer token"),
]


def _public_text_files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file() or path.suffix not in (".md", ".html"):
            continue
        parts = path.relative_to(ROOT).parts
        if any(
            part in {".git", ".local", ".study", "archify-src", "cursor-plugins"}
            for part in parts
        ):
            continue
        if ".agents/skills/teach" in path.relative_to(ROOT).as_posix():
            continue
        yield path


def _check_privacy(report: Report) -> int:
    count = 0
    for path in _public_text_files():
        text = path.read_text(encoding="utf-8")
        for pattern, label in PRIVACY_PATTERNS + SECRET_PATTERNS:
            if re.search(pattern, text):
                count += 1
                report.err(f"{relpath(path)}: possible {label} matches {pattern!r}")
    return count


def _check_html(report: Report) -> tuple[int, int]:
    link_count = 0
    question_count = 0
    html_files = sorted(
        p
        for p in TRACKS_DIR.glob("*/lessons/*.html")
    ) + sorted(
        p
        for p in TRACKS_DIR.glob("*/reference/*.html")
    )
    for path in html_files:
        scanner = PageScanner()
        scanner.feed(path.read_text(encoding="utf-8"))
        for link in scanner.links:
            raw = link.strip()
            if not raw or raw.startswith("#") or raw.startswith("//"):
                continue
            parts = urlsplit(raw)
            if parts.scheme in ("http", "https", "mailto", "data", "javascript", "tel"):
                continue
            target_path = unquote(parts.path)
            if not target_path:
                continue
            target = (
                (ROOT / target_path.lstrip("/")).resolve()
                if target_path.startswith("/")
                else (path.parent / target_path).resolve()
            )
            link_count += 1
            if not target.exists():
                report.err(
                    f"{relpath(path)}: broken local link {raw!r} -> {relpath(target)}"
                )

        json_by_id: dict[str, dict] = {}
        for block in scanner.json_blocks:
            try:
                data = json.loads(block["body"])
            except json.JSONDecodeError as exc:
                report.err(f"{relpath(path)}: bad application/json ({exc})")
                continue
            if isinstance(data, dict) and isinstance(data.get("questions"), list):
                json_by_id[block["id"]] = data
                for question in data["questions"]:
                    options = question.get("options") if isinstance(question, dict) else None
                    answer = question.get("answer") if isinstance(question, dict) else None
                    if not isinstance(options, list) or not isinstance(answer, int):
                        report.err(f"{relpath(path)}: malformed quiz question")
                        continue
                    if not 0 <= answer < len(options):
                        report.err(f"{relpath(path)}: quiz answer out of range")
                    if not isinstance(question.get("q"), str) or not isinstance(
                        question.get("explain"), str
                    ):
                        report.err(f"{relpath(path)}: quiz question lacks q/explain")
                    question_count += 1
        for mount in scanner.quiz_mounts:
            if mount not in json_by_id:
                report.err(f"{relpath(path)}: data-quiz={mount!r} has no JSON block")
        if not scanner.quiz_mounts and json_by_id:
            report.warn(f"{relpath(path)}: quiz data exists but is not mounted")
    return link_count, question_count


def _git(args: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=str(cwd), text=True, capture_output=True)


def _check_git(report: Report, overlay: Path | None, manifest: dict | None) -> None:
    if not (ROOT / ".git").exists():
        report.warn("public repo is not initialized as git; skipped tracking checks")
        return
    result = _git(["ls-files", ".agents/skills"], ROOT)
    tracked = [line for line in result.stdout.splitlines() if line]
    if tracked:
        others = [p for p in tracked if not p.startswith(".agents/skills/study/")]
        if others:
            report.err("only study may be tracked in .agents/skills; found: " + ", ".join(others))
        if not any(p.startswith(".agents/skills/study/") for p in tracked):
            report.err("the study skill is not tracked")
    else:
        report.warn("no .agents/skills files are tracked yet")

    tracked_overlay = _git(["ls-files", ".study"], ROOT).stdout.strip()
    if tracked_overlay:
        report.err("the private .study overlay is tracked by the public repo")

    if manifest:
        for src in manifest.get("sources", []):
            path = src.get("path", "")
            if path and _git(["ls-files", path], ROOT).stdout.strip():
                report.err(f"ignored source is tracked: {path}")
            if path and _git(["check-ignore", "-q", path.rstrip("/") + "/"], ROOT).returncode != 0:
                report.err(f"source path is not gitignored: {path}")

    for ignored in (".study", ".study.local.json"):
        probe = ignored + "/" if ignored == ".study" else ignored
        if _git(["check-ignore", "-q", probe], ROOT).returncode != 0:
            report.err(f"path should be gitignored but is not: {ignored}")
    if _git(["check-ignore", "-q", ".agents/skills/study/SKILL.md"], ROOT).returncode == 0:
        report.err("the study skill is accidentally gitignored")
    if _git(["check-ignore", "-q", ".agents/skills/teach/"], ROOT).returncode != 0:
        report.warn("teach skill path is not matched by a gitignore rule")

    for pointer in ("CLAUDE.md", "GEMINI.md", ".cursor/rules", ".github/copilot-instructions.md"):
        if (ROOT / pointer).exists():
            report.err(f"agent instructions must live only in AGENTS.md; found {pointer}")


def _load_sources_manifest(report: Report) -> dict | None:
    path = ROOT / "sources.json"
    if not path.exists():
        report.warn("sources.json is missing")
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.err(f"sources.json is invalid: {exc}")
        return None
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        report.err("sources.json must contain a sources list")
        return None
    for src in data["sources"]:
        if not isinstance(src, dict) or not src.get("path") or not src.get("commit"):
            report.err("sources.json entry needs path and commit")
            continue
        p = ROOT / src["path"]
        if not p.exists():
            report.warn(f"source clone missing: {src['path']} (run ./study bootstrap)")
            continue
        if not (p / ".git").exists():
            report.warn(f"source path is not a git checkout: {src['path']}")
            continue
        head = _git(["rev-parse", "HEAD"], p).stdout.strip()
        if head and head != src["commit"]:
            report.warn(
                f"source {src['path']} is at {head[:12]}, pinned {src['commit'][:12]}"
            )
    return data


def _validate_event(report: Report, path: Path, track: str, overlay: Path) -> None:
    try:
        event = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.err(f"{relpath(path)}: invalid JSON: {exc}")
        return
    if not isinstance(event, dict):
        report.err(f"{relpath(path)}: event must be an object")
        return
    if event.get("schema") != EVENT_SCHEMA:
        report.err(f"{relpath(path)}: schema must be {EVENT_SCHEMA}")
    if event.get("track") != track:
        report.err(f"{relpath(path)}: track field does not match directory")
    if event.get("outcome") not in OUTCOMES:
        report.err(f"{relpath(path)}: invalid outcome {event.get('outcome')!r}")
    try:
        parse_at(event.get("at", ""))
    except StudyError as exc:
        report.err(f"{relpath(path)}: {exc}")
    lookup = {l["id"]: l for l in list_lessons(track)}
    lesson = event.get("lesson")
    if lesson and lesson not in lookup:
        report.err(f"{relpath(path)}: unknown lesson {lesson!r}")
    if event.get("outcome") == "completed" and not lesson:
        report.err(f"{relpath(path)}: completed event needs a lesson")
    if event.get("outcome") == "partial" and not lesson:
        report.err(f"{relpath(path)}: partial event needs a lesson")
    record = event.get("record")
    if record:
        rp = (overlay_track(overlay, track) / record).resolve()
        try:
            rp.relative_to(overlay_track(overlay, track).resolve())
        except ValueError:
            report.err(f"{relpath(path)}: record escapes overlay track")
        if not rp.is_file():
            report.err(f"{relpath(path)}: record missing {record}")
    nxt = event.get("next")
    if nxt is not None:
        if not isinstance(nxt, dict):
            report.err(f"{relpath(path)}: next must be an object")
        elif nxt.get("lesson") and not isinstance(nxt.get("lesson"), str):
            report.err(f"{relpath(path)}: next.lesson must be a string")
    ph = event.get("profile_hash")
    if ph is not None and not re.fullmatch(r"[0-9a-f]{64}", str(ph)):
        report.err(f"{relpath(path)}: profile_hash must be a sha256 hex digest")


def _check_overlay(report: Report, overlay: Path | None) -> tuple[int, int]:
    if overlay is None:
        report.warn("no private overlay found; run ./study init to create one")
        return 0, 0
    if not profile_path(overlay).is_file():
        report.warn("overlay has no profile.md")
    event_count = 0
    record_count = 0
    latest_event = None
    latest_key = None
    for d in track_dirs():
        track = d.name
        mission = overlay_track(overlay, track) / "MISSION.md"
        notes = overlay_track(overlay, track) / "NOTES.md"
        if not mission.is_file():
            report.warn(f"{relpath(mission)} is missing")
        if not notes.is_file():
            report.warn(f"{relpath(notes)} is missing")
        records = overlay_track(overlay, track) / "learning-records"
        if records.is_dir():
            record_count += len(list(records.glob("*.md")))
        sd = sessions_dir(overlay, track)
        if sd.is_dir():
            for path in sorted(sd.glob("*.json")):
                event_count += 1
                _validate_event(report, path, track, overlay)
                try:
                    event = json.loads(path.read_text(encoding="utf-8"))
                    key = parse_at(event.get("at", ""))
                    if latest_key is None or key > latest_key:
                        latest_key = key
                        latest_event = event
                except (json.JSONDecodeError, StudyError):
                    pass
        if not (overlay_track(overlay, track)).is_dir():
            report.warn(f"overlay track missing: {track}")
    if latest_event and profile_path(overlay).is_file():
        if latest_event.get("profile_hash") and latest_event.get("profile_hash") != sha256(profile_path(overlay)):
            report.warn("profile changed since the last session; resume will ask before continuing")
    return event_count, record_count


def _check_public_root(report: Report) -> int:
    required = [
        "AGENTS.md",
        "README.md",
        "LICENSE",
        "skills-lock.json",
        "study",
        "scripts/study.py",
        ".agents/skills/study/SKILL.md",
        "templates/profile.example.md",
        "assets/base.css",
        "assets/quiz.js",
    ]
    for name in required:
        if not (ROOT / name).exists():
            report.err(f"missing public file: {name}")
    for name in ("MISSION.md", "NOTES.md", "RESOURCES.md", "lessons", "learning-records", "reference"):
        if (ROOT / name).exists():
            report.err(f"course-level personal file/dir at repo root: {name}")
    for name in ("CLAUDE.md", "GEMINI.md", ".cursor/rules", ".github/copilot-instructions.md"):
        if (ROOT / name).exists():
            report.err(f"agent instruction file must not exist outside AGENTS.md: {name}")
    tracks = track_dirs()
    for d in tracks:
        for name in ("MISSION.md", "NOTES.md", "learning-records", "state", "profile.md"):
            if (d / name).exists():
                report.err(f"private data is in public track {d.name}: {name}")
        if not (d / "COURSE.md").is_file():
            report.err(f"track {d.name} has no COURSE.md")
        if not (d / "lessons").is_dir():
            report.err(f"track {d.name} has no lessons/")
        seen = set()
        for lesson in list_lessons(d.name):
            if lesson["id"] in seen:
                report.err(f"track {d.name}: duplicate lesson id {lesson['id']}")
            seen.add(lesson["id"])
            if not re.fullmatch(r"\d{4}", lesson["id"]):
                report.warn(f"track {d.name}: lesson id not four digits: {lesson['id']}")
        if not (d / "COURSE.md").is_file():
            continue
    return len(tracks)


def _check_skills_lock(report: Report) -> None:
    p = ROOT / "skills-lock.json"
    if not p.exists():
        report.err("skills-lock.json is missing")
        return
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        report.err(f"skills-lock.json is invalid: {exc}")
        return
    skills = data.get("skills", {}) if isinstance(data, dict) else {}
    if "teach" not in skills:
        report.warn("skills-lock.json has no teach entry")
    for name, entry in skills.items():
        if not isinstance(entry, dict) or not entry.get("commit"):
            report.err(f"skills-lock.json entry {name!r} lacks a commit")


def do_check(verbose: bool = True) -> Report:
    report = Report()
    track_count = _check_public_root(report)
    html_links, questions = _check_html(report)
    privacy_hits = _check_privacy(report)
    _check_skills_lock(report)
    overlay = find_overlay(required=False)
    events, records = _check_overlay(report, overlay)
    manifest = _load_sources_manifest(report)
    _check_git(report, overlay, manifest)
    if verbose:
        report.ok(f"public structure: {track_count} tracks")
        report.ok(f"HTML local links: {html_links}; quiz questions: {questions}")
        report.ok(f"private overlay: {events} session events, {records} learning records")
        report.ok(f"privacy marker hits: {privacy_hits}")
        for warning in report.warnings:
            print(f"[warn] {warning}")
        for error in report.errors:
            print(f"[error] {error}")
        if report.errors:
            print(f"[fail] {len(report.errors)} error(s)")
        elif report.warnings:
            print(f"[ok] check passed with {len(report.warnings)} warning(s)")
        else:
            print("[ok] check passed")
    return report


def cmd_check(args: argparse.Namespace) -> int:
    report = do_check(verbose=True)
    return 1 if report.errors else 0


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), text=True, capture_output=True)


def _repo_has_upstream(repo: Path) -> bool:
    r = _git(["rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}"], repo)
    return r.returncode == 0


def _pull_one(repo: Path) -> bool:
    if not (repo / ".git").is_dir():
        print(f"skip {repo.name}: not a git repository")
        return True
    if not _repo_has_upstream(repo):
        print(f"skip {repo.name}: no upstream")
        return True
    r = _git(["pull", "--rebase", "--autostash"], repo)
    if r.returncode != 0:
        print(f"error: git pull failed in {repo.name}\n{r.stderr.strip()}", file=sys.stderr)
        return False
    print(f"pulled {repo.name}")
    return True


def cmd_pull(args: argparse.Namespace) -> int:
    overlay = find_overlay(required=False)
    repos = [ROOT] + ([overlay] if overlay else [])
    ok = True
    for repo in repos:
        ok = _pull_one(repo) and ok
    return 0 if ok else 1


def _commit_and_push(repo: Path, label: str, message: str) -> bool:
    if not (repo / ".git").is_dir():
        print(f"{label}: not a git repository; skipped")
        return True
    status = _git(["status", "--porcelain"], repo).stdout.strip()
    if status:
        add = _git(["add", "-A"], repo)
        if add.returncode != 0:
            print(f"error: git add failed in {label}\n{add.stderr.strip()}", file=sys.stderr)
            return False
        commit = _git(["commit", "-m", message], repo)
        if commit.returncode != 0:
            print(f"error: git commit failed in {label}\n{commit.stderr.strip()}", file=sys.stderr)
            return False
        print(f"committed {label}")

    if not _repo_has_upstream(repo):
        if _git(["remote", "get-url", "origin"], repo).returncode == 0:
            print(f"{label}: no upstream branch; commit kept locally")
        else:
            print(f"{label}: no remote; commit kept locally")
        return True

    pull = _git(["pull", "--rebase", "--autostash"], repo)
    if pull.returncode != 0:
        print(f"error: git pull failed in {label}\n{pull.stderr.strip()}", file=sys.stderr)
        return False
    push = _git(["push"], repo)
    if push.returncode != 0:
        print(f"error: git push failed in {label}\n{push.stderr.strip()}", file=sys.stderr)
        return False
    print(f"pushed {label}")
    return True


def cmd_save(args: argparse.Namespace) -> int:
    report = do_check(verbose=False)
    if report.errors:
        print("check failed; fix these errors before saving:", file=sys.stderr)
        for err in report.errors:
            print(f"  - {err}", file=sys.stderr)
        return 1
    overlay = find_overlay(required=False)
    message = args.message or "study: save progress"
    repos = [ROOT] + ([overlay] if overlay else [])
    results = []
    for repo in repos:
        label = "langhuan-forge" if repo == ROOT else "langhuan-study"
        results.append(_commit_and_push(repo, label, message))
    return 0 if all(results) else 1


def _npx_install_skills(agent: str) -> bool:
    lock = ROOT / "skills-lock.json"
    if not lock.exists():
        raise StudyError("skills-lock.json is missing; run bootstrap after restoring the repo")
    if not shutil.which("npx"):
        print("error: npx is not installed; install Node.js/npx or run npx skills install manually", file=sys.stderr)
        return False
    env = os.environ.copy()
    cmd = [
        "npx", "-y", "skills@latest", "install",
        "--frozen-lockfile", "--no-telemetry", "--agent", agent,
    ]
    r = subprocess.run(cmd, cwd=str(ROOT), text=True, capture_output=True, env=env)
    if r.returncode != 0 and ("EPERM" in (r.stderr or "") or "EACCES" in (r.stderr or "")):
        cache = ROOT / ".local" / "npm-cache"
        cache.mkdir(parents=True, exist_ok=True)
        env2 = env.copy()
        env2["npm_config_cache"] = str(cache)
        print("npx hit a permission problem in the default npm cache; retrying with .local/npm-cache")
        r = subprocess.run(cmd, cwd=str(ROOT), text=True, capture_output=True, env=env2)
    if r.returncode != 0:
        print("error: npx skills install failed", file=sys.stderr)
        print((r.stderr or r.stdout)[-2000:], file=sys.stderr)
        return False
    print("restored external skills from skills-lock.json")
    return True


def _source_clone(src: dict) -> bool:
    path = ROOT / src["path"]
    commit = src["commit"]
    repo = src["repo"]
    if path.exists():
        if not (path / ".git").exists():
            print(f"error: {src['path']} exists but is not a git checkout", file=sys.stderr)
            return False
        head = _git(["rev-parse", "HEAD"], path).stdout.strip()
        if head == commit:
            print(f"{src['path']}: already at pinned commit")
        elif not head:
            print(
                f"error: {src['path']} is an incomplete checkout; remove it and retry",
                file=sys.stderr,
            )
            return False
        else:
            print(
                f"warning: {src['path']} is at {head[:12]}, pinned {commit[:12]}; "
                "left unchanged",
                file=sys.stderr,
            )
        return True

    path.parent.mkdir(parents=True, exist_ok=True)
    sparse = src.get("sparse")
    last_error = ""
    for attempt in range(1, 4):
        try:
            if path.exists():
                shutil.rmtree(path)
            path.mkdir(parents=True, exist_ok=True)
            r = _git(["init", "-q", "-b", "main"], path)
            if r.returncode != 0:
                last_error = r.stderr.strip()
                raise RuntimeError(last_error)
            r = _git(["remote", "add", "origin", repo], path)
            if r.returncode != 0:
                last_error = r.stderr.strip()
                raise RuntimeError(last_error)
            # Fetch exactly the pinned commit, one level deep. This avoids
            # downloading the full history of large upstream repositories.
            r = _git(["fetch", "--depth", "1", "origin", commit], path)
            if r.returncode != 0:
                last_error = r.stderr.strip()
                raise RuntimeError(last_error)
            if sparse:
                _git(["sparse-checkout", "init", "--cone"], path)
                _git(["sparse-checkout", "set", *sparse], path)
            r = _git(["checkout", "--quiet", "--detach", "FETCH_HEAD"], path)
            if r.returncode != 0:
                last_error = r.stderr.strip()
                raise RuntimeError(last_error)
            head = _git(["rev-parse", "HEAD"], path).stdout.strip()
            if head != commit:
                last_error = f"checked out {head[:12]}, expected {commit[:12]}"
                raise RuntimeError(last_error)
            print(f"{src['path']}: fetched at {commit[:12]} (shallow)")
            return True
        except Exception as exc:  # network and git failures are retried below
            last_error = str(exc)
            if attempt < 3:
                print(
                    f"retrying source fetch for {src['path']} ({attempt}/3): {last_error}",
                    file=sys.stderr,
                )
                time.sleep(attempt)
    shutil.rmtree(path, ignore_errors=True)
    print(
        f"error: source fetch failed for {src['path']}: {last_error}",
        file=sys.stderr,
    )
    return False


def cmd_bootstrap(args: argparse.Namespace) -> int:
    did_skill = False
    if not args.sources_only:
        did_skill = _npx_install_skills(args.agent)
    ok = True
    if not args.skills_only:
        manifest = _load_sources_manifest(Report())
        if manifest:
            for src in manifest.get("sources", []):
                ok = _source_clone(src) and ok
        else:
            ok = False
    if did_skill:
        print("study skill stays tracked in Forge; external skills are not tracked")
    return 0 if ok else 1


def _overlay_template(track: str, filename: str) -> str:
    template = TEMPLATES_DIR / "track" / filename
    if not template.exists():
        raise StudyError(f"missing template: {relpath(template)}")
    text = template.read_text(encoding="utf-8")
    return (
        text.replace("{{TRACK_ID}}", track)
        .replace("{{TRACK_TITLE}}", track_title(track))
    )


def _create_overlay_skeleton(overlay: Path) -> None:
    overlay.mkdir(parents=True, exist_ok=True)
    overlay_readme = TEMPLATES_DIR / "overlay" / "README.md"
    if overlay_readme.exists():
        dest = overlay / "README.md"
        if not dest.exists():
            shutil.copyfile(overlay_readme, dest)
    profile = overlay / "profile.md"
    if not profile.exists():
        shutil.copyfile(TEMPLATES_DIR / "profile.example.md", profile)
    for d in track_dirs():
        tid = d.name
        td = overlay / "tracks" / tid
        td.mkdir(parents=True, exist_ok=True)
        for filename in ("MISSION.md", "NOTES.md"):
            dest = td / filename
            if not dest.exists():
                dest.write_text(_overlay_template(tid, f"{filename[:-3]}.example.md"), encoding="utf-8")
        (td / "learning-records").mkdir(exist_ok=True)
        (overlay / "state" / "sessions" / tid).mkdir(parents=True, exist_ok=True)


def cmd_init(args: argparse.Namespace) -> int:
    target = _as_path(args.overlay) if args.overlay else default_init_overlay()
    if target.exists() and any(target.iterdir()):
        raise StudyError(f"overlay already exists and is not empty: {target}")
    _create_overlay_skeleton(target)
    print(f"Created study overlay: {relpath(target)}")
    print("Next: edit profile.md and each track's MISSION.md; then run ./study resume.")
    print("For a private sync repo: cd into the overlay, git init, commit, and push it.")
    return 0


def cmd_reset(args: argparse.Namespace) -> int:
    overlay = find_overlay(required=True)
    if args.all_tracks == bool(args.track):
        raise StudyError("choose either a track or --all")
    if not args.yes:
        raise StudyError("reset archives personal track data; pass --yes after confirming")
    ids = [d.name for d in track_dirs()] if args.all_tracks else [args.track]
    if args.track and args.track not in [d.name for d in track_dirs()]:
        raise StudyError(f"unknown track: {args.track}")
    stamp = datetime.now().strftime("%Y%m%dT%H%M%S")
    for tid in ids:
        td = overlay_track(overlay, tid)
        sd = sessions_dir(overlay, tid)
        dest_dir = overlay / "archive" / stamp
        if td.exists():
            (dest_dir / "tracks").mkdir(parents=True, exist_ok=True)
            shutil.move(str(td), str(dest_dir / "tracks" / tid))
        if sd.exists():
            (dest_dir / "state" / "sessions").mkdir(parents=True, exist_ok=True)
            shutil.move(str(sd), str(dest_dir / "state" / "sessions" / tid))
        td.mkdir(parents=True, exist_ok=True)
        for filename in ("MISSION.md", "NOTES.md"):
            (td / filename).write_text(_overlay_template(tid, f"{filename[:-3]}.example.md"), encoding="utf-8")
        (td / "learning-records").mkdir(exist_ok=True)
        sd.mkdir(parents=True, exist_ok=True)
    print(f"Archived and reset: {', '.join(ids)}")
    print(f"Archive: {relpath(overlay / 'archive' / stamp)}")
    print("Profile kept. Re-read the learner's goals before continuing.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="study",
        description="Langhuan Forge study CLI: common courses + private study overlay.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    s = sub.add_parser("status", help="show progress across all tracks")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_status)

    r = sub.add_parser("resume", help="print the bounded resume card for one track")
    r.add_argument("track", nargs="?")
    r.add_argument("--json", action="store_true")
    r.set_defaults(func=cmd_resume)

    f = sub.add_parser("finish", help="append one immutable session event")
    f.add_argument("track")
    f.add_argument("--outcome", required=True, choices=OUTCOMES)
    f.add_argument("--lesson")
    f.add_argument("--record", help="learning record path, relative to the overlay track")
    f.add_argument("--next-lesson")
    f.add_argument("--goal")
    f.add_argument("--note")
    f.add_argument("--agent")
    f.add_argument("--device")
    f.add_argument("--at", help="ISO time; mainly for migrations")
    f.set_defaults(func=cmd_finish)

    c = sub.add_parser("check", help="validate public content, links, quizzes, state, and boundary")
    c.set_defaults(func=cmd_check)

    pl = sub.add_parser("pull", help="pull the public repo and the private overlay")
    pl.set_defaults(func=cmd_pull)

    sv = sub.add_parser("save", help="check, commit and push public and private repos")
    sv.add_argument("-m", "--message")
    sv.set_defaults(func=cmd_save)

    b = sub.add_parser("bootstrap", help="restore npx skills and pinned local source checkouts")
    b.add_argument("--skills-only", action="store_true")
    b.add_argument("--sources-only", action="store_true")
    b.add_argument("--agent", default="codex", help="npx skills install target (default: codex)")
    b.set_defaults(func=cmd_bootstrap)

    i = sub.add_parser("init", help="create a new private overlay skeleton for a learner")
    i.add_argument("--overlay", help="target overlay directory (default: .study)")
    i.set_defaults(func=cmd_init)

    rs = sub.add_parser("reset", help="archive and reset personal progress for a track")
    rs.add_argument("track", nargs="?")
    rs.add_argument("--all", dest="all_tracks", action="store_true")
    rs.add_argument("--yes", action="store_true")
    rs.set_defaults(func=cmd_reset)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return int(args.func(args) or 0)
    except StudyError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
