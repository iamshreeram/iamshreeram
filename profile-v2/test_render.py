"""Tests for profile-v2/render.py  (run: python3 -m unittest -v profile-v2/test_render.py  or  cd profile-v2 && python3 -m unittest -v)"""
import os
import re
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.setdefault("PROFILE_COLUMNS", "3")

import render  # noqa: E402

TZ = ZoneInfo("Asia/Kolkata")
SCHEDULE = [
    {"from": "05:00", "to": "11:00", "theme": "orange", "label": "morning"},
    {"from": "11:00", "to": "17:00", "theme": "aurora", "label": "afternoon"},
    {"from": "17:00", "to": "21:00", "theme": "synth", "label": "evening"},
    {"from": "21:00", "to": "05:00", "theme": "green", "label": "night"},
]


def at(h, m=0, day=3):
    return datetime(2026, 12, day, h, m, tzinfo=TZ)


class TimeWindows(unittest.TestCase):
    def test_boundaries_are_half_open(self):
        pick = lambda h, m=0: render.pick_entry(SCHEDULE, at(h, m))["label"]
        self.assertEqual(pick(5, 0), "morning")
        self.assertEqual(pick(10, 59), "morning")
        self.assertEqual(pick(11, 0), "afternoon")      # 'to' is exclusive, next 'from' wins
        self.assertEqual(pick(17, 0), "evening")
        self.assertEqual(pick(21, 0), "night")

    def test_midnight_wraparound(self):
        pick = lambda h, m=0: render.pick_entry(SCHEDULE, at(h, m))["label"]
        self.assertEqual(pick(23, 59), "night")
        self.assertEqual(pick(0, 0), "night")
        self.assertEqual(pick(4, 59), "night")

    def test_every_minute_of_day_matches_exactly_one_slot(self):
        for minute in range(24 * 60):
            hits = [e for e in SCHEDULE if render.in_window(minute, e["from"], e["to"])]
            self.assertEqual(len(hits), 1, f"minute {minute} matched {len(hits)} slots")

    def test_gap_falls_back_to_first_entry(self):
        gappy = [{"from": "06:00", "to": "07:00", "theme": "orange", "label": "x"}]
        self.assertEqual(render.pick_entry(gappy, at(12))["label"], "x")

    def test_equal_from_to_means_all_day(self):
        self.assertTrue(render.in_window(0, "00:00", "00:00"))
        self.assertTrue(render.in_window(1439, "00:00", "00:00"))

    def test_bad_time_string_raises(self):
        with self.assertRaises(ValueError):
            render.to_min("25:00")
        with self.assertRaises(ValueError):
            render.to_min("noon")

    def test_timezone_matters(self):
        cfg = {"mode": "mix", "timezone": "Asia/Kolkata", "mix": {"schedule": SCHEDULE}}
        utc_noon = datetime(2026, 12, 3, 12, 0, tzinfo=ZoneInfo("UTC"))      # 17:30 IST -> evening
        self.assertEqual(render.choose(cfg, utc_noon)["label"], "evening")
        cfg["timezone"] = "UTC"                                               # 12:00 UTC -> afternoon
        self.assertEqual(render.choose(cfg, utc_noon)["label"], "afternoon")


