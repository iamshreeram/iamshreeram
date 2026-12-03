#!/usr/bin/env python3
"""Render README.md from profile.config.toml according to the current time.

  mode = "mix"     one layout blending the 5 favourites; only the THEME changes by time of day
  mode = "rotate"  the whole layout rotates between your favourite variants (schedule or cycle)
  mode = "fixed"   always the same variant

Usage
  python3 profile-v2/render.py                  # write ./README.md for "now"
  python3 profile-v2/render.py --dry-run        # show what would be chosen, write nothing
  python3 profile-v2/render.py --now 2026-12-03T19:30 --out /tmp/README.md
  python3 profile-v2/render.py --check          # validate config + every referenced asset exists
  python3 profile-v2/render.py --list           # show the schedule

The output has no timestamps, so README.md only changes when the slot changes (few commits per day).
"""
import argparse
import os
import re
import sys
import tomllib
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
DEFAULT_CONFIG = ROOT / "profile.config.toml"
MODES = ("mix", "rotate", "fixed")
_TIME_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")


# ------------------------------------------------------------------ config + time
def load_config(path=DEFAULT_CONFIG):
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    # must be set before make_readmes is imported (it reads it at import time)
    os.environ["PROFILE_COLUMNS"] = str(cfg.get("projects", {}).get("columns", 3))
    return cfg


def to_min(hhmm):
    m = _TIME_RE.match(str(hhmm))
    if not m:
        raise ValueError(f"bad time {hhmm!r}: expected 24h HH:MM")
    return int(m.group(1)) * 60 + int(m.group(2))


def in_window(now_min, frm, to):
    """[from, to) in minutes; wraps past midnight when from > to; from == to means all day."""
    a, b = to_min(frm), to_min(to)
    if a == b:
        return True
    return a <= now_min < b if a < b else (now_min >= a or now_min < b)


def pick_entry(entries, now):
    if not entries:
        raise ValueError("schedule is empty")
    n = now.hour * 60 + now.minute
    for e in entries:
        if in_window(n, e["from"], e["to"]):
            return e
    return entries[0]  # gap in the schedule: fall back to the first entry


def _tz(cfg):
    name = cfg.get("timezone", "UTC")
    try:
        return ZoneInfo(name)
    except (ZoneInfoNotFoundError, ValueError) as exc:
        raise ValueError(f"unknown timezone {name!r}") from exc


