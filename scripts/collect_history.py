#!/usr/bin/env python3
"""Read-only digest of Claude Code session history for a date range.

Part of the work-status plugin. Shared by the daily-timesheet and
weekly-status skills.

Reads <config>/projects/*/*.jsonl, where <config> is $CLAUDE_CONFIG_DIR if set,
otherwise ~/.claude (works on Windows, macOS and Linux). The Claude desktop
Code tab, the VS Code extension and the CLI all write there; Claude in Chrome
actions are tool calls inside those sessions. Writes nothing. Prints a compact
per-day digest.

Days are cut at midnight in the user's own time zone: --tz, else the
"Time zone" line of the work-status profile, else this machine's local zone.

Never prints tool results. Prompts and replies are truncated and long
token-like strings are masked.

Usage:
  python -I collect_history.py --start 2026-12-21 --end 2026-12-25
  python -I collect_history.py --start 2026-12-22 --end 2026-12-22 --max-prompts 10
  python -I collect_history.py --start 2026-12-22 --end 2026-12-22 --tz Asia/Kolkata
  python -I collect_history.py --start 2026-12-22 --end 2026-12-22 --tz +05:30
  python -I collect_history.py --paths --check
"""
import argparse
import collections
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path, PureWindowsPath
from urllib.parse import urlparse

try:
    from zoneinfo import ZoneInfo  # Python 3.9+
except ImportError:  # pragma: no cover
    ZoneInfo = None

SECRET = re.compile(r"[A-Za-z0-9_\-+/=.]{28,}")
SKIP_PREFIXES = (
    "<system-reminder", "<command-", "<local-command", "[Request interrupted",
    "This session is being continued", "Caveat:", "<ide_", "<task-notification",
    "<side-sessions-event", "<ci-monitor-event", "<artifact-", "<browser_instruction",
    "<available-deferred-tools", "<user-prompt-submit-hook",
)
# Generic defaults. Add or override per person in the profile's
# "Commands to note" section, one line each:  - <label> => <regex>
DEFAULT_NOTABLE = [
    ("git commit/push/merge", r"\bgit\s+(commit|push|merge)\b"),
    ("tests run", r"\b(pytest|unittest|jest|vitest|mocha|npm\s+(run\s+)?test|yarn\s+test|"
                  r"pnpm\s+test|go\s+test|cargo\s+test|mvn\s+test|gradle\w*\s+test|dotnet\s+test)\b"),
    ("build", r"\b(npm\s+run\s+build|yarn\s+build|pnpm\s+build|mvn\s+(package|install)|"
              r"gradle\w*\s+build|dotnet\s+build|cargo\s+build|go\s+build)\b"),
    ("deploy", r"\b(deploy\w*|kubectl\s+apply|helm\s+(install|upgrade)|terraform\s+apply|serverless\s+deploy)\b"),
    ("docker", r"\bdocker(-compose)?\s+(build|run|compose|push)\b"),
    ("cloud cli", r"(^|[\s;&|])(az|aws|gcloud)\s+\w+"),
    ("db migration", r"\b(alembic|flyway|liquibase|prisma\s+migrate|manage\.py\s+migrate)\b"),
]
BROWSER_PREFIXES = ("mcp__claude-in-chrome__", "mcp__Claude_Browser__", "mcp__remote-devices__Claude_Browser__")
OFFSET_RX = re.compile(r"^(UTC|GMT)?\s*([+-])(\d{1,2}):?(\d{2})?$", re.I)


# ---------------------------------------------------------------- paths

def config_dir():
    env = os.environ.get("CLAUDE_CONFIG_DIR")
    return Path(env).expanduser() if env else Path.home() / ".claude"


def default_profile_path():
    return config_dir() / "work-status" / "profile.md"


# ---------------------------------------------------------------- profile

def read_profile(path):
    """Return (time_zone, utc_offset, notable_lines) from the markdown profile, or empty values."""
    tz_name, offset, notable = None, None, []
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return tz_name, offset, notable
    section = ""
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("#"):
            section = line.lstrip("#").strip().lower()
            continue
        m = re.match(r"^-\s*Time zone:\s*([^\s(<]+)", line, re.I)
        if m:
            tz_name = m.group(1)
            continue
        m = re.match(r"^-\s*UTC offset fallback:\s*([^\s<]+)", line, re.I)
        if m:
            offset = m.group(1)
            continue
        if section.startswith("commands to note") and line.startswith("-") and "=>" in line:
            label, rx = line[1:].split("=>", 1)
            if label.strip() and rx.strip():
                notable.append((label.strip(), rx.strip()))
    return tz_name, offset, notable


def build_notable(extra):
    merged = collections.OrderedDict(DEFAULT_NOTABLE)
    for label, rx in extra:
        merged[label] = rx  # same label overrides a default
    out = []
    for label, rx in merged.items():
        try:
            out.append((label, re.compile(rx)))
        except re.error as e:
            print(f"warning: skipped command pattern '{label}': {e}", file=sys.stderr)
    return out


# ---------------------------------------------------------------- time zone

