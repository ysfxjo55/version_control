# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "httpx>=0.28.1",
# ]
# ///
import httpx; print(httpx.get("https://httpbin.org/get").status_code)
