"""Reusable Playwright checks. No site, history, permission grants or outside requests."""

import os
from pathlib import Path
import re
import shutil
import time
from urllib.parse import urlsplit

SURFACE = Path(__file__).with_name("surface.js").read_text(encoding="utf-8")
ORIGIN = "https://offline.test"
PREFIX = "/local/edition/moved/"
MIME = {"html": "text/html", "css": "text/css", "mjs": "text/javascript",
        "js": "text/javascript", "json": "application/json", "svg": "image/svg+xml"}


def launch(playwright):
    executable = os.environ.get("CHROMIUM_PATH", shutil.which("chromium")) or None
    return playwright.chromium.launch(executable_path=executable, headless=True, timeout=120000)


class LocalFiles:
    """Serve only the in-memory fixture and confirm offline state before interaction."""

    def __init__(self, browser, files, *, width=320, scripts=False, touch=False, state=None, delay_ms=0,
                 offline_after_load=False):
        # Some engines reject even intercepted documents in offline mode.
        # Their cold load still uses only the closed route below. Switch off
        # connectivity before the first interaction on every new page.
        self.offline_after_load = offline_after_load
        self.context = browser.new_context(
            offline=not offline_after_load, java_script_enabled=scripts, service_workers="block",
            storage_state=state, reduced_motion="reduce", has_touch=touch,
            viewport={"width": width, "height": 760},
        )
        self.files = files
        self.delay_ms = delay_ms
        self.requests, self.errors = [], []
        self.online_at_load = []
        self.page = self.context.new_page()
        self.page.set_default_timeout(15000)
        self.context.route("**/*", self._respond)
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))

    def _allows_query(self, key, query):
        return re.fullmatch(r"view=[1-9][0-9]*", query)

    def _respond(self, route):
        url = urlsplit(route.request.url)
        key = url.path.removeprefix(PREFIX)
        if (route.request.method != "GET" or f"{url.scheme}://{url.netloc}" != ORIGIN
                or not url.path.startswith(PREFIX) or key not in self.files
                or url.query and not self._allows_query(key, url.query)):
            self.errors.append(f"unexpected {route.request.resource_type} request")
            route.abort()
            return
        data = self.files[key]
        if self.delay_ms:
            # Controlled, serialized fixture delay. Never contact an actual slow service.
            time.sleep(self.delay_ms / 1000)
        self.requests.append((key, len(data)))
        content_type = MIME[key.rsplit(".", 1)[-1]] + "; charset=utf-8"
        route.fulfill(body=data, content_type=content_type)

    def open(self, name, fragment=""):
        if self.offline_after_load:
            self.context.set_offline(False)
        url = ORIGIN + PREFIX + name + ("#" + fragment if fragment else "")
        return self.navigate(lambda: self.page.goto(url))

    def navigate(self, action):
        """Confirm offline status for a new document, including a native link activation."""
        try:
            action()
            online = self.page.evaluate("navigator.onLine")
            # Chromium 151 can report online in a new document even when
            # transport is offline. Repeating set_offline(True) has no effect.
            # Keep the closed route in place throughout the transition.
            if online and not self.offline_after_load:
                self.context.set_offline(False)
        finally:
            self.context.set_offline(True)
        self.page.wait_for_function("navigator.onLine === false")
        self.online_at_load.append(online)
        return self.page

    def block_storage(self):
        self.context.add_init_script("""
            for (const key of ['localStorage', 'sessionStorage', 'indexedDB']) {
              Object.defineProperty(window, key, {get() { throw new DOMException('Blocked', 'SecurityError'); }});
            }
        """)

    def close(self):
        self.context.close()
        if self.errors:
            raise AssertionError(self.errors[:5])


def surface(page, *, targets="button, summary", graphics=None, focus=False, reduced=True, root="body", inline=None):
    """Check an opaque, light-background fixture. Return measurements or explicit issues."""
    scope = page.locator(root)
    result = scope.evaluate(SURFACE, dict(targets=targets, graphics=graphics, focus=focus,
                                          reduced=reduced, inline=inline))
    for role in ("link", "button", "textbox", "searchbox", "combobox", "slider", "checkbox", "radio"):
        count = scope.get_by_role(role, name="", exact=True).count()
        if count:
            result["issues"].append(f"{count} unnamed {role} controls")
    if result["issues"]:
        raise AssertionError(result["issues"][:10])
    return result