def parse_tz(value):
    """IANA name (Asia/Kolkata), fixed offset (+05:30, UTC-4) or 'local'. Raises ValueError."""
    if not value or value.lower() == "local":
        return datetime.now().astimezone().tzinfo, "machine local time"
    m = OFFSET_RX.match(value.strip())
    if m:
        sign = 1 if m.group(2) == "+" else -1
        delta = timedelta(hours=int(m.group(3)), minutes=int(m.group(4) or 0))
        return timezone(sign * delta), f"UTC{m.group(2)}{int(m.group(3)):02d}:{int(m.group(4) or 0):02d}"
    if ZoneInfo is None:
        raise ValueError("this Python has no zoneinfo module (needs Python 3.9+)")
    try:
        return ZoneInfo(value), value
    except Exception:
        raise ValueError(
            f"time zone '{value}' is not available on this machine. On Windows, either run "
            f"'pip install tzdata' or pass a fixed offset such as --tz +05:30"
        )


def choose_tz(cli_tz, prof_tz, prof_offset):
    if cli_tz:
        return parse_tz(cli_tz)
    if prof_tz:
        try:
            return parse_tz(prof_tz)
        except ValueError:
            if prof_offset:
                tz, label = parse_tz(prof_offset)
                return tz, label + " (profile offset fallback)"
            raise
    if prof_offset:
        return parse_tz(prof_offset)
    return parse_tz("local")


# ---------------------------------------------------------------- digest helpers (unchanged logic)

def clean(text, n):
    text = SECRET.sub("[masked]", " ".join(str(text).split()))
    return text if len(text) <= n else text[: n - 1] + "…"


