#!/usr/bin/env python3
"""Application health checker.

Sends an HTTP request to one or more URLs and reports UP/DOWN with the
status code and response time. Exits non-zero if any app is down, so it
can drive cron/systemd alerting.

Usage:
    python3 app_health.py https://example.com [URL ...]
    python3 app_health.py --file urls.txt --timeout 5 --watch 60
"""
import argparse
import sys
import time
import urllib.error
import urllib.request


def check(url, timeout):
    start = time.monotonic()
    try:
        request = urllib.request.Request(url, method="GET",
                                         headers={"User-Agent": "app-health/1.0"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            code = response.status
    except urllib.error.HTTPError as exc:
        code = exc.code  # server answered, but with an error status
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, f"DOWN  {url}  ({exc})"
    elapsed_ms = (time.monotonic() - start) * 1000
    up = code < 400
    return up, f"{'UP  ' if up else 'DOWN'}  {url}  HTTP {code}  {elapsed_ms:.0f} ms"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="*")
    parser.add_argument("--file", help="file with one URL per line")
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--watch", type=int, default=0,
                        help="repeat every N seconds (0 = run once)")
    args = parser.parse_args()

    urls = list(args.urls)
    if args.file:
        with open(args.file) as fh:
            urls += [line.strip() for line in fh
                     if line.strip() and not line.startswith("#")]
    if not urls:
        parser.error("give at least one URL or --file")

    while True:
        results = [check(url, args.timeout) for url in urls]
        for _, line in results:
            print(line)
        if not args.watch:
            return 0 if all(up for up, _ in results) else 1
        time.sleep(args.watch)


if __name__ == "__main__":
    sys.exit(main())
