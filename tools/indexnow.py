"""Tell Bing and the other IndexNow search engines which pages are new or changed.

Run between build and deploy:  python tools/indexnow.py plan > indexnow.json
Run after deploy:              python tools/indexnow.py send indexnow.json
The key file in static/ is public by design; it only proves that the site asked for the crawl.
"""
import concurrent.futures as cf, glob, json, os, re, sys, time, urllib.error, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SITE = os.environ.get("SITE_URL", "https://quietgridpuzzles.github.io/quietgrid").rstrip("/")
KEY = next(k for f in glob.glob(os.path.join(ROOT, "static", "*.txt")) if re.fullmatch(r"[0-9a-f]{32}", k := os.path.basename(f)[:-4]))

def live(url):
    """The page as it is online now, or None when it can't be read."""
    try:
        with urllib.request.urlopen(url, timeout=20) as r: return r.read()
    except (urllib.error.URLError, TimeoutError): return None

def plan():
    site = os.path.join(ROOT, "_site")
    urls = re.findall(r"<loc>(.*?)</loc>", open(os.path.join(site, "sitemap.xml")).read())
    if live(f"{SITE}/{KEY}.txt") is None: return urls   # first run: nothing has been announced yet
    def changed(u): return live(u) != open(os.path.join(site, u[len(SITE):].strip("/"), "index.html"), "rb").read()
    with cf.ThreadPoolExecutor(8) as ex: return [u for u, c in zip(urls, ex.map(changed, urls)) if c]

def send(urls):
    if not urls: print("nothing changed"); return
    for _ in range(10):   # a new key file can take a moment to appear online
        if live(f"{SITE}/{KEY}.txt") is not None: break
        time.sleep(15)
    body = json.dumps({"host": SITE.split("/")[2], "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", body, {"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r: print(f"sent {len(urls)} pages, answer {r.status}")
    except urllib.error.HTTPError as e: sys.exit(f"IndexNow refused {len(urls)} pages: {e.code} {e.read()[:300]}")

if __name__ == "__main__":
    if sys.argv[1] == "plan": json.dump(plan(), sys.stdout)
    else: send(json.load(open(sys.argv[2])))
