"""Real Chrome checks. Run: python tests/motion_browser_test.py [--baseline-index PATH]."""
import argparse
import functools
import http.server
import os
import pathlib
import threading
import time
import unittest
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
OPTIONS = None
FIXTURE = "\n".join(
    f"# Category {i}\n" + "\n".join(
        f"{j}. Quote {i}-{j} with [a focusable link](https://example.com). "
        + "Readable text stays still. " * 5
        + ("\n > [!note]\n > Preserved callout." if j == 1 else "")
        for j in range(1, 16)) for i in range(4))


class Handler(http.server.SimpleHTTPRequestHandler):
    markdown = None
    delay = 0
    status = 200

    def do_GET(self):
        if self.path.split('?')[0] in ('/', '/index.html') and OPTIONS.baseline_index:
            data = pathlib.Path(OPTIONS.baseline_index).read_bytes()
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(data)
        elif self.path.split('?')[0].endswith('.md') and self.markdown is not None:
            time.sleep(self.delay)
            self.send_response(self.status)
            self.send_header('Content-Type', 'text/plain; charset=utf-8')
            self.end_headers()
            self.wfile.write(self.markdown.encode('utf-8'))
        else:
            super().do_GET()

    def log_message(self, *_):
        pass


class MotionBrowserTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = http.server.ThreadingHTTPServer(
            ('127.0.0.1', 0), functools.partial(Handler, directory=str(ROOT)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}/'
        cls.playwright = sync_playwright().start()
        executable = os.getenv('PLAYWRIGHT_CHROMIUM_EXECUTABLE')
        options = {'executable_path': executable} if executable else {'channel': 'chrome'}
        cls.browser = cls.playwright.chromium.launch(headless=True, **options)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Handler.markdown, Handler.delay, Handler.status = FIXTURE, 0, 200
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1000})
        self.page = self.context.new_page()
        self.errors = []
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))
        # External fonts are not part of the local application acceptance checks.
        self.page.route('https://fonts.googleapis.com/**', lambda route: route.fulfill(status=200, content_type='text/css', body=''))
        self.page.route('https://fonts.gstatic.com/**', lambda route: route.fulfill(status=200, body=''))
        self.page.add_init_script('''
          window.scrollCalls = [];
          for (const [object, key] of [[window, 'scrollTo'], [Element.prototype, 'scrollIntoView']]) {
            const original = object[key];
            object[key] = function(options) {
              window.scrollCalls.push(options);
              return original.apply(this, arguments);
            };
          }
        ''')

    def tearDown(self):
        try:
            self.assertEqual(self.errors, [], 'application page errors')
        finally:
            self.context.close()

    def load(self):
        self.page.goto(self.url, wait_until='domcontentloaded')
        self.page.wait_for_selector('.category')
        self.page.wait_for_timeout(750)

    def height(self, index=1):
        return self.page.locator(f'#category-{index}').evaluate('(el) => el.getBoundingClientRect().height')

    def test_accordion_intermediate_geometry_and_reversal(self):
        self.load()
        self.assertEqual(self.height(), 0)
        self.page.evaluate("toggleCategory('category-1')")
        self.page.wait_for_timeout(450)
        target = self.height()
        self.page.evaluate("toggleCategory('category-1')")
        self.page.wait_for_timeout(450)
        self.page.evaluate("toggleCategory('category-1')")
        self.page.wait_for_timeout(80)
        middle = self.height()
        self.assertTrue(0 < middle < target - 1, f'opening should interpolate: {middle=} {target=}')
        self.page.evaluate("toggleCategory('category-1')")
        reverse_start = self.height()
        self.page.wait_for_timeout(70)
        self.assertTrue(0 < self.height() < reverse_start, 'closing should interpolate from current height')
        self.page.wait_for_timeout(400)
        self.assertEqual(self.height(), 0)
        self.page.evaluate("toggleCategory('category-1'); toggleCategory('category-1'); toggleCategory('category-1')")
        self.page.wait_for_timeout(450)
        self.assertEqual(self.page.locator('#title-category-1').get_attribute('aria-expanded'), 'true')
        self.assertGreater(self.height(), target - 2)
        self.page.evaluate('expandAll(); collapseAll(); expandAll(); collapseAll()')
        self.page.wait_for_timeout(450)
        self.assertEqual(self.page.locator('.category-header[aria-expanded="true"]').count(), 0)
        self.assertTrue(self.page.locator('.quotes').evaluate_all('(els) => els.every(el => el.getBoundingClientRect().height === 0)'))
        self.page.locator('#title-category-1').focus()
        self.page.keyboard.press('Enter')
        self.page.wait_for_timeout(380)
        self.page.locator('#category-1 a').first.focus()
        self.page.evaluate('collapseAll()')
        self.assertTrue(self.page.locator('#title-category-1').evaluate('(el) => el === document.activeElement'))
        self.page.wait_for_timeout(380)
        self.page.locator('#title-category-1').focus()
        self.page.keyboard.press('Space')
        self.page.wait_for_timeout(380)
        self.page.keyboard.press('Space')
        self.page.wait_for_timeout(380)
        self.page.locator('#category-1 a').first.evaluate('(el) => el.focus()')
        self.assertFalse(self.page.locator('#category-1').evaluate('(el) => el.contains(document.activeElement)'), 'closed links must be inert')

    def test_navigation_after_batch_animation_and_progress(self):
        self.load()
        self.page.evaluate("expandAll(); jumpToCategory('category-2')")
        # Native smooth-scroll timing varies across Chromium builds; check the final alignment.
        self.page.wait_for_function(
            "Math.abs(document.getElementById('section-category-2').getBoundingClientRect().top - 84) <= 4",
            timeout=4000,
        )
        self.assertEqual(self.page.locator('#toc-category-2').get_attribute('aria-current'), 'true')
        self.assertEqual(self.page.locator('#reading-progress').count(), 1)
        self.page.locator('#jump-bottom').click()
        self.page.wait_for_timeout(1100)
        self.assertGreater(self.page.locator('#reading-progress').evaluate('(el) => el.getBoundingClientRect().width'), 1400)

    def test_page_jumps_use_settled_layout_and_latest_navigation(self):
        Handler.markdown = None
        self.load()
        for folding, initial in [('expandAll()', 'collapseAll()'), ('collapseAll()', 'expandAll()')]:
            with self.subTest(folding=folding):
                self.page.evaluate(initial)
                self.page.wait_for_timeout(450)
                self.page.evaluate("window.scrollTo({top:0,behavior:'instant'})")
                self.page.evaluate(folding)
                self.page.wait_for_timeout(80)
                self.page.locator('#jump-bottom').click()
                self.page.wait_for_timeout(1700)
                gap = self.page.evaluate('document.documentElement.scrollHeight - innerHeight - scrollY')
                self.assertAlmostEqual(gap, 0, delta=2, msg='bottom uses final folded document height')
        for destination in ['#jump-top', '#toc-category-2']:
            with self.subTest(latest=destination):
                self.page.evaluate('collapseAll()')
                self.page.wait_for_timeout(450)
                self.page.evaluate("window.scrollTo({top:0,behavior:'instant'}); expandAll()")
                self.page.wait_for_timeout(80)
                self.page.locator('#jump-bottom').click()
                self.page.wait_for_timeout(30)
                self.page.locator(destination).click()
                self.page.wait_for_timeout(1700)
                if destination == '#jump-top':
                    self.assertAlmostEqual(self.page.evaluate('scrollY'), 0, delta=2)
                else:
                    self.assertAlmostEqual(self.page.locator('#section-category-2').bounding_box()['y'], 84, delta=4)
                    self.assertEqual(self.page.locator('#toc-category-2').get_attribute('aria-current'), 'true')

    def test_reduced_motion_at_load_and_runtime(self):
        self.page.emulate_media(reduced_motion='reduce')
        self.load()
        self.page.evaluate("toggleCategory('category-1')")
        self.assertGreater(self.height(), 100)
        self.page.evaluate("toggleCategory('category-1'); jumpToCategory('category-2')")
        self.page.locator('#jump-top').click()
        self.page.locator('#jump-bottom').click()
        self.assertTrue(self.page.evaluate("scrollCalls.every(call => !call || call.behavior !== 'smooth')"), 'JS honors reduced-motion scrolling')
        self.page.emulate_media(reduced_motion='no-preference')
        self.page.evaluate("toggleCategory('category-1')")
        self.page.wait_for_timeout(60)
        self.page.emulate_media(reduced_motion='reduce')
        self.page.wait_for_timeout(50)
        self.assertGreater(self.height(), 100)
        self.assertEqual(self.page.evaluate("document.getAnimations().filter(a => a.playState === 'running').length"), 0)
        self.page.evaluate('collapseAll()')
        self.assertEqual(self.height(), 0)
        self.page.emulate_media(reduced_motion='no-preference')
        self.page.evaluate('expandAll()')
        self.page.wait_for_timeout(450)
        self.page.evaluate("window.scrollTo({top:0,behavior:'instant'}); document.getElementById('jump-bottom').click()")
        self.page.wait_for_timeout(70)
        self.page.emulate_media(reduced_motion='reduce')
        self.page.wait_for_timeout(50)
        stopped = self.page.evaluate('window.scrollY')
        self.page.wait_for_timeout(180)
        self.assertAlmostEqual(self.page.evaluate('window.scrollY'), stopped, delta=2, msg='runtime preference stops ongoing native smooth scrolling')

    def test_drawer_focus_scrim_escape_and_resize(self):
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.load()
        menu = self.page.locator('#menu-btn')
        menu.click()
        self.page.wait_for_timeout(100)
        x = self.page.locator('#sidebar').bounding_box()['x']
        self.assertTrue(-272 < x < 0, f'drawer interpolates: {x=}')
        self.page.wait_for_timeout(280)
        self.assertTrue(self.page.locator('#sidebar').evaluate('(el) => el.contains(document.activeElement)'))
        self.assertTrue(self.page.locator('main').evaluate('(el) => el.inert'))
        self.page.keyboard.press('Shift+Tab')
        self.assertTrue(self.page.locator('#sidebar').evaluate('(el) => el.contains(document.activeElement)'))
        self.page.keyboard.press('Tab')
        self.assertTrue(self.page.locator('#sidebar button').first.evaluate('(el) => el === document.activeElement'))
        self.page.keyboard.press('Escape')
        closing_opacity = float(self.page.locator('#overlay').evaluate('(el) => getComputedStyle(el).opacity'))
        self.page.wait_for_timeout(80)
        self.assertTrue(0 < float(self.page.locator('#overlay').evaluate('(el) => getComputedStyle(el).opacity')) < closing_opacity)
        self.assertTrue(menu.evaluate('(el) => el === document.activeElement'))
        self.page.wait_for_timeout(380)
        self.assertFalse(self.page.locator('body').evaluate("el => el.classList.contains('no-scroll')"))
        menu.click()
        self.page.wait_for_timeout(380)
        self.page.locator('#overlay').click(position={'x': 360, 'y': 400})
        self.page.wait_for_timeout(380)
        self.assertEqual(menu.get_attribute('aria-expanded'), 'false')
        menu.click()
        self.page.set_viewport_size({'width': 1440, 'height': 1000})
        self.page.wait_for_timeout(380)
        self.assertFalse(self.page.locator('main').evaluate('(el) => el.inert'))
        self.assertFalse(self.page.locator('body').evaluate("el => el.classList.contains('no-scroll')"))
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.wait_for_timeout(380)
        self.page.locator('#sidebar a').first.evaluate('(el) => el.focus()')
        self.assertFalse(self.page.locator('#sidebar').evaluate('(el) => el.contains(document.activeElement)'), 'hidden drawer must be inert')

    def test_toc_moves_keyboard_focus_to_opened_chapter_on_mobile(self):
        self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.emulate_media(reduced_motion='reduce')
        self.load()
        self.page.locator('#menu-btn').focus()
        self.page.keyboard.press('Enter')
        self.page.locator('#toc-category-2').focus()
        self.page.keyboard.press('Enter')
        title = self.page.locator('#title-category-2')
        self.assertEqual(title.get_attribute('aria-expanded'), 'true')
        self.assertEqual(self.page.locator('#menu-btn').get_attribute('aria-expanded'), 'false')
        self.assertTrue(title.evaluate('el => el === document.activeElement'))
        self.page.keyboard.press('Tab')
        self.assertTrue(self.page.locator('#category-2 a').first.evaluate('el => el === document.activeElement'))

    def test_widths_and_no_continuous_motion(self):
        self.load()
        for width, height in [(390, 844), (820, 1000), (1440, 1000), (1920, 1080)]:
            with self.subTest(width=width):
                self.page.set_viewport_size({'width': width, 'height': height})
                self.page.wait_for_timeout(750)
                self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), width)
                self.assertTrue(self.page.locator('.hero h1').is_visible())
                if OPTIONS.artifacts:
                    self.page.screenshot(path=str(pathlib.Path(OPTIONS.artifacts) / f'viewport-{width}.png'))
        self.assertEqual(self.page.evaluate("document.getAnimations().filter(a => a.playState === 'running').length"), 0)

    def test_delayed_empty_malformed_and_error_loading(self):
        Handler.delay = 0.7
        self.page.goto(self.url, wait_until='domcontentloaded')
        self.assertTrue(self.page.locator('.state.loading').is_visible())
        self.page.wait_for_selector('.category')
        self.assertEqual(self.page.locator('.category').count(), 4)
        for body, status, message in [('', 200, '文件内容为空'), ('malformed', 200, '文件内容为空'), ('missing', 404, '404')]:
            Handler.markdown, Handler.delay, Handler.status = body, 0, status
            self.page.reload(wait_until='domcontentloaded')
            self.page.wait_for_selector('.state.error')
            self.assertIn(message, self.page.locator('.state.error').inner_text())
            self.assertIn('打开网页.cmd', self.page.locator('.state.error').inner_text())

    def test_real_markdown_content_preserved(self):
        Handler.markdown = None
        self.load()
        source = (ROOT / '心灵鸡汤.md').read_text(encoding='utf-8')
        import re
        expected = sum(bool(body.strip()) for body in re.findall(
            r'^[ \t]*\d+\.[^\S\n]*([\s\S]*?)(?=^[ \t]*(?:\d+\.|#{1,2}\s)|\Z)',
            source, re.MULTILINE))
        self.assertEqual(self.page.locator('.quote-item').count(), expected)
        self.assertGreater(self.page.locator('.callout').count(), 0)
        def assert_default_closed():
            self.assertEqual(self.page.locator('.category-header[aria-expanded="true"]').count(), 0)
            self.assertTrue(self.page.locator('.quotes').evaluate_all(
                '(els) => els.every(el => el.inert && el.getAttribute("aria-hidden") === "true" && el.getBoundingClientRect().height === 0)'))

        assert_default_closed()
        self.page.locator('.category-header').first.click()
        self.page.wait_for_timeout(450)
        self.assertEqual(self.page.locator('.category-header').first.get_attribute('aria-expanded'), 'true')
        self.page.reload(wait_until='domcontentloaded')
        self.page.wait_for_selector('.category')
        self.page.wait_for_timeout(750)
        assert_default_closed()
        self.page.locator('#toc-category-2').click()
        self.page.wait_for_timeout(1100)
        self.assertEqual(self.page.locator('.category-header[aria-expanded="true"]').count(), 1)
        self.assertEqual(self.page.locator('#title-category-2').get_attribute('aria-expanded'), 'true')
        self.assertEqual(self.page.locator('.toc-item').count(), self.page.locator('.category').count())
        self.assertEqual(self.page.locator('.topbar-actions a[target="_blank"][rel="noopener"]').count(), 3)
        # The user's real first category has 141 quotes: do not only exercise tiny fixtures.
        self.page.evaluate("collapseAll(); window.scrollTo({top:0,behavior:'instant'})")
        self.page.wait_for_timeout(450)
        self.page.evaluate("toggleCategory('category-0')")
        self.page.wait_for_timeout(450)
        full = self.height(0)
        self.page.evaluate("toggleCategory('category-0')")
        self.page.wait_for_timeout(80)
        self.assertTrue(0 < self.height(0) < full)
        self.page.evaluate("toggleCategory('category-0')")
        self.page.wait_for_timeout(450)
        self.assertAlmostEqual(self.height(0), full, delta=1)
        self.page.evaluate('expandAll()')
        self.page.wait_for_timeout(450)
        self.assertEqual(self.page.locator('.category-header[aria-expanded="true"]').count(), self.page.locator('.category').count())
        self.page.evaluate('collapseAll()')
        self.page.wait_for_timeout(450)
        self.assertTrue(self.page.locator('.quotes').evaluate_all('(els) => els.every(el => el.getBoundingClientRect().height === 0)'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--baseline-index')
    parser.add_argument('--artifacts')
    OPTIONS, remaining = parser.parse_known_args()
    if OPTIONS.artifacts:
        pathlib.Path(OPTIONS.artifacts).mkdir(parents=True, exist_ok=True)
    unittest.main(argv=[__file__] + remaining, verbosity=2)
