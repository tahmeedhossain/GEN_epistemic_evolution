#!/usr/bin/env python3
"""Capture the screenshots used as figures in the paper (paper/figures/*.png).

Usage: python3 scripts/capture_screens.py     (needs: pip install playwright; playwright install chromium)
The layouts come from a force simulation with random starting positions, so each run gives a
slightly different but equivalent picture.
"""
import functools
import http.server
import socketserver
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "paper/figures"


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def serve():
    handler = functools.partial(Quiet, directory=str(ROOT))
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    return httpd, f"http://127.0.0.1:{httpd.server_address[1]}"


def main():
    httpd, base = serve()
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        ctx = b.new_context(viewport={"width": 1400, "height": 860}, device_scale_factor=2, color_scheme="light")

        # Figure: the same stage drawn with gate nodes (v1.0) and with coloured edges (v1.1)
        for v in ("v1.0", "v1.1"):
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errors.append(str(e)))
            pg.goto(f"{base}/{v}/index.html?embed=1")
            pg.wait_for_timeout(800)
            for _ in range(3):
                pg.click("#next")
                pg.wait_for_timeout(250)
            pg.wait_for_timeout(5500)
            pg.click("#fit")
            pg.wait_for_timeout(1200)
            pg.locator(".canvas").screenshot(path=str(OUT / f"stage4_{v.replace('.', '')}.png"))
            pg.close()

        # Figure: the reader at the start of quantum mechanics (section 17, second paragraph)
        ctx2 = b.new_context(viewport={"width": 1500, "height": 900}, device_scale_factor=2, color_scheme="light")
        pg = ctx2.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(f"{base}/v3.1/index.html?embed=1")
        pg.wait_for_timeout(800)
        pg.click("#keyBtn")          # hide the legend; the figure caption explains the colours
        pg.evaluate("document.querySelector('#sec17 p.para:nth-of-type(2)').scrollIntoView()")
        pg.wait_for_timeout(200)
        pg.evaluate("document.getElementById('reader').scrollBy(0,-300)")
        pg.wait_for_timeout(7000)
        pg.screenshot(path=str(OUT / "reader_v31_sec17.png"))

        # Figure: the whole network at the end of the note, on a taller canvas
        ctx3 = b.new_context(viewport={"width": 2000, "height": 1500}, device_scale_factor=1.5, color_scheme="light")
        pg = ctx3.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(f"{base}/v3.1/index.html?embed=1")
        pg.wait_for_timeout(800)
        pg.click("#keyBtn")
        pg.evaluate("const r=document.getElementById('reader'); r.scrollTop=r.scrollHeight")
        pg.wait_for_timeout(7000)
        pg.click("#whole")
        pg.wait_for_timeout(1500)
        pg.locator(".canvas").screenshot(path=str(OUT / "whole_v31.png"))
        pg.check("#emph")
        pg.wait_for_timeout(600)
        pg.locator(".canvas").screenshot(path=str(OUT / "whole_v31_emphasis.png"))
        b.close()
    httpd.shutdown()
    print("errors:", errors)


if __name__ == "__main__":
    main()
