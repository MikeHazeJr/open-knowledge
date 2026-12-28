"""Check the local navigation graph before writing a portable edition."""

import re
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import urlsplit

from accessibility.contracts import routes
from knowledge.formats import Invalid
from knowledge.proof import filename
from .guide import guide_name


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids = Counter()
        self.links = []
        self.switches = Counter()
        self.article = self.passage = self.term = None
        self.feed(text)
        self.close()
        if any(count != 1 for count in self.ids.values()):
            raise Invalid("duplicate fragment in offline edition")

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if "id" in attrs:
            self.ids[attrs["id"]] += 1
        if tag == "article":
            self.article = attrs.get("id")
        elif tag in {"h2", "h3"}:
            self.passage = attrs.get("id")
        elif tag == "summary":
            self.term = attrs.get("id")
        if (tag in {"object", "embed", "iframe", "form", "base"}
                or {"src", "srcset", "http-equiv"} & attrs.keys()):
            raise Invalid("unexpected dependency in offline edition")
        if "href" in attrs:
            self.links.append((tag, attrs))
            if "hreflang" in attrs:
                fragment = urlsplit(attrs["href"]).fragment
                if fragment and fragment != (self.term or self.article or self.passage):
                    raise Invalid("language switch changes the current passage")
                self.switches[attrs["hreflang"], attrs["href"]] += 1

    def handle_endtag(self, tag):
        if tag == "details":
            self.term = None
        if tag == "article":
            self.article = self.passage = None


def check(files, package):
    pages = {name: Document(data.decode("utf-8")) for name, data in files.items() if name.endswith(".html")}
    external = Counter(r["url"] for r in package["records"] if r["id"].startswith("source:"))
    for name, data in files.items():
        if name.endswith(".css") and re.search(rb"@import\b|\burl\s*\(", data, re.I):
            raise Invalid("unexpected stylesheet dependency")
    checked = 0
    for name, page in pages.items():
        citations = Counter()
        for tag, attrs in page.links:
            url = attrs["href"]
            if tag == "a" and url in external and attrs.get("rel") == "noreferrer":
                citations[url] += 1
                continue  # User-activated source citation, never an automatic network request.
            parts = urlsplit(url)
            path = parts.path or name
            if (parts.scheme or parts.netloc or path not in files or
                    (parts.query and not re.fullmatch("view=[1-9][0-9]*", parts.query)) or
                    (parts.fragment and (path not in pages or parts.fragment not in pages[path].ids))):
                raise Invalid(f"{name}: broken local link")
            checked += 1
        expected_citations = Counter() if name.startswith("guide") else external
        if expected_citations != citations:
            raise Invalid(f"{name}: missing or changed source citation")
    default = package["defaultLocale"]
    paths = routes(package)
    for tag in package["locales"]:
        reading = pages.get(filename(tag, default))
        guide = pages.get(guide_name(tag, default))
        if not reading or not guide or not set(paths) <= reading.ids.keys():
            raise Invalid(f"{tag}: missing offline edition or reading destination")
        if not {r["id"] for r in package["records"]} <= guide.ids.keys():
            raise Invalid(f"{tag}: incomplete connection list")
        expected = Counter((other, filename(other, default) + "#" + path)
                           for other in package["locales"] if other != tag
                           for path in set(paths.values()))
        if reading.switches != expected:
            raise Invalid(f"{tag}: missing or duplicate language destination")
        guide_links = Counter((other, guide_name(other, default)) for other in package["locales"])
        for other in package["locales"]:
            if other != tag:
                path = guide_name(other, default)
                guide_links[other, path] += 1
                guide_links.update((other, path + "#" + row["id"]) for row in package["records"])
        if guide.switches != guide_links:
            raise Invalid(f"{tag}: missing or duplicate guide language destination")
    return checked
