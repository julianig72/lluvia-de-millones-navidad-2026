import functools
import http.server
import json
import sys
import threading
import unittest
from pathlib import Path

from playwright.sync_api import sync_playwright


class ScaleZoomTest(unittest.TestCase):
    def test_visible_prizes_and_rendered_zoom(self):
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(Path(__file__).resolve().parents[1]))
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(headless=True, channel="msedge" if sys.platform == "win32" else None)
                try:
                    for width in [1280, 375]:
                        with self.subTest(width=width):
                            page = browser.new_page(viewport={"width": width, "height": 900})
                            try:
                                page.route("https://tile.openstreetmap.org/**", lambda route: route.abort())
                                page.goto(f"http://127.0.0.1:{server.server_port}/")
                                page.wait_for_selector(".number-prize")
                                self.assertIn("400.000", page.locator(".number-prize").nth(2).text_content())
                                self.assertTrue(page.locator(".number-zoom-in").is_visible())
                                page.locator("#numberInput").fill("76")
                                page.locator("#numberSubmit").click()
                                self.assertIn("220", page.locator(".number-prize").nth(2).text_content())
                                svg = page.locator(".number-scale")
                                old_width = svg.bounding_box()["width"]
                                self.assertAlmostEqual(old_width, int(svg.get_attribute("width")), delta=1)
                                prize_height = page.locator(".number-prize").nth(2).bounding_box()["height"]
                                self.assertGreaterEqual(prize_height, 14)

                                def centers():
                                    return page.locator(".number-scale circle").evaluate_all(
                                        "(nodes) => nodes.map(n => {const b=n.getBoundingClientRect();return b.x+b.width/2})")

                                old_centers = centers()
                                page.locator(".number-zoom-in").click()
                                new_width = svg.bounding_box()["width"]
                                self.assertGreater(new_width, old_width * 1.4)
                                new_centers = centers()
                                self.assertAlmostEqual((new_centers[3] - new_centers[2]) / (old_centers[3] - old_centers[2]),
                                                       (new_width - 120) / (old_width - 120), places=5)
                                self.assertAlmostEqual(page.locator(".number-prize").nth(2).bounding_box()["height"],
                                                       prize_height, delta=1)
                                page.locator(".number-zoom-out").click()
                                self.assertAlmostEqual(svg.bounding_box()["width"], old_width, delta=1)
                                self.assertFalse(page.locator(".number-zoom-out").is_disabled())
                                page.locator(".number-zoom-out").click()
                                self.assertGreater(page.locator(".number-scale circle").count(), 5)
                                for _ in range(10):
                                    if page.locator(".number-zoom-out").is_disabled():
                                        break
                                    page.locator(".number-zoom-out").click()
                                self.assertIn("00000–99999", page.locator(".number-range").inner_text())
                                self.assertTrue(page.locator(".number-zoom-out").is_disabled())
                                records = json.loads((Path(__file__).resolve().parents[1] / "assets" / "prize-catalog.json").read_text(encoding="utf-8"))["records"]
                                eligible = [row for row in records if any(kind != "r" for kind, _ in row[1:])]
                                shown = page.locator(".number-scale circle").evaluate_all(
                                    "(nodes)=>nodes.map(n=>Number(n.dataset.number))")
                                self.assertEqual(shown, [row[0] for row in eligible])
                                self.assertLessEqual(svg.bounding_box()["width"], page.locator(".number-scroll").bounding_box()["width"] + 1)
                                first, last = eligible[0][0], eligible[-1][0]
                                self.assertAlmostEqual((centers()[-1] - centers()[0]) / (svg.bounding_box()["width"] - 120),
                                                       (last - first) / 99999, places=5)
                                page.locator('.number-scale circle[data-number="65539"]').focus()
                                page.keyboard.press("Enter")
                                self.assertEqual(page.locator("#numberInput").input_value(), "65539")
                                self.assertIn("50.000", page.locator(".number-target + .number-prize").text_content())
                                for number in ["0", "99999"]:
                                    page.locator("#numberInput").fill(number)
                                    page.locator("#numberSubmit").click()
                                    page.locator(".number-zoom-all").click()
                                    self.assertIn("00000–99999", page.locator(".number-range").inner_text())
                                    self.assertEqual(page.locator(".number-scale circle").count(), len(eligible) + 1)
                                    self.assertEqual(page.locator(f'.number-scale circle[data-number="{number}"]').count(), 1)
                                    page.locator(".number-zoom-reset").click()
                                    self.assertIn("100", page.locator(".number-zoom-level").inner_text())
                                    self.assertFalse(page.locator(".number-zoom-out").is_disabled())
                                self.assertTrue(page.evaluate("document.documentElement.scrollWidth <= window.innerWidth"))
                            finally:
                                page.close()
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    unittest.main()
