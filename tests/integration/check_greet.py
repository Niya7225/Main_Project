from __future__ import annotations

import sys

import httpx


def main() -> int:
    target_url = sys.argv[1]

    response = httpx.get(f"{target_url}/health", timeout=5.0)
    print(f"HTTP status: {response.status_code}")
    print(f"Response body: {response.text}")

    if response.status_code != 200:
        return 1

    if '"status":"ok"' not in response.text.replace(" ", ""):
        return 1

    print("Health-check verification succeeded.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())