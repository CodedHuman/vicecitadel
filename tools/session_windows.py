"""Compare render, presentation and memory reports from the last Vodka session."""
import argparse
import re
from statistics import median

BUILD = re.compile(r"VODKA-BUILD-ID:([a-zA-Z0-9.-]+)")
TIME = re.compile(r"(\d{4}-\d\d-\d\d)T(\d\d:\d\d:\d\d)")
BASE = re.compile(r"host: ([\d.]+) fps, .*? (\d+) draws/frame")
SHOWN = re.compile(r"XeSS frame generation: ([\d.]+) presents a second, ([\d.]+) pictures shown")
FIELD = re.compile(r"\b(\w+)=(-?\d+(?:\.\d+)?)\b")
WAITS = ("present_ms", "gpu_wait_ms", "pso_wait_ms")


def collect(lines, *, xess_active=False):
    """Bucket periodic reports separately from threshold-triggered hitch records."""
    build, windows = "unknown", {}
    for line in lines:
        if match := BUILD.search(line):
            build, windows = match[1], {}
            continue
        stamp = TIME.search(line)
        if not stamp:
            continue
        key = stamp[1] + " " + stamp[2][:5]
        if match := BASE.search(line):
            if not xess_active:
                windows.setdefault(key, {}).setdefault("base", []).append(float(match[1]))
        elif match := SHOWN.search(line):
            base, shown = map(float, match.groups())
            if xess_active:
                if base <= 0 or shown < 1.9 * base:
                    continue
                windows.setdefault(key, {}).setdefault("base", []).append(base)
            windows.setdefault(key, {}).setdefault("shown", []).append(shown)
        elif "card memory summary" in line or "hitch:" in line:
            fields = {k: float(v) for k, v in FIELD.findall(line)}
            if "card memory summary" in line and fields.get("budget_mb") and "card_mb" in fields:
                windows.setdefault(key, {}).setdefault("memory", []).append(fields)
            elif "hitch:" in line and any(k in fields for k in WAITS):
                windows.setdefault(key, {}).setdefault("hitches", []).append(fields)
    if xess_active:
        windows = {k: w for k, w in windows.items() if w.get("shown")}
    return build, windows


def center(values):
    items = list(values)
    return f"{median(items):.1f}" if items else "-"


def summarize(w):
    mem = w.get("memory", [])
    hitches = w.get("hitches", [])
    total = sum(m.get("budget_samples", 0) for m in mem if "at_budget_samples" in m)
    at = sum(m.get("at_budget_samples", 0) for m in mem if m.get("budget_samples"))
    last = mem[-1] if mem else {}
    card = f"{last['card_mb']:.0f}/{last['budget_mb']:.0f}" if last else "-"
    slack = "-"
    if "title_heaps_mb" in last and "title_taken_mb" in last:
        slack = f"{last['title_heaps_mb'] - last['title_taken_mb']:.0f}"
    return [center(w.get("base", [])), center(w.get("shown", [])), card,
            f"{at/total:.1%}" if total else "-", slack, str(len(hitches)),
            *(center(d[k] for d in hitches if k in d) for k in WAITS)]


def changes(windows):
    """Compare disjoint groups of three minutes with both FPS and budget readings."""
    samples = []
    for stamp, w in sorted(windows.items()):
        mem = [m for m in w.get("memory", []) if m["budget_mb"] > 0]
        if mem and w.get("base"):
            used = median(m["card_mb"] for m in mem)
            budget = median(m["budget_mb"] for m in mem)
            samples.append((stamp, median(w["base"]), used, budget, budget - used))
    if len(samples) < 6:
        return None
    early, late = samples[:3], samples[-3:]
    fps, used, budget, room = (
        median(r[i] for r in late) - median(r[i] for r in early)
        for i in range(1, 5)
    )
    return (f"First vs last three matched minutes ({early[0][0]} to {late[-1][0]} UTC), "
            f"change in medians: base {fps:+.1f} FPS, VRAM {used:+.0f} MiB, "
            f"budget {budget:+.0f} MiB, headroom {room:+.0f} MiB.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=argparse.FileType("r", encoding="utf-8", errors="replace"))
    parser.add_argument("--xess-active", action="store_true", help="Use paired XeSS reports at 1.9x or higher and skip minutes without them.")
    args = parser.parse_args()
    build, windows = collect(args.log, xess_active=args.xess_active)
    if not windows:
        parser.error("No timed reports in last session")
    print(f"Build {build}. Missing reports shown as -.")
    if args.xess_active:
        print("Paired XeSS rates at 1.9x or higher. Memory and waits cover the entire matching minute.")
    else:
        print("Includes menus and loading.")
    print("FPS columns are medians of periodic reports. Wait medians in ms cover logged hitches only.")
    print("VRAM and unused title heap space in MiB at last report. Budget windows grouped by end time.")
    print("UTC               Base   XeSS   VRAM/budget  At limit    Slack  Hitches  Present      GPU      PSO")
    for stamp, window in windows.items():
        print(stamp, " ".join(v.rjust(width) for v, width in zip(summarize(window), (5,6,13,9,8,8,8,8,8))))
    if delta := changes(windows):
        print(delta)
