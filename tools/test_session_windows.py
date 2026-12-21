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