def text_of(content):
    """Typed text of a user message, or None if it is a tool result etc."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text"]
        has_result = any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content)
        if parts and not has_result:
            return "\n".join(parts)
    return None


def to_tz(ts, tz):
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(tz)


# ---------------------------------------------------------------- modes

def show_paths(root, profile, check, tz_label):
    print(f"Claude config folder : {config_dir()}")
    print(f"History folder       : {root}  ({'found' if root.is_dir() else 'NOT FOUND'})")
    print(f"Profile              : {profile}  ({'found' if profile.is_file() else 'not created yet'})")
    print(f"Personal templates   : {profile.parent / 'templates'}")
    print(f"Last weekly status   : {profile.parent / 'last-weekly-status.md'}")
    print(f"Time zone in use     : {tz_label}")
    local = datetime.now().astimezone()
    print(f"Machine local time   : {local:%Y-%m-%d %H:%M} (UTC{local:%z})")
    if check:
        files = list(root.glob("*/*.jsonl")) if root.is_dir() else []
        print(f"Session files found  : {len(files)}")
        if files:
            newest = max(f.stat().st_mtime for f in files)
            print(f"Newest session file  : {datetime.fromtimestamp(newest):%Y-%m-%d %H:%M}")
        print(f"Python               : {sys.version.split()[0]} ({sys.platform})")


def main():
    ap = argparse.ArgumentParser(description="Read-only digest of local Claude Code history.")
    ap.add_argument("--start", help="first day, YYYY-MM-DD (user's local date)")
    ap.add_argument("--end", help="last day, YYYY-MM-DD (user's local date)")
    ap.add_argument("--max-prompts", type=int, default=12, help="prompts shown per session per day")
    ap.add_argument("--tz", help="IANA zone (Asia/Kolkata), offset (+05:30) or 'local'; default: profile, then machine")
    ap.add_argument("--history-dir", help="override the history folder (default <config>/projects)")
    ap.add_argument("--profile", help="override the profile path (default <config>/work-status/profile.md)")
    ap.add_argument("--paths", action="store_true", help="print the paths this machine uses and exit")
    ap.add_argument("--check", action="store_true", help="with --paths: also count session files")
    a = ap.parse_args()

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    root = Path(a.history_dir).expanduser() if a.history_dir else config_dir() / "projects"
    profile = Path(a.profile).expanduser() if a.profile else default_profile_path()
    prof_tz, prof_offset, prof_notable = read_profile(profile)
    try:
        tz, tz_label = choose_tz(a.tz, prof_tz, prof_offset)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(2)

    if a.paths or a.check:
        show_paths(root, profile, a.check, tz_label)
        return
    if not a.start or not a.end:
        ap.error("--start and --end are required (or use --paths)")
    try:
        start = date.fromisoformat(a.start)
        end = date.fromisoformat(a.end)
    except ValueError:
        ap.error("dates must be YYYY-MM-DD")
    if end < start:
        ap.error("--end is before --start")
    if not root.is_dir():
        print(f"error: Claude Code history folder not found: {root}", file=sys.stderr)
        sys.exit(3)

    notable = build_notable(prof_notable)
    titles = {}
    days = collections.defaultdict(lambda: collections.defaultdict(lambda: {
        "prompts": [], "seen": set(), "first": None, "last": None, "tools": collections.Counter(),
        "files": [], "notable": collections.Counter(), "hosts": set(), "reply": "",
        "project": "", "entry": "", "branch": "",
    }))
    files_scanned = 0

    for f in sorted(root.glob("*/*.jsonl")):
        # Skip files last written before the range (one day of slack for zone differences).
        mdate = datetime.fromtimestamp(f.stat().st_mtime, tz).date()
        if mdate < start - timedelta(days=1):
            continue
        files_scanned += 1
        with f.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    d = json.loads(line)
                except Exception:
                    continue
                if not isinstance(d, dict):
                    continue
                t = d.get("type")
                sid = d.get("sessionId") or f.stem
                if t == "ai-title" and d.get("aiTitle"):
                    titles[sid] = d["aiTitle"]
                    continue
                if t not in ("user", "assistant", "queue-operation") or not d.get("timestamp"):
                    continue
                if d.get("isSidechain"):
                    continue
                try:
                    ldt = to_tz(d["timestamp"], tz)
                except Exception:
                    continue
                if not (start <= ldt.date() <= end):
                    continue
                s = days[ldt.date()][sid]
                s["first"] = min(filter(None, [s["first"], ldt]))
                s["last"] = max(filter(None, [s["last"], ldt]))
                if d.get("cwd"):
                    # PureWindowsPath also splits on "/", so this works for paths from any OS.
                    s["project"] = PureWindowsPath(d["cwd"]).name
                s["entry"] = d.get("entrypoint") or s["entry"]
                s["branch"] = d.get("gitBranch") or s["branch"]

                if t == "queue-operation":
                    if d.get("operation") == "enqueue" and isinstance(d.get("content"), str):
                        txt = d["content"].strip()
                    else:
                        continue
                elif t == "user":
                    if d.get("isMeta"):
                        continue
                    txt = text_of((d.get("message") or {}).get("content"))
                    txt = txt.strip() if txt else None
                else:
                    content = (d.get("message") or {}).get("content")
                    if isinstance(content, list):
                        last_text = ""
                        for b in content:
                            if not isinstance(b, dict):
                                continue
                            if b.get("type") == "text" and b.get("text"):
                                last_text = b["text"]
                            elif b.get("type") == "tool_use":
                                name = b.get("name", "?")
                                inp = b.get("input") or {}
                                s["tools"][name] += 1
                                if name in ("Edit", "Write", "NotebookEdit", "MultiEdit"):
                                    p = inp.get("file_path") or inp.get("notebook_path")
                                    if p:
                                        s["files"].append(PureWindowsPath(p).name)
                                elif name in ("Bash", "PowerShell"):
                                    cmd = inp.get("command", "")
                                    for label, rx in notable:
                                        if rx.search(cmd):
                                            s["notable"][label] += 1
                                elif name.startswith(BROWSER_PREFIXES):
                                    u = inp.get("url")
                                    if u:
                                        host = urlparse(u if "//" in u else "//" + u).netloc
                                        if host:
                                            s["hosts"].add(host)
                        if last_text:
                            s["reply"] = last_text
                    continue

                if not txt or txt.startswith(SKIP_PREFIXES):
                    continue
                if txt.startswith("<pasted_content"):
                    txt = "[pasted text] " + re.sub(r"<[^>]+>", " ", txt)
                key = clean(txt, 80)
                if key in s["seen"]:
                    continue
                s["seen"].add(key)
                s["prompts"].append(clean(txt, 200))

    print(f"Digest {start} to {end} | time zone: {tz_label} | session files scanned: {files_scanned}")
    print("Source: Claude Code history only (desktop Code tab, VS Code extension, CLI, and Chrome actions inside them).")
    print("NOT covered: regular claude.ai chats, meetings, work done outside Claude, and anything not committed or confirmed.")
    if not days:
        print("\nNo activity found in this range.")
        return
    for day in sorted(days):
        print(f"\n== {day} ({day.strftime('%a')}) ==")
        for sid, s in sorted(days[day].items(), key=lambda kv: kv[1]["first"]):
            title = titles.get(sid, "(untitled)")
            n_tools = sum(s["tools"].values())
            print(f"- [{s['project'] or '?'} | {s['entry'] or '?'} | {s['branch'] or '-'}] {clean(title, 90)} "
                  f"{s['first']:%H:%M}-{s['last']:%H:%M}, {len(s['prompts'])} prompts, {n_tools} tool calls")
            for p in s["prompts"][: a.max_prompts]:
                print(f"    > {p}")
            if len(s["prompts"]) > a.max_prompts:
                print(f"    > (+{len(s['prompts']) - a.max_prompts} more prompts)")
            if s["files"]:
                uniq = list(dict.fromkeys(s["files"]))
                print(f"    files edited ({len(uniq)}): {', '.join(uniq[:15])}{' …' if len(uniq) > 15 else ''}")
            if s["notable"]:
                print("    commands: " + ", ".join(f"{k} x{v}" for k, v in s["notable"].items()))
            browser = sum(v for k, v in s["tools"].items() if k.startswith(BROWSER_PREFIXES))
            if browser:
                print(f"    browser actions: {browser}; sites: {', '.join(sorted(s['hosts'])) or '-'}")
            if s["reply"]:
                print(f"    last reply: {clean(s['reply'], 400)}")


if __name__ == "__main__":
    main()
