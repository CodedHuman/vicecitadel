import unittest
from session_windows import collect, summarize


class SessionTests(unittest.TestCase):
    def test_final_session_and_independent_rates(self):
        stamp = "2026-12-21T05:59:03Z "
        build, windows = collect([
            stamp + "host: 1 fps, x 10 draws/frame",
            "VODKA-BUILD-ID:new;",
            stamp + "host: 13 fps, x 3000 draws/frame",
            stamp + "host: 15 fps, x 3000 draws/frame",
            stamp + "XeSS frame generation: 13 presents a second, 26 pictures shown",
            stamp + "hitch: dt_ms=130 present_ms=52 gpu_wait_ms=0",
        ])
        self.assertEqual(build, "new")
        self.assertEqual(summarize(windows["2026-12-21 05:59"]),
                         ["14.0","26.0","-","-","-","1","52.0","0.0","-"])

    def test_weight_by_sample_count(self):
        stamp = "2026-12-21T05:59:03Z card memory summary budget_mb=7000 "
        _, windows = collect([stamp + "card_mb=7200 at_budget_samples=50 budget_samples=100",
                              stamp + "card_mb=6800 at_budget_samples=0 budget_samples=900 title_heaps_mb=128 title_taken_mb=111"])
        self.assertEqual(summarize(next(iter(windows.values())))[2:5], ["6800/7000","5.0%","17"])

    def test_no_stale_data(self):
        self.assertEqual(collect(["2026-12-21T05:59:03Z hitch: present_ms=1", "VODKA-BUILD-ID:last;"]), ("last", {}))

    def test_active_xess_pairs_skip_paused_minutes_and_keep_matching_memory(self):
        stamp = "2026-12-21T05:59:03Z "
        _, windows = collect([
            "2026-12-21T05:58:00Z XeSS frame generation: 30 presents a second, 30 pictures shown",
            stamp + "host: 30 fps, x 50 draws/frame",
            stamp + "card memory summary card_mb=7012 budget_mb=7010",
            stamp + "XeSS frame generation: 0 presents a second, 0 pictures shown",
            stamp + "XeSS frame generation: 30 presents a second, 30 pictures shown",
            stamp + "XeSS frame generation: 14 presents a second, 27.9 pictures shown",
        ], xess_active=True)
        self.assertEqual(list(windows), ["2026-12-21 05:59"])
        self.assertEqual(summarize(next(iter(windows.values())))[:3], ["14.0", "27.9", "7012/7010"])

    def test_usage_and_budget_changes_are_independent(self):
        from session_windows import changes

        rows = {}
        for i in range(6):
            self.assertIsNone(changes(rows))
            rows[str(i)] = {
                "base": [27 if i < 3 else 18],
                "memory": [{"card_mb": 6000 if i < 3 else 6400,
                            "budget_mb": 6900 if i < 3 else 6500}],
            }
        rows["0"]["memory"] *= 100
        rows["1"]["memory"] = [{"card_mb": 9999, "budget_mb": 6900}]
        rows["6"] = {"memory": [{"card_mb": 10, "budget_mb": 6000}]}
        rows["7"] = {"base": [5]}
        self.assertIn("base -9.0 FPS, VRAM +400 MiB, budget -400 MiB, headroom -800 MiB",
                      changes(rows))
