#!/usr/bin/env python3
"""Production WS2812B station light controller for Raspberry Pi 4."""
import json
import logging
import signal
import threading
from urllib.request import Request, HTTPRedirectHandler, build_opener

BACKEND_URL = 'https://the-blackout.onrender.com'
NUM_LEDS = 300  # Change to actual LED count; this controls only the first ten.
BRIGHTNESS = 0.5
POLL_SECONDS = 1


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None  # Treat unexpected redirects as an unavailable backend.


def read_color():
    request = Request(BACKEND_URL.rstrip('/') + '/api/led',
                      headers={'Accept': 'application/json', 'Cache-Control': 'no-cache'})
    with build_opener(NoRedirect()).open(request, timeout=5) as response:
        data = json.loads(response.read(4096))
    if not isinstance(data, dict) or data.get('color') not in ('red', 'green'):
        raise ValueError('Invalid LED response')
    return data['color']


def main():
    import board
    import neopixel
    if NUM_LEDS < 1 or not 0 < BRIGHTNESS <= 1 or POLL_SECONDS < 1:
        raise ValueError('Check LED count, brightness and polling interval')
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(message)s')
    stop = threading.Event()
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, lambda *_: stop.set())
    pixels = neopixel.NeoPixel(board.D18, NUM_LEDS, brightness=BRIGHTNESS,
                              auto_write=False, pixel_order=neopixel.GRB)
    last = None
    try:
        pixels.fill((255, 0, 0)); pixels.show()
        while not stop.is_set():
            try:
                color = read_color()
            except Exception as error:
                logging.warning('Status unavailable (%s); showing red', type(error).__name__)
                color = 'red'
            if color != last:
                pixels.fill((0, 255, 0) if color == 'green' else (255, 0, 0))
                pixels.show(); logging.info('LEDs %s', color); last = color
            stop.wait(POLL_SECONDS)
    finally:
        try:
            pixels.fill((0, 0, 0)); pixels.show()
        finally:
            pixels.deinit()


if __name__ == '__main__':
    main()
