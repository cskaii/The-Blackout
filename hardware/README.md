# WS2812B LEDs — follow the newest game

No station setup page, key, pairing or session files are required.
The Pi follows the latest successfully started mission on this backend:
Begin mission = red; confirmed completion = green; next team begins = red.
Older sessions and page refreshes do not change which mission is followed.
An invalid/failed start does not replace the current mission.

## Deploy

Commit/push the changes, then deploy the updated Render backend and Vercel
frontend. BLACKOUT_STATIONS is no longer used and can be removed from Render.
Existing browser pairing data is ignored; no console cleanup is needed.
Open the normal game URL on the laptop:
https://the-blackout-beta.vercel.app

## Run on the Raspberry Pi 4

Copy pi_led.py to a folder on the Pi. Open Terminal in that folder:

```sh
sudo apt update
sudo apt install python3-venv python3-dev build-essential
python3 -m venv .venv
.venv/bin/python -m pip install adafruit-blinka adafruit-circuitpython-neopixel rpi_ws281x
sudo .venv/bin/python pi_led.py
```

Leave it running. Students just begin and complete games; nothing is entered
between teams. No station.json or session.txt is needed.

Settings at the top of pi_led.py:
- BACKEND_URL: https://the-blackout.onrender.com (no /api).
- NUM_LEDS: currently 10, controlling only the first ten. Set the actual count
  when known to control the full strip.
- BRIGHTNESS: 0.1 (10%).
- POLL_SECONDS: 2.

The Pi needs internet access. It initially shows red, reads GET /api/led every
two seconds, and shows red on network errors. A solved mission stays green until
the next mission starts. Ctrl+C stops the script and turns LEDs off. Run it again
when restarting the Pi; automatic startup is not configured. Forced shutdown or
power loss cannot guarantee an LED update. Hardware has not been verified.

## Wiring

Use GPIO18 (physical pin 12) through a fast 3.3V-to-5V level shifter such as
74AHCT125 to strip DIN, an appropriately rated external regulated 5V supply, and
common ground. Never power a strip from a GPIO signal pin or feed 5V into GPIO.
Full-strip supply sizing and power injection depend on actual count and wiring.
Low software brightness does not replace correct power sizing. GPIO18 PWM can
conflict with analogue audio; disable that audio when using this pin. If colours
are reversed, change neopixel.GRB to neopixel.RGB in the script.
https://learn.adafruit.com/neopixels-on-raspberry-pi/raspberry-pi-wiring

## Single-team behaviour

Any visitor who starts a new mission on this public backend takes over the
lights, as requested. This is intended for one team playing at a time. The read
endpoint returns only the colour, with no mission IDs or player data.
Run one backend instance: the newest mission pointer and sessions are in memory.
Backend restart/redeployment returns the lights to red; start a fresh mission.
Multiple backend instances need shared storage before use.

There is no QR/external app timer integration. The seven-minute game timer stays.
The desktop used to write the script need not stay on. The Pi, strip supply,
game laptop and hosted backend must be running during the event.
