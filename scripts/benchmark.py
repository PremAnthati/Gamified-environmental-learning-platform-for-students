"""Measure read-only application endpoints using one demo session."""

import argparse
import json
import os
from http.cookiejar import CookieJar
from math import ceil
from statistics import median
from time import perf_counter
from urllib.request import HTTPCookieProcessor, Request, build_opener

ENDPOINTS = ("modules/", "analytics/student/", "challenges/", "leaderboard/")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--samples", type=int, default=100)
    parser.add_argument(
        "--classroom", type=int, help="Include an authorized classroom ranking"
    )
    parser.add_argument("--warmup", type=int, default=10)
    args = parser.parse_args()
    if args.samples < 1 or args.warmup < 0:
        parser.error("Use a positive sample count and a nonnegative warmup count.")
    password = os.environ.get("PRAKRUTHI_DEMO_PASSWORD")
    if not password:
        parser.error("Set PRAKRUTHI_DEMO_PASSWORD for the seeded demo student.")
    base_url = args.base_url.rstrip("/")
    cookies = CookieJar()
    client = build_opener(HTTPCookieProcessor(cookies))
    with client.open(f"{base_url}/api/v1/auth/csrf/", timeout=5) as response:
        csrf_token = json.load(response)["csrfToken"]
    login = Request(
        f"{base_url}/api/v1/auth/login/",
        data=json.dumps({"username": "demo-student", "password": password}).encode(),
        headers={
            "Content-Type": "application/json",
            "X-CSRFToken": csrf_token,
            "Referer": f"{base_url}/",
        },
    )
    with client.open(login, timeout=5) as response:
        response.read()
    print("| Endpoint | n | p50 ms | p95 ms |")
    print("| --- | ---: | ---: | ---: |")
    endpoints = ENDPOINTS + (
        (f"leaderboard/?classroom={args.classroom}",) if args.classroom else ()
    )
    for endpoint in endpoints:
        timings = []
        for index in range(args.warmup + args.samples):
            start = perf_counter()
            with client.open(f"{base_url}/api/v1/{endpoint}", timeout=5) as response:
                response.read()
            if index >= args.warmup:
                timings.append((perf_counter() - start) * 1000)
        p95 = sorted(timings)[ceil(0.95 * len(timings)) - 1]
        print(
            f"| `/api/v1/{endpoint}` | {len(timings)} | {median(timings):.2f} | {p95:.2f} |"
        )


if __name__ == "__main__":
    main()
