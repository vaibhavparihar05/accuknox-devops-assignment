#!/usr/bin/env python3
"""System health monitor.

Reports CPU, memory, disk and process count. Prints an ALERT (and writes
it to a log file) when any metric crosses the threshold (default 80%).

Uses psutil when installed; falls back to /proc + shutil on Linux so it
also runs with zero dependencies.

Usage:
    python3 system_health.py [--threshold 80] [--log health.log] [--watch 60]
"""
import argparse
import os
import shutil
import sys
import time
from datetime import datetime


def cpu_percent():
    try:
        import psutil
        return psutil.cpu_percent(interval=0.5)
    except ImportError:
        # Linux fallback: 1-minute load average / CPU count, as a %.
        return min(100.0, os.getloadavg()[0] / (os.cpu_count() or 1) * 100)


def memory_percent():
    try:
        import psutil
        return psutil.virtual_memory().percent
    except ImportError:
        info = {}
        with open("/proc/meminfo") as fh:
            for line in fh:
                key, _, rest = line.partition(":")
                info[key] = int(rest.split()[0])
        total, avail = info["MemTotal"], info.get("MemAvailable", info["MemFree"])
        return (total - avail) / total * 100


def disk_percent(path="/"):
    usage = shutil.disk_usage(path)
    return usage.used / usage.total * 100


def process_count():
    try:
        import psutil
        return len(psutil.pids())
    except ImportError:
        return sum(1 for name in os.listdir("/proc") if name.isdigit())


def check(threshold, log_path):
    metrics = {
        "CPU": cpu_percent(),
        "Memory": memory_percent(),
        "Disk (/)": disk_percent("/"),
    }
    stamp = datetime.now().isoformat(timespec="seconds")
    alerts = []
    print(f"[{stamp}] processes={process_count()}")
    for name, value in metrics.items():
        status = "ALERT" if value > threshold else "ok"
        print(f"  {name}: {value:.1f}% ({status}, threshold {threshold}%)")
        if value > threshold:
            alerts.append(f"{stamp} ALERT {name} at {value:.1f}% (> {threshold}%)")
    if alerts and log_path:
        with open(log_path, "a") as fh:
            fh.write("\n".join(alerts) + "\n")
    return alerts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--threshold", type=float, default=80.0)
    parser.add_argument("--log", default="health_alerts.log")
    parser.add_argument("--watch", type=int, default=0,
                        help="repeat every N seconds (0 = run once)")
    args = parser.parse_args()
    while True:
        alerts = check(args.threshold, args.log)
        if not args.watch:
            return 1 if alerts else 0
        time.sleep(args.watch)


if __name__ == "__main__":
    sys.exit(main())
