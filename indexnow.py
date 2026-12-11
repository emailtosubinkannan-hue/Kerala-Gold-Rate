"""Tell IndexNow search engines (Bing, Yandex, Naver, Seznam and others) which pages just changed.

Run by the update workflow right after it commits a new rate. It looks at the last commit,
and only if the rate data changed does it send the changed pages that are listed in sitemap.xml.
Google does not use IndexNow; it finds changes through sitemap.xml (whose lastmod is updated
on every rate change). A failure here never stops the workflow.

    python indexnow.py            # use the last commit
    python indexnow.py --dry      # only print what would be sent
    python indexnow.py --range A B  # compare two commits instead
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
HOST = "keralagoldrates.in"
BASE = f"https://{HOST}/"
KEY = "02f87f36b01e4f94a5cdb5732fc0ddb2"          # the key file with this name sits in the site root
ENDPOINT = "https://api.indexnow.org/indexnow"


def changed_files(a="HEAD~1", b="HEAD"):
    out = subprocess.run(["git", "diff", "--name-only", a, b], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return set(out.split())


def sitemap_urls():
    xml = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    return re.findall(r"<loc>(.*?)</loc>", xml)


def file_for(url):
    path = url[len(BASE):] if url.startswith(BASE) else None
    if path is None:
        return None
    if path == "" or path.endswith("/"):
        path += "index.html"
    return path


def main():
    args = sys.argv[1:]
    dry = "--dry" in args
    a, b = ("HEAD~1", "HEAD")
    if "--range" in args:
        i = args.index("--range")
        a, b = args[i + 1], args[i + 2]
    try:
        files = changed_files(a, b)
    except Exception as exc:                 # shallow clone without the parent commit, etc.
        print(f"IndexNow skipped: cannot compare commits ({exc})")
        return 0
    if "data.json" not in files:
        print("IndexNow skipped: the rate did not change in this commit.")
        return 0
    urls = [u for u in sitemap_urls() if file_for(u) in files]
    if not urls:
        print("IndexNow skipped: no changed pages are listed in the sitemap.")
        return 0
    print(f"IndexNow: {len(urls)} changed pages")
    if dry:
        print("\n".join(urls))
        return 0
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"{BASE}{KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request(ENDPOINT, data=body, headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            print(f"IndexNow answered {r.status}")
    except Exception as exc:
        print(f"IndexNow failed: {exc}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
