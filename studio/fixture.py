"""Internal development fixture. Resolve the unreviewed M1 example locally, unchanged."""

import shutil
import tempfile
from pathlib import Path

from knowledge.bundle import load
from knowledge.formats import encode
from knowledge.proof import editions, filename
from knowledge.reader import Reader


def fixture(package):
    if package["mode"] != "example":
        raise ValueError("Studio preview requires the example.")
    reader = Reader(package, preview=True)
    result = {}
    for locale in package["locales"]:
        pages = []
        for record in package["records"]:
            page = reader.read(record["id"], locale)
            # Project only the public fields the simulated host needs. Keep all
            # localization metadata. No private input or fabricated permissions.
            pages.append({
                key: page[key] for key in ("id", "label", "summary", "domains", "vocabulary", "levels")
            })
            pages[-1]["details"] = {
                k: v for k, v in page["details"].items() if k in ("objective", "criterion", "steps", "uses", "hints")
            }
            pages[-1]["links"] = [
                edge for edge in page["links"] if edge["type"] in ("application", "association")
            ]
        result[locale] = {"file": filename(locale, reader.default), "pages": pages}
    return result


if __name__ == "__main__":
    package = load()
    data = fixture(package)
    output = Path(__file__).resolve().parent / "dist"
    destination = output / "preview" / "reader"
    destination.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        generated = Path(temp) / "reader"
        editions(package, generated)
        for source in generated.iterdir():
            shutil.copyfile(source, destination / source.name)
    (output / "fixture.json").write_bytes(encode(data))