def choose(cfg, now):
    """-> {'mode', 'key' (variant name or theme), 'label'}"""
    mode = cfg.get("mode", "mix")
    if mode not in MODES:
        raise ValueError(f"mode must be one of {MODES}, got {mode!r}")
    local = now.astimezone(_tz(cfg))
    if mode == "fixed":
        return {"mode": mode, "key": cfg["fixed"]["variant"], "label": "fixed"}
    if mode == "mix":
        e = pick_entry(cfg["mix"]["schedule"], local)
        return {"mode": mode, "key": e["theme"], "label": e.get("label", e["theme"])}
    r = cfg["rotate"]
    strategy = r.get("strategy", "schedule")
    if strategy == "schedule":
        e = pick_entry(r["schedule"], local)
        return {"mode": mode, "key": e["variant"], "label": e.get("label", e["variant"])}
    if strategy == "cycle":
        hours = int(r.get("cycle_hours", 3))
        cycle = r.get("cycle", [])
        if hours <= 0:
            raise ValueError("cycle_hours must be > 0")
        if not cycle:
            raise ValueError("cycle list is empty")
        idx = int(local.timestamp() // 3600 // hours) % len(cycle)
        return {"mode": mode, "key": cycle[idx], "label": f"cycle-{idx + 1}of{len(cycle)}"}
    raise ValueError(f"unknown rotate strategy {strategy!r}")


# ------------------------------------------------------------------ rendering
def _readmes():
    import make_readmes  # imported lazily so PROFILE_COLUMNS is already set
    return make_readmes


def body_for(mode, key):
    mr = _readmes()
    if mode == "mix":
        from make_assets import MIX_THEMES
        if key not in MIX_THEMES:
            raise ValueError(f"unknown theme {key!r}; choose from {sorted(MIX_THEMES)}")
        return mr.mix_readme(key)
    if key not in mr.V:
        raise ValueError(f"unknown variant {key!r}; choose from {sorted(mr.V)}")
    return mr.V[key]


def footer(info):
    return (f'\n<p align="center"><sub>{info["label"]} edition &middot; {info["key"]} &middot; '
            f'auto-rotated from profile.config.toml</sub></p>\n')


def render(cfg, now=None):
    now = now or datetime.now(_tz(cfg))
    info = choose(cfg, now)
    text = body_for(info["mode"], info["key"]).rstrip() + "\n"
    if cfg.get("show_footer", True):
        text += footer(info)
    return text, info


def write_if_changed(path, text):
    path = Path(path)
    if path.exists() and path.read_text(encoding="utf-8") == text:
        return False
    path.write_text(text, encoding="utf-8")
    return True


def all_bodies(cfg):
    """Every (key, body) this config could ever produce, for validation."""
    out = []
    if "mix" in cfg:
        out += [(e["theme"], body_for("mix", e["theme"])) for e in cfg["mix"]["schedule"]]
    if "rotate" in cfg:
        r = cfg["rotate"]
        names = [e["variant"] for e in r.get("schedule", [])] + list(r.get("cycle", []))
        out += [(n, body_for("rotate", n)) for n in dict.fromkeys(names)]
    if "fixed" in cfg:
        out.append((cfg["fixed"]["variant"], body_for("fixed", cfg["fixed"]["variant"])))
    return out


def check_assets(cfg):
    missing = []
    for key, body in all_bodies(cfg):
        for rel in re.findall(r'(?:src|srcset)="(assets/[^"]+)"', body):
            if not (ROOT / rel).exists():
                missing.append((key, rel))
    return missing


# ------------------------------------------------------------------ cli
def parse_now(s, cfg):
    dt = datetime.fromisoformat(s)
    return dt if dt.tzinfo else dt.replace(tzinfo=_tz(cfg))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--out", default=str(ROOT / "README.md"))
    ap.add_argument("--now", help="ISO time to simulate, e.g. 2026-12-03T19:30 (interpreted in config timezone)")
    ap.add_argument("--mode", choices=MODES, help="override config mode for this run")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    try:
        cfg = load_config(a.config)
        if a.mode:
            cfg["mode"] = a.mode
        if a.check:
            bodies = all_bodies(cfg)
            missing = check_assets(cfg)
            print(f"config ok: {len(bodies)} layouts, {len(missing)} missing assets")
            for k, rel in missing[:20]:
                print(f"  MISSING {rel}  (needed by {k})")
            return 1 if missing else 0
        if a.list:
            sec = cfg.get(cfg.get("mode", "mix"), {})
            for e in sec.get("schedule", []):
                print(f'{e["from"]}-{e["to"]}  {e.get("theme") or e.get("variant")}  ({e.get("label", "")})')
            if sec.get("strategy") == "cycle":
                print(f'cycle every {sec.get("cycle_hours", 3)}h: {sec.get("cycle")}')
            return 0
        now = parse_now(a.now, cfg) if a.now else None
        text, info = render(cfg, now)
    except (ValueError, KeyError, FileNotFoundError, tomllib.TOMLDecodeError) as exc:
        print(f"render: error: {exc}", file=sys.stderr)
        return 2
    if a.dry_run:
        print(f'render: dry-run mode={info["mode"]} label={info["label"]} key={info["key"]} ({len(text)} bytes)')
        return 0
    changed = write_if_changed(a.out, text)
    print(f'render: mode={info["mode"]} label={info["label"]} key={info["key"]} -> {a.out} ({"changed" if changed else "unchanged"})')
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a", encoding="utf-8") as f:
            f.write(f'label={info["label"]}\nkey={info["key"]}\nchanged={"true" if changed else "false"}\n')
    return 0


if __name__ == "__main__":
    sys.exit(main())
