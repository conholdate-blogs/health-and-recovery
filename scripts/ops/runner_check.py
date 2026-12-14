"""Which addresses a scan needs can this machine reach? Standard library only; any HTTP status counts as reached.

    python3 scripts/ops/runner_check.py
"""

import os
import urllib.error
import urllib.request

URLS = [
    "https://github.com/",
    "https://pypi.org/simple/",
    "https://oauth2.googleapis.com/",
    "https://searchconsole.googleapis.com/",
    "https://analyticsdata.googleapis.com/",
    "https://pagespeedonline.googleapis.com/",
    "https://ssl.bing.com/webmaster/",
    "https://blog.aspose.cloud/robots.txt",
    "https://blog.groupdocs.cloud/robots.txt",
    "https://blog.conholdate.com/robots.txt",
    "https://blog.conholdate.cloud/robots.txt",
]


def check(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "site-health-runner-check"})
    try:
        with urllib.request.urlopen(request, timeout=15) as response:
            return f"reached  {response.status}"
    except urllib.error.HTTPError as e:
        return f"reached  {e.code}"
    except OSError as e:
        return f"FAILED   {e}"


if __name__ == "__main__":
    llm = os.environ.get("PROFESSIONALIZE_BASE_URL")
    for url in URLS + ([llm] if llm else []):
        print(f"{check(url):14} {url}", flush=True)
    if not llm:
        print("not tested: LLM endpoint (PROFESSIONALIZE_BASE_URL is not set)")