class Strategies(unittest.TestCase):
    def cfg(self, **over):
        c = {"mode": "rotate", "timezone": "Asia/Kolkata",
             "rotate": {"strategy": "cycle", "cycle_hours": 3,
                        "cycle": ["04-flame-observability", "05-genome-helix", "06-orbit-skills"]}}
        c["rotate"].update(over)
        return c

    def test_cycle_advances_every_n_hours_and_wraps(self):
        c = self.cfg()
        base = datetime(2026, 12, 3, 0, 0, tzinfo=ZoneInfo("UTC"))
        seen = [render.choose(c, base.replace(hour=h))["key"] for h in (0, 2, 3, 5, 6, 9, 12)]
        self.assertEqual(seen[0], seen[1])               # same 3h block
        self.assertNotEqual(seen[1], seen[2])            # boundary advances
        self.assertEqual(len(set(seen)), 3)              # all three variants appear
        self.assertEqual(seen[2], seen[3])

    def test_cycle_rejects_empty_list(self):
        with self.assertRaises(ValueError):
            render.choose(self.cfg(cycle=[]), at(1))

    def test_cycle_rejects_nonpositive_hours(self):
        with self.assertRaises(ValueError):
            render.choose(self.cfg(cycle_hours=0), at(1))

    def test_unknown_mode_raises(self):
        with self.assertRaises(ValueError):
            render.choose({"mode": "chaos", "timezone": "UTC"}, at(1))

    def test_unknown_timezone_raises(self):
        with self.assertRaises(ValueError):
            render.choose({"mode": "fixed", "timezone": "Mars/Olympus", "fixed": {"variant": "14-synthwave"}}, at(1))


class Rendering(unittest.TestCase):
    def test_render_is_idempotent_for_same_slot(self):
        cfg = render.load_config(HERE.parent / "profile.config.toml")
        a, _ = render.render(cfg, at(18, 5))
        b, _ = render.render(cfg, at(18, 55))            # same evening slot, different minute
        self.assertEqual(a, b, "README must not change within a slot (no timestamps)")

    def test_different_slots_differ(self):
        cfg = render.load_config(HERE.parent / "profile.config.toml")
        self.assertNotEqual(render.render(cfg, at(8))[0], render.render(cfg, at(19))[0])

    def test_all_referenced_assets_exist_for_every_slot_and_mode(self):
        cfg = render.load_config(HERE.parent / "profile.config.toml")
        missing = render.check_assets(cfg)
        self.assertEqual(missing, [], f"missing assets: {missing[:5]}")

    def test_five_favourite_variants_exist_in_rotate_schedule(self):
        cfg = render.load_config(HERE.parent / "profile.config.toml")
        used = {e["variant"] for e in cfg["rotate"]["schedule"]}
        for v in ("04-flame-observability", "05-genome-helix", "06-orbit-skills", "09-bento", "14-synthwave"):
            self.assertIn(v, used)

    def test_mix_contains_all_five_looks(self):
        cfg = render.load_config(HERE.parent / "profile.config.toml")
        text, _ = render.render({**cfg, "mode": "mix"}, at(19))
        for needle in ("mix-banner-", "mix-helix-", "mix-radar-", "mix-orbit-", "mix-flame-"):
            self.assertIn(needle, text)

    def test_mix_assets_use_a_single_theme_per_render(self):
        cfg = render.load_config(HERE.parent / "profile.config.toml")
        text, info = render.render({**cfg, "mode": "mix"}, at(19))
        themes = set(re.findall(r"(?:mix-\w+|cards-now|marquee|footer-wave)-(\w+)\.svg", text))
        themes |= set(re.findall(r"cards/[\w-]+-(\w+)\.svg", text))
        self.assertEqual(themes, {info["key"]})

    def test_footer_toggle(self):
        cfg = render.load_config(HERE.parent / "profile.config.toml")
        on, _ = render.render({**cfg, "show_footer": True}, at(8))
        off, _ = render.render({**cfg, "show_footer": False}, at(8))
        self.assertIn("profile.config.toml", on)
        self.assertNotIn("profile.config.toml", off)

    def test_write_only_when_changed(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "README.md"
            self.assertTrue(render.write_if_changed(out, "hello\n"))
            self.assertFalse(render.write_if_changed(out, "hello\n"))
            self.assertTrue(render.write_if_changed(out, "hello2\n"))


class CompactCards(unittest.TestCase):
    def test_default_three_columns(self):
        import make_readmes
        self.assertEqual(make_readmes.CARD_W, "32%")

    def test_card_svg_is_small(self):
        svg = (HERE.parent / "assets" / "cards" / "mini-domain-orange.svg").read_text()
        w = int(re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).group(1))
        h = int(re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).group(2))
        self.assertLessEqual(w, 300)
        self.assertLessEqual(h, 90)


