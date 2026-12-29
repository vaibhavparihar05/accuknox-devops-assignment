#!/usr/bin/env python3
"""Apache/Nginx access-log analyzer.

Parses common/combined log format and reports: total requests, status
code counts (with 404/500 called out), most requested pages and the
busiest client IPs.

Usage:
    python3 log_analyzer.py access.log [--top 5]
"""
import argparse
import re
import sys
from collections import Counter

# 127.0.0.1 - - [28/Dec/2026:10:00:00 +0530] "GET /index.html HTTP/1.1" 200 1234
LOG_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[[^\]]+\] '
    r'"(?P<method>\S+) (?P<path>\S+)[^"]*" (?P<status>\d{3}) \S+')


def analyze(lines):
    statuses, pages, ips = Counter(), Counter(), Counter()
    total = parsed = 0
    for line in lines:
        total += 1
        match = LOG_RE.match(line)
        if not match:
            continue
        parsed += 1
        statuses[match["status"]] += 1
        pages[match["path"]] += 1
        ips[match["ip"]] += 1
    return total, parsed, statuses, pages, ips


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("logfile")
    parser.add_argument("--top", type=int, default=5)
    args = parser.parse_args()
    try:
        with open(args.logfile, errors="replace") as fh:
            total, parsed, statuses, pages, ips = analyze(fh)
    except OSError as exc:
        print(f"FAILURE: cannot read {args.logfile}: {exc}")
        return 1

    print(f"Total lines: {total}  Parsed requests: {parsed}")
    print("\nStatus codes:")
    for code, count in sorted(statuses.items()):
        print(f"  {code}: {count}")
    print(f"\n404 Not Found: {statuses.get('404', 0)}")
    print(f"500 Server Error: {statuses.get('500', 0)}")
    print(f"\nTop {args.top} pages:")
    for page, count in pages.most_common(args.top):
        print(f"  {count:>5}  {page}")
    print(f"\nTop {args.top} client IPs:")
    for ip, count in ips.most_common(args.top):
        print(f"  {count:>5}  {ip}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