def enlarge(page):
    """Apply user-style overrides to the current DOM after mounting. Verify the actual size."""
    applied = page.evaluate("""() => {
        const root = document.documentElement;
        root.style.setProperty('font-size', '200%', 'important');
        for (const el of document.querySelectorAll('*')) {
            el.style.setProperty('line-height', '1.5', 'important');
            el.style.setProperty('letter-spacing', '.12em', 'important');
            el.style.setProperty('word-spacing', '.16em', 'important');
            if (el.localName === 'p') el.style.setProperty('margin-block-end', '2em', 'important');
        }
        const css = getComputedStyle(root);
        const near = (actual, expected) => Math.abs(parseFloat(actual) - expected) < .02;
        const para = document.querySelector('p');
        const p = para && getComputedStyle(para);
        return css.fontSize === '32px' && near(css.lineHeight, 48) && near(css.letterSpacing, 3.84) &&
            near(css.wordSpacing, 5.12) && (!p || near(p.marginBlockEnd, 2 * parseFloat(p.fontSize)));
    }""")
    if not applied:
        raise AssertionError("Unverified type enlargement or text spacing")


def guide_connections(page):
    """Read actual visible link text, nearby domain, evidence and reasons from the guide."""
    return page.locator("article[id]").evaluate_all("""
    articles => {
      const visible = el => el && !el.closest('[aria-hidden="true"]') &&
        el.checkVisibility({visibilityProperty: true, opacityProperty: true});
      return Object.fromEntries(articles.filter(visible).map(article => [
        article.id, [...article.querySelectorAll('li[data-direction]')].filter(visible).map(li => {
          const first = selector => {
            const el = li.querySelector(selector);
            return visible(el) ? el : null;
          };
          const text = selector => first(selector)?.textContent ?? null;
          const target = selector => first(selector)?.hash.slice(1) ?? null;
          return {
            from: li.dataset.from, to: li.dataset.to, type: li.dataset.type,
            direction: li.dataset.direction, target: target('.neighbor'),
            name: text('.neighbor > bdi'), lang: first('.neighbor > bdi')?.lang,
            domains: [...li.querySelectorAll('.domains > bdi')].filter(visible).map(n => n.textContent),
            label: text('.kind > bdi'), why: text('.why > bdi'),
            whyLang: first('.why > bdi')?.lang, advisory: Boolean(first('.advice')),
            claim: target('.claim'), stance: first('[data-stance]')?.dataset.stance ?? null,
            locator: text('.locator')
          };
        })
      ]));
    }
    """)


def visible_parts(scope, selectors=None):
    """Read real visible lesson parts by host selectors, or fixture data-slot markers."""
    return scope.evaluate("""
    (root, selectors) => {
      const slots = selectors
        ? Object.entries(selectors).flatMap(([key, selector]) =>
            [...root.querySelectorAll(selector)].map(el => [key, el]))
        : [...root.querySelectorAll('[data-slot]')].map(el => [el.dataset.slot, el]);
      const visible = el => !el.closest('[aria-hidden="true"]') &&
        el.checkVisibility({visibilityProperty: true, opacityProperty: true});
      const observed = Object.create(null);
      for (const [key, el] of slots) {
        if (!visible(el)) continue;
        if (Object.hasOwn(observed, key)) throw new Error('Duplicate component ' + key);
        const fallback = '.fallback, [data-fallback="true"]';
        observed[key] = {
          text: el.innerText, lang: el.closest('[lang]')?.lang,
          fallback: Boolean(el.closest(fallback)) || [...el.querySelectorAll(fallback)].some(visible),
          embedded: [...el.querySelectorAll('[lang]')].filter(visible).map(n => n.lang),
        };
      }
      return observed;
    }
    """, selectors)
