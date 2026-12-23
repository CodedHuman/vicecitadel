"""Summarize the final Vodka session without printing local paths or saving the log."""
import argparse
import re

POOLS = ("AliasPool", "RayTracing", "Copies", "Streamed", "Geometry", "Textures")


def capture(lines):
    rows, changes, build = [], [], "unidentified"
    for line in lines:
        if match := re.search(r"VODKA-BUILD-ID:([a-zA-Z0-9.-]+)", line):
            rows, changes, build = [], [], match[1]
        if match := re.search(r"settings\s+menu: (\w+).*by the title's frame reset", line):
            changes.append(match[1])
        if "card memory summary pools=" not in line:
            continue
        fields = {k: int(v) for k, v in re.findall(r"\b(\w+)=(\d+)", line)}
        if not {"card_mb", "budget_mb"} <= fields.keys() or not fields["budget_mb"]:
            continue
        fields.update({k: int(v) for k, v in re.findall(r"\b([A-Z]\w+) (\d+)", line)})
        stamp = re.search(r"T(\d\d:\d\d:\d\d)", line)
        rows.append((stamp[1] if stamp else "?", fields, changes))
        changes = []
    return build, rows


def report(lines):
    build, rows = capture(lines)
    if not rows:
        raise ValueError("No usable memory samples in final session")
    print(f"Build {build}, {len(rows)} summaries, units MiB")
    peak = max(rows, key=lambda row: row[1]["card_mb"])
    print(f"Peak {peak[1]['card_mb']} / {peak[1]['budget_mb']} at {peak[0]} UTC")
    total = sum(d.get("budget_samples", 0) for _, d, _ in rows)
    at = sum(d.get("at_budget_samples", 0) for _, d, _ in rows)
    if total:
        print(f"At or over budget including startup {at}/{total} samples ({at/total:.1%})")
    for key in ("pc_ram_free_mb", "pc_commit_free_mb", "free_in_layer_heaps_mb"):
        values = [d[key] for _, d, _ in rows if key in d]
        if values:
            print(f"{key} min={min(values)} max={max(values)}")
    print("UTC       Used  Budget  " + " ".join(f"{p:>10}" for p in POOLS) + "   Reset since previous sample")
    for stamp, fields, resets in rows:
        values = " ".join(f"{fields.get(p, '-'):>10}" for p in POOLS)
        print(f"{stamp} {fields['card_mb']:5} {fields['budget_mb']:7}  {values}   {', '.join(resets)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=argparse.FileType("r", encoding="utf-8", errors="replace"))
    try:
        report(parser.parse_args().log)
    except ValueError as exc:
        parser.error(str(exc))
