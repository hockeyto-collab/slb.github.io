"""Read-only deployment checks. Only submit public pages edited in a new push."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.request import Request, urlopen
from urllib.error import URLError
from xml.etree import ElementTree
from concurrent.futures import ThreadPoolExecutor
import json, os, re, subprocess, time

ROOT = "https://seniorlifebusiness.vercel.app/"
NAVER = "https://searchadvisor.naver.com/indexnow"
PUBLIC = {"index", "profile", "lecture", "consulting", "contact", "education", "media",
          "publication", "magazine", "daily", "agetech", "welldying", "seniorcare",
          "seniorfinance", "trustacademy", "lifecare-2027", "thought-care-20261220"}

class Metadata(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "link" and a.get("rel") == "canonical":
            self.urls.append(a.get("href"))
        if tag == "meta" and a.get("name") == "robots" and "noindex" in a.get("content","").lower():
            self.hidden = True

def public_urls(data):
    pages = {}
    for node in ElementTree.fromstring(data):
        url = node.findtext("{*}loc")
        name = url.removeprefix(ROOT) or "index.html"
        if (not url.startswith(ROOT) or name == "index.html" and url != ROOT
            or not name.endswith(".html") or name in pages
            or not (name[:-5] in PUBLIC or re.fullmatch(r"(?:(?:daily|welldying|agetech)-[0-9]{8}|thought-[0-9]+)\.html",name))):
            raise ValueError("Invalid or duplicate sitemap entry")
        pages[name] = url
    if not all(x+".html" in pages for x in PUBLIC):
        raise ValueError("A principal page is missing")
    return pages

def fetch(url):
    if not url.startswith(ROOT):
        raise ValueError("Unexpected domain")
    with urlopen(Request(url,headers={"User-Agent":"SLB-public-search-check/1.0"}),timeout=12) as response:
        if response.status != 200 or response.url != url or 'noindex' in response.headers.get('X-Robots-Tag','').lower():
            raise ValueError("Unavailable or excluded URL")
        return response.read(2000000).decode("utf-8")

def check(tags, name, url):
    parser = Metadata()
    parser.feed(tags)
    if parser.hidden or parser.urls != [url]:
        raise ValueError("Review canonical/index controls for " + name)

def changed():
    old = os.environ.get("PREVIOUS","")
    if not re.fullmatch("[a-f0-9]{40}",old) or not subprocess.run(["git","cat-file","-e",old],capture_output=True).returncode == 0:
        old = "HEAD^"
    paths = set(subprocess.check_output(["git","diff","--name-only",old,"HEAD"],text=True).splitlines())
    # On first installation only, include the public migration immediately preceding this job.
    if ".github/workflows/public-search.yml" in paths and subprocess.run(["git","cat-file","-e","HEAD^:.github/workflows/public-search.yml"],capture_output=True).returncode:
        if "profile.html" not in paths:
            paths.update(subprocess.check_output(["git","diff","--name-only","HEAD~2","HEAD^"],text=True).splitlines())
    return paths

def main():
    pages = public_urls(Path("sitemap.xml").read_text())
    for name,url in pages.items():
        check(Path(name).read_text(),name,url)
    if os.getenv("EVENT_TYPE")=="local":
        print("Verified", len(pages), "local pages")
        return
    push = os.getenv("EVENT_TYPE")=="push"
    paths = changed() if push else set(pages)
    selected = {k:v for k,v in pages.items() if k in paths}
    key_url = json.loads(Path("indexnow-config.json").read_text())["keyLocation"]
    key = key_url.removeprefix(ROOT).removesuffix(".txt")
    if not re.fullmatch("[a-zA-Z0-9-]{8,128}",key) or key_url != ROOT+key+".txt":
        raise ValueError("Check the public ownership file")
    def read_page(name):
        html = fetch(selected[name])
        check(html,name,selected[name])
    for attempt in range(12):
        try:
            online = public_urls(fetch(ROOT+"sitemap.xml"))
            if not set(selected).issubset(online) or "Sitemap: "+ROOT+"sitemap.xml" not in fetch(ROOT+"robots.txt"):
                raise ValueError("Publication still in progress")
            if fetch(key_url).strip() != key:
                raise ValueError("Check the public ownership file")
            with ThreadPoolExecutor(max_workers=3) as pool:
                list(pool.map(read_page,selected))
            break
        except (OSError, URLError, ValueError, ElementTree.ParseError):
            if attempt >= 11:
                raise
            time.sleep(22)
    report = "Verified public pages: "+str(len(selected))
    if push and selected and os.getenv("GITHUB_RUN_ATTEMPT","1")=="1":
        body = {"host":ROOT.split("/")[2],"key":key,"keyLocation":key_url,"urlList":list(selected.values())}
        request = Request(NAVER,data=json.dumps(body).encode(),headers={"Content-Type":"application/json; charset=utf-8"})
        with urlopen(request,timeout=30) as response:
            if response.status not in {200,202}:
                raise ValueError("Unexpected IndexNow response")
            report += " / IndexNow HTTP "+str(response.status)
    print(report)
    with open(os.environ["GITHUB_STEP_SUMMARY"],"a") as summary:
        print(report,file=summary)

if __name__=="__main__":
    main()
