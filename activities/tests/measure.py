"""Optional local timing check, with no connection to an external host."""

import gzip
import os
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
SAMPLES = 3


def sample(browser, url):
    context = browser.new_context(
        viewport={"width": 375, "height": 740}, has_touch=True, is_mobile=True,
        reduced_motion="reduce", service_workers="block",
    )
    try:
        page = context.new_page()
        session = context.new_cdp_session(page)
        session.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        session.send("Network.enable")
        session.send("Network.emulateNetworkConditions", {
            "offline": False, "latency": 250, "downloadThroughput": 50000, "uploadThroughput": 20000,
        })
        page.goto(url)
        page.wait_for_selector("[data-player-controls]:visible")
        timing = page.evaluate("""() => {
          const nav = performance.getEntriesByType('navigation')[0]
          return [nav.loadEventEnd, nav.responseEnd, nav.encodedBodySize]
        }""")
        page.locator('.ok-choices a[href="#string"]').tap()
        page.locator('a[href="#string-model"]').tap()
        page.locator('[data-input="mode"]').select_option("4")
        page.locator('#string [data-reset]').tap()
        if "100 Hz" not in page.locator("#string .ok-result").inner_text():
            raise RuntimeError("Unexpected model result")
        if page.evaluate("document.documentElement.scrollWidth > innerWidth"):
            raise RuntimeError("Horizontal overflow")
        return timing
    finally:
        context.close()


def measure(directory):
    views = {"/" + name: (directory / name).read_bytes() for name in ("index.html", "pt-BR.html")}
    compressed = {path: gzip.compress(raw, mtime=0) for path, raw in views.items()}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path not in compressed:
                self.send_error(404)
                return
            data = compressed[self.path]
            self.send_response(200)
            self.send_header("Content-Type", "text/html;charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Encoding", "gzip")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    # Serve exactly two build outputs over a temporary loopback socket only.
    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server, sync_playwright() as runner:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
            browser = runner.chromium.launch(executable_path=executable, headless=True)
            print("Chromium", browser.version, "· 375 × 740 CSS px · CPU 4× slower · 250 ms · 400 kbit/s")
            for name, raw in views.items():
                url = f"http://127.0.0.1:{server.server_port}" + name
                times = [sample(browser, url) for _ in range(SAMPLES)]
                if any(size != len(compressed[name]) for _, _, size in times):
                    raise RuntimeError("Compressed byte count differs from the test response")
                loads = [round(t[0]) for t in times]
                print(name, len(raw), "bytes ·", len(compressed[name]), "gzip · load ms", loads,
                      "· median", statistics.median(loads), "· last byte ms", [round(t[1]) for t in times])
            browser.close()
        finally:
            server.shutdown()
            thread.join()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as parent:
        folder = Path(parent) / "preview"
        subprocess.run([sys.executable, "-m", "activities.preview", folder],
                       cwd=ROOT, check=True, stdout=subprocess.PIPE)
        measure(folder)
