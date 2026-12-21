"""Compare render, presentation and memory reports from the last Vodka session."""
import argparse
import re
from statistics import median

BUILD = re.compile(r"VODKA-BUILD-ID:([a-zA-Z0-9.-]+)")
TIME = re.compile(r"(\d{4}-\d\d-\d\d)T(\d\d:\d\d:\d\d)")
BASE = re.compile(r"host: ([\d.]+) fps, .*? (\d+) draws/frame")
SHOWN = re.compile(r"XeSS frame generation: [\d.]+ presents a second, ([\d.]+) pictures shown")
FIELD = re.compile(r"\b(\w+)=(-?\d+(?:\.\d+)?)\b")
WAITS = ("present_ms", "gpu_wait_ms", "pso_wait_ms")


def collect(lines):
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
            windows.setdefault(key, {}).setdefault("base", []).append(float(match[1]))
        elif match := SHOWN.search(line):
            windows.setdefault(key, {}).setdefault("shown", []).append(float(match[1]))
        elif "card memory summary" in line or "hitch:" in line:
            fields = {k: float(v) for k, v in FIELD.findall(line)}
            if "card memory summary" in line and fields.get("budget_mb") and "card_mb" in fields:
                windows.setdefault(key, {}).setdefault("memory", []).append(fields)
            elif "hitch:" in line and any(k in fields for k in WAITS):
                windows.setdefault(key, {}).setdefault("hitches", []).append(fields)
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=argparse.FileType("r", encoding="utf-8", errors="replace"))
    build, windows = collect(parser.parse_args().log)
    if not windows:
        parser.error("No timed reports in last session")
    print(f"Build {build}. Includes menus and loading. Missing reports shown as -.")
    print("FPS columns are medians of periodic reports. Wait medians in ms cover logged hitches only.")
    print("VRAM and unused title heap space in MiB at last report. Budget windows grouped by end time.")
    print("UTC               Base   XeSS   VRAM/budget  At limit    Slack  Hitches  Present      GPU      PSO")
    for stamp, window in windows.items():
        print(stamp, " ".join(v.rjust(width) for v, width in zip(summarize(window), (5,6,13,9,8,8,8,8,8))))