class CycleSvg(unittest.TestCase):
    """Pure-SVG theme cycling: no JS, no Action. One file crossfades through every theme."""

    @classmethod
    def setUpClass(cls):
        import make_assets as ma
        cls.ma = ma
        cls.svgs = [ma.banner_synth(ma.THEMES[t]) for t in ma.MIX_THEMES]
        cls.out = ma.cycle_svg(cls.svgs, "test")

    def test_is_valid_xml_with_one_layer_per_theme(self):
        import xml.etree.ElementTree as ET
        root = ET.fromstring(self.out)
        layers = [g for g in root if g.tag.endswith("}g")]
        self.assertEqual(len(layers), len(self.ma.MIX_THEMES))

    def test_no_scripts_or_external_refs(self):
        low = self.out.lower()
        for bad in ("<script", "onload=", "onclick=", "http://www.w3.org/1999/xlink", "href=\"http"):
            self.assertNotIn(bad, low)

    def test_ids_are_unique_across_layers(self):
        ids = re.findall(r'\sid="([^"]+)"', self.out)
        self.assertEqual(len(ids), len(set(ids)), "duplicate ids would make layers steal each other's gradients/clips")
        refs = set(re.findall(r"url\(#([^)]+)\)", self.out))
        self.assertTrue(refs <= set(ids), f"dangling references: {sorted(refs - set(ids))[:5]}")

    def test_first_frame_shows_first_theme_only(self):
        layers = re.findall(r'<g display="(\w+)" opacity="([\d.]+)"><animate', self.out)
        self.assertEqual(layers[0], ("inline", "1"))
        for disp, op in layers[1:]:
            self.assertEqual((disp, op), ("none", "0"))

    def test_keytimes_are_monotonic_and_span_0_to_1(self):
        for kt in re.findall(r'keyTimes="([^"]+)"', self.out):
            v = [float(x) for x in kt.split(";")]
            self.assertEqual(v[0], 0.0)
            self.assertEqual(v[-1], 1.0)
            self.assertEqual(v, sorted(v))

    def test_values_and_keytimes_have_equal_length(self):
        for m in re.finditer(r'values="([^"]+)" keyTimes="([^"]+)"', self.out):
            if m.group(1).count(";") != m.group(2).count(";"):
                self.fail("values/keyTimes length mismatch")

    def test_loop_duration_is_slot_times_themes(self):
        want = self.ma.CYCLE_SLOT * len(self.ma.MIX_THEMES)
        self.assertIn(f'dur="{want:g}s"', self.out)

    def test_crossfade_never_leaves_screen_blank(self):
        # at any instant the sum of layer opacities must be >= 1 (linear crossfade keeps it exactly 1)
        S, f, n = self.ma.CYCLE_SLOT, self.ma.CYCLE_FADE, len(self.ma.MIX_THEMES)
        T = S * n

        def opacity(i, t):
            t %= T
            if i == 0:
                pts = [(0, 1), (S - f, 1), (S, 0), (T - f, 0), (T, 1)]
            elif i == n - 1:
                pts = [(0, 0), (i * S - f, 0), (i * S, 1), (T - f, 1), (T, 0)]
            else:
                pts = [(0, 0), (i * S - f, 0), (i * S, 1), ((i + 1) * S - f, 1), ((i + 1) * S, 0), (T, 0)]
            for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
                if t0 <= t <= t1:
                    return v0 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)
            return 0

        for k in range(0, int(T * 10) + 1):
            t = k / 10
            total = sum(opacity(i, t) for i in range(n))
            self.assertAlmostEqual(total, 1.0, places=6, msg=f"t={t}")

    def test_cycle_readme_references_only_existing_assets(self):
        import make_readmes
        body = make_readmes.V["21-auto-cycle"]
        refs = re.findall(r'(?:src|srcset)="(assets/[^"]+)"', body)
        self.assertGreater(len(refs), 10)
        for rel in refs:
            self.assertTrue((HERE.parent / rel).exists(), rel)
        self.assertNotIn("<script", body.lower())


if __name__ == "__main__":
    unittest.main()
