"""Reference routes and localized connections for reader and activity checks."""

from knowledge.formats import Invalid


def routes(catalog):
    """Map all published link spellings to their canonical, language-independent path."""
    paths = {}
    for record in catalog["records"]:
        key = record["id"]
        tails = [""]
        for level in record.get("levels", []):
            depth = "/" + level["id"]
            tails.append(depth)
            for run in level["body"][record["sourceLocale"]]:
                if isinstance(run, dict) and "anchor" in run:
                    tails.append(depth + "/" + run["anchor"])
        for name in [key, *record.get("aliases", [])]:
            for tail in tails:
                paths[name + tail] = key + tail
    return paths


def neighbors(reader, target, locale, *, size=8):
    """Read every v1 page, keeping graph order and the original edge endpoints."""
    offset = 0
    while True:
        page = reader.neighborhood(target, locale, offset=offset, limit=size)
        yield from page["items"]
        offset += len(page["items"])
        if page["nextOffset"] is None:
            if offset != page["total"]:
                raise Invalid("neighborhood lost items")
            return
        if not page["items"] or page["nextOffset"] != offset:
            raise Invalid("non-contiguous neighborhood")


def connection(item):
    """Comparable values for a network node and its linear counterpart."""
    link, row = item["link"], item["record"]
    return {
        "from": link["from"], "to": link["to"], "type": link["type"],
        "direction": item["direction"], "target": row["id"],
        "name": row["label"]["text"], "lang": row["label"]["lang"],
        "domains": [d["text"] for d in row["domains"]],
        "label": link["label"]["text"], "why": link["why"]["text"],
        "whyLang": link["why"]["lang"], "advisory": link.get("advisory", False),
        "claim": link.get("claim"), "stance": link.get("stance"), "locator": link.get("locator"),
    }


def check_connections(reader, target, locale, linear, graph=None):
    """Compare actual visible rows, including IDs, reasons, directions and evidence."""
    expected = [connection(v) for v in neighbors(reader, target, locale)]
    for surface, rows in (("list", linear), ("graph", graph)):
        if surface == "graph" and rows is None:
            continue
        if rows != expected:
            raise Invalid(f"{target}: {surface} differs from the v1 neighborhood")
    return len(expected)
