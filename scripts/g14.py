"""Launch a repeatable G14 run and summarize MiniVI's own telemetry."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
from statistics import median
import subprocess
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM = ROOT / "upstream" / "minivi"
STARTUP_PROFILE = ROOT / "profiles" / "americas-g14-low-memory.txt"
SPEED_PROFILE = ROOT / "profiles" / "americas-g14-prologue-speed.txt"
LIGHTING_PROFILE = ROOT / "profiles" / "americas-g14-prologue-lighting.txt"
OVERLAP_PROFILE = ROOT / "profiles" / "americas-g14-prologue-overlap.txt"
PROLOGUE_SETTINGS = (STARTUP_PROFILE, SPEED_PROFILE, LIGHTING_PROFILE)
STARTUP_PROFILES = {
    "startup-low-memory": (STARTUP_PROFILE,),
    "prologue-speed": (STARTUP_PROFILE, SPEED_PROFILE),
    "prologue-lighting": (STARTUP_PROFILE, LIGHTING_PROFILE),
    "prologue-reference": PROLOGUE_SETTINGS,
    "prologue-overlap": (*PROLOGUE_SETTINGS, OVERLAP_PROFILE),
}
PROFILES = {
    "baseline": (),
    "streaming-1024": (
        "VICTORY_LEVELS_ON_DEMAND=1",
        "VICTORY_LEVELS_ALL=1",
        "VICTORY_LEVELS_MAX_DIM=1024",
    ),
    "buffer-768": ("VICTORY_CARD_BUFFERS_MB=768",),
}
COMMON_SETTINGS = (
    "VICTORY_NO_WATCHDOG=0",
    "VICTORY_D3D12_DRED=light",
)
MEMORY_KEYS = (
    "dedicated_mb", "budget_mb", "shared_mb", "working_set_mb",
    "private_commit_mb", "commit_left_mb", "free_ram_mb", "total_ram_mb",
)
TIMESTAMP = re.compile(r"^\d{4}-\d\d-\d\dT\S+")
ANSI_SGR = re.compile(r"\x1b\[[\d;]*m")
GPU_MODULE = "victory_gpu::host"
TILE_POOL = re.compile(
    r"victory_gpu::tiles: textures with levels on demand: .*?, (\d+) MB of the card given to "
    r".*?; the pool's heaps (\d+) MB"
)
TILE_HEAP_SIZE = re.compile(r"preferred tiled texture heap size \(VICTORY_TILE_HEAP_MB\) mib=(\d+)")
FRAME_SAMPLE = re.compile(r": (\d+\.\d+) fps, (\d+\.\d+) ms/frame \((\d+\.\d+) preparing:")
FRAME_DETAIL = re.compile(
    r"copies (?P<buffer_copy_ms>\d+\.\d+) ms (?P<buffer_copy_mb>\d+\.\d+) MB, "
    r"textures (?P<texture_prepare_ms>\d+\.\d+) ms (?P<texture_prepare_mb>\d+\.\d+) MB; "
    r"(?P<gpu_wait_ms>\d+\.\d+) on the GPU; (?P<copy_back_ms>\d+\.\d+) copying back "
    r"(?P<copy_back_mb>\d+\.\d+) MB\), (?P<draws>\d+) draws/frame, "
    r"dropped (?P<missing_pipeline_draws>\d+) without a host pipeline"
)
TEXTURE_QUEUE = re.compile(r"textures picked by index, the queue: (\d+) slots, (\d+) of them due")
TEXTURE_QUEUE_LOCK = re.compile(
    r"the texture queue's lock in the last 5 seconds: .*?waited for (\d+) ms "
    r".*?; held (\d+) ms taking the slots due"
)
CARD_CLOCK = re.compile(
    r"the card's clock per frame: nothing of ours queued (?P<graphics_queue_idle_ms>\d+\.\d+) ms "
    r"\(the card about (?P<graphics_queue_busy_pct>\d+)% busy by this count\), "
    r"(?P<graphics_queue_idle_during_submit_ms>\d+\.\d+) ms"
)
SUBMISSION_LOCK = re.compile(r"ahead of these (\d+\.\d+) waiting for the submission lock")
HOIST = re.compile(r"thin upload order: (\d+) uploads queued, (\d+) claimed ahead")
EARLY_STAGING = re.compile(r"texture staging before refresh reserved=(\d+) bytes=(\d+) streaming_deferrals=(\d+)")
SPARSE_SNAPSHOT = re.compile(r"live sparse CPU readback snapshots reserved_mib=([\d.]+) committed_mib=([\d.]+)")


def summarize(lines, warmup, *, include_startup=False):
    """Report sampled memory extrema for gameplay or the entire run."""
    memory = []
    pace = []
    frame_details = []
    tile_pool = []
    texture_queue_counts = []
    texture_queue_locks = []
    card_samples = []
    submission_lock_samples = []
    hoist_samples = []
    staging_samples = []
    sparse_snapshots = []
    phase_drops = []
    use_ratios = []
    relay_started = False
    copy_queue_fallback = False
    aperture_trips = 0
    sectioned_pools = 0
    preferred_tile_heap_mib = None
    gameplay = None
    runner_build = None
    split_sender_started = False
    scene_stencil_used = False
    for line in lines:
        line = ANSI_SGR.sub("", line)
        if line.startswith("runner build "):
            runner_build = line.removeprefix("runner build ").strip()
        stamp = TIMESTAMP.match(line)
        if not stamp:
            continue
        if "title pages split across sections to bound per-section view list" in line:
            sectioned_pools += 1
        if heap_size := TILE_HEAP_SIZE.search(line):
            preferred_tile_heap_mib = int(heap_size[1])
        is_host_line = f" {GPU_MODULE}" in line
        tiles = TILE_POOL.search(line)
        hoist = HOIST.search(line)
        staging = EARLY_STAGING.search(line)
        if not is_host_line and not tiles and not hoist and not staging:
            continue
        if "telemetry: gameplay phase started" in line:
            if gameplay is None:
                gameplay = datetime.fromisoformat(stamp[0].replace("Z", "+00:00"))
            continue
        if "what shaders wrote is copied back by a thread of its own" in line:
            relay_started = True
        if "no copy queue: what shaders wrote" in line:
            copy_queue_fallback = True
        if "submissions are sent by a dedicated background thread" in line:
            split_sender_started = True
        if "ambient resolve is using the scene depth texture's stencil plane" in line:
            scene_stencil_used = True
        in_opening = gameplay is None or datetime.fromisoformat(stamp[0].replace("Z", "+00:00")) < gameplay + timedelta(seconds=warmup)
        if in_opening and f" {GPU_MODULE}: " in line and (detail := FRAME_DETAIL.search(line)):
            phase_drops.append(int(detail["missing_pipeline_draws"]))
        if not include_startup and in_opening:
            continue
        if tiles:
            tile_pool.append(tuple(map(int, tiles.groups())))
        if counts := TEXTURE_QUEUE.search(line):
            texture_queue_counts.append(tuple(map(int, counts.groups())))
        if locks := TEXTURE_QUEUE_LOCK.search(line):
            texture_queue_locks.append(tuple(map(int, locks.groups())))
        if clock := CARD_CLOCK.search(line):
            card_samples.append(clock.groupdict())
        if lock := SUBMISSION_LOCK.search(line):
            submission_lock_samples.append(float(lock[1]))
        if hoist and int(hoist[1]):
            hoist_samples.append(int(hoist[2]) / int(hoist[1]) * 100)
        if staging:
            staging_samples.append(tuple(map(int, staging.groups())))
        if sparse := SPARSE_SNAPSHOT.search(line):
            sparse_snapshots.append(tuple(map(float, sparse.groups())))
        if "an aperture segment of the card's memory passed" in line:
            aperture_trips += 1
        if "telemetry: memory telemetry" in line:
            fields = dict(re.findall(r"\b([a-z_]+)=(\d+)\b", line))
            if all(key in fields for key in MEMORY_KEYS):
                sample = {key: int(fields[key]) for key in MEMORY_KEYS}
                memory.append(sample)
                if sample["budget_mb"]:
                    use_ratios.append(sample["dedicated_mb"] / sample["budget_mb"])
        if f" {GPU_MODULE}: " in line and (sample := FRAME_SAMPLE.search(line)):
            detail = FRAME_DETAIL.search(line, sample.end())
            if not include_startup and detail and int(detail["draws"]) < 200:
                continue
            pace.append(tuple(map(float, sample.groups())))
            if detail:
                frame_details.append(detail.groupdict())
    detail_medians = {
        key: round(median(float(row[key]) for row in frame_details), 2) if frame_details else None
        for key in FRAME_DETAIL.groupindex
    }
    return {
        "runner_build": runner_build,
        "gameplay_detected": gameplay is not None,
        "warmup_seconds_excluded": 0 if include_startup else warmup,
        "relay_started": relay_started,
        "split_sender_started": split_sender_started,
        "scene_stencil_used": scene_stencil_used,
        "copy_queue_fallback": copy_queue_fallback,
        "aperture_pressure_events": aperture_trips,
        "sectioned_title_pools_seen": sectioned_pools,
        "memory_samples": len(memory),
        "frame_rate_samples": len(pace),
        "sampled_peak_mib": {
            key.removesuffix("_mb"): max(sample[key] for sample in memory)
            for key in ("dedicated_mb", "shared_mb", "working_set_mb", "private_commit_mb")
        } if memory else {},
        "sampled_min_mib": {
            key.removesuffix("_mb"): min(sample[key] for sample in memory)
            for key in ("free_ram_mb", "commit_left_mb")
        } if memory else {},
        "sampled_max_vram_budget_pct": round(max(use_ratios) * 100, 1) if use_ratios else None,
        "tile_pool_samples": len(tile_pool),
        "preferred_tile_heap_mib": preferred_tile_heap_mib,
        "sampled_peak_tile_heap_mib": max((heap for _, heap in tile_pool), default=None),
        "median_sample_unassigned_tiles_mib": median(max(0, heap - mapped) for mapped, heap in tile_pool) if tile_pool else None,
        "texture_queue_samples": len(texture_queue_counts),
        "median_sample_queued_texture_slots": median(total for total, _ in texture_queue_counts) if texture_queue_counts else None,
        "median_sample_due_texture_slots": median(due for _, due in texture_queue_counts) if texture_queue_counts else None,
        "texture_queue_lock_samples": len(texture_queue_locks),
        "median_texture_queue_aggregate_thread_wait_ms_per_5s": median(wait for wait, _ in texture_queue_locks) if texture_queue_locks else None,
        "median_texture_queue_due_lock_held_ms_per_5s": median(held for _, held in texture_queue_locks) if texture_queue_locks else None,
        "peak_opening_sample_missing_pipeline_draws": max(phase_drops, default=None),
        "median_sample_submission_lock_wait_ms": median(submission_lock_samples) if submission_lock_samples else None,
        "median_sample_uploads_claimed_ahead_pct": round(median(hoist_samples), 2) if hoist_samples else None,
        "median_sample_early_texture_staging_mib": round(median(data[1] for data in staging_samples) / (1 << 20), 2) if staging_samples else None,
        "median_sample_streaming_refresh_deferrals": median(data[2] for data in staging_samples) if staging_samples else None,
        "sparse_snapshot_samples": len(sparse_snapshots),
        "median_live_sparse_snapshot_mib": {
            "reserved": round(median(reserved for reserved, _ in sparse_snapshots), 2),
            "committed": round(median(committed for _, committed in sparse_snapshots), 2),
        } if sparse_snapshots else None,
        **{
            f"median_sample_{key}": round(median(float(row[key]) for row in card_samples), 2) if card_samples else None
            for key in CARD_CLOCK.groupindex
        },
        "median_sample_fps": round(median(sample[0] for sample in pace), 2) if pace else None,
        "slowest_sample_avg_ms_per_frame": max((sample[1] for sample in pace), default=None),
        "median_sample_cpu_prepare_ms": round(median(sample[2] for sample in pace), 2) if pace else None,
        "frame_detail_samples": len(frame_details),
        "median_sample_gpu_ms": detail_medians["gpu_wait_ms"],  # Legacy name.
        **{f"median_sample_{key}": value for key, value in detail_medians.items()},
    }


def runtime_command(runtime, title, profile, *, copy_queue=False):
    command = [str(runtime), "play", str(title), "--series-s", "--dlss", "off", "--fps", "30"]
    if profile in STARTUP_PROFILES:
        settings = [
            line for path in STARTUP_PROFILES[profile]
            for line in path.read_text(encoding="utf-8").splitlines()
        ]
    else:
        settings = PROFILES[profile]
    environment = dict(setting.split("=", 1) for setting in (*COMMON_SETTINGS, *settings))
    if copy_queue:
        environment["VICTORY_RELAY_COPY"] = "1"
    for key, value in environment.items():
        command.extend(("--set", f"{key}={value}"))
    return command


def runtime_environment(state, home, revision, profile, adapter):
    env = {name: value for name, value in os.environ.items() if not name.upper().startswith("VICTORY_")}
    env.update(
        VICTORY_HOME=str(home),
        VICTORY_DATA_DIR=str(state / "data"),
        VICTORY_CACHE_DIR=str(state / "cache" / revision[:12] / profile),
        VICTORY_LOG="warn,victory_gpu::host=info",
    )
    if adapter:
        env["VICTORY_ADAPTER"] = adapter
    return env


def git_revision(directory, ref):
    return subprocess.check_output(
        ["git", "-C", str(directory), "rev-parse", "--verify", ref], text=True,
    ).strip()


def launch(args):
    if os.name != "nt":
        raise ValueError("Launching MiniVI requires Windows. The summarize command works on any OS.")
    title = args.title.resolve(strict=True)
    if not title.is_file() or title.suffix.lower() != ".exe" or title.is_relative_to(ROOT):
        raise ValueError("--title must be a title executable outside the checkout.")

    state = (args.state or Path(os.environ["LOCALAPPDATA"]) / "ViceCitadel").resolve()
    if state.is_relative_to(ROOT) or state.is_relative_to(title.parent) or state == Path(state.anchor):
        raise ValueError("--state must be a separate directory outside the checkout and title folder.")
    revision = git_revision(ROOT, "HEAD:upstream/minivi")
    if git_revision(UPSTREAM, "HEAD") != revision:
        raise ValueError("Upstream revision differs from the repository pin. Run git submodule update --init.")

    runtime = ROOT / "target" / "release" / "victory.exe"
    if not runtime.is_file():
        raise ValueError("Build the ViceCitadel runner first using the README commands.")
    run_id = f"{datetime.now(timezone.utc):%Y%m%dT%H%M%SZ}-{uuid4().hex[:8]}"
    label = f"{args.profile}-copy-queue" if args.copy_queue else args.profile
    home = state / "runs" / f"{run_id}-{label}"
    home.mkdir(parents=True)
    cache_profile = "prologue-reference" if args.profile == "prologue-overlap" else args.profile
    env = runtime_environment(state, home, revision, cache_profile, args.adapter)
    if args.adapter:
        print(f"Requested adapter: {args.adapter}. Check the resolved adapter in the log.", flush=True)
    print(f"Run files: {home}", flush=True)
    command = runtime_command(runtime, title, args.profile, copy_queue=args.copy_queue)
    result = subprocess.run(command, cwd=home, env=env, check=False)
    return result.returncode


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest="command", required=True)
    run = commands.add_parser("run", help="Run the pinned Windows build")
    run.add_argument("--title", required=True, type=Path, help="Path to the locally supplied title executable")
    run.add_argument("--profile", choices=(*PROFILES, *STARTUP_PROFILES), default="baseline")
    run.add_argument("--copy-queue", action="store_true", help="Test copy-queue readback with prologue-overlap")
    run.add_argument("--adapter", help="Optional DXGI adapter name substring, such as 6800S")
    run.add_argument("--state", type=Path, help="Default: %%LOCALAPPDATA%%/ViceCitadel")
    report = commands.add_parser("summarize", help="Summarize one MiniVI play log")
    report.add_argument("log", type=Path)
    report.add_argument("--warmup", type=int, default=15, help="Seconds after detected gameplay to exclude")
    report.add_argument(
        "--include-startup", action="store_true",
        help="Keep all samples, including runs that crashed before gameplay",
    )
    args = cli.parse_args()

    try:
        if args.command == "run":
            if args.copy_queue and args.profile != "prologue-overlap":
                cli.error("--copy-queue requires --profile prologue-overlap")
            return launch(args)
        if args.warmup < 0:
            cli.error("--warmup must be zero or greater")
        with args.log.open(encoding="utf-8", errors="replace") as log:
            summary = summarize(log, args.warmup, include_startup=args.include_startup)
        print(json.dumps(summary, indent=2))
        if not summary["memory_samples"] or not summary["frame_rate_samples"]:
            message = (
                "Insufficient memory or frame-rate samples in this log."
                if args.include_startup else
                "Insufficient gameplay telemetry after warmup. Use --include-startup for an early crash."
            )
            print(message, file=sys.stderr)
            return 2
    except (KeyError, OSError, subprocess.CalledProcessError, ValueError) as error:
        cli.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
