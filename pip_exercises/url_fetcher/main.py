import sys

import httpx


def fetch(url: str) -> None:
    response = httpx.get(url, follow_redirects=True)
    print(f"Status: {response.status_code}")
    print(response.text[:200])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <url>")
        sys.exit(1)
    fetch(sys.argv[1])
