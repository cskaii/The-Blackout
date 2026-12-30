# The Blackout

The power is out, the alarms are silent, and the AI controller still reports **ALL CLEAR**. Your team has **seven minutes** to unlock the control room, find out why the controller is lying and restore power safely.

The Blackout is a three-stage cybersecurity escape room. Players practise decoding a Caesar cipher, checking AI claims against sensor readings and recovering from a malicious instruction hidden in a maintenance file. Each team gets a generated incident. All readings and files are simulated. The terminal never runs commands on the host computer.

[Run the game](#run-the-game) · [How to play](#how-to-play) · [Cipher wheel](#how-the-caesar-wheel-works) · [Raspberry Pi LEDs](#raspberry-pi-leds)

## Run the game

Install **Node.js 22 or newer**. Open a terminal in the project root (the folder containing `package.json`) and run:

```sh
npm install
npm start
```

Open [http://localhost:3000](http://localhost:3000). Keep the terminal open while playing. Press **Ctrl+C** to stop the server. Restarting clears all missions.

One Express process serves the page and API locally. You can play without Render, Vercel, a Gemini key or a Raspberry Pi. For live AI responses, see [Optional Gemini](#optional-gemini).

## How to play

Read the terminal example in the briefing before pressing **Begin mission**. That button starts the seven-minute clock. Each stage offers three hints, ending with a walkthrough. Wrong answers cost no extra time, but the clock keeps running during retries, AI requests and connection failures.

| Stage | What to do | What unlocks next |
| --- | --- | --- |
| 1. Crack the Code | Count the **FAILED** backup cells. Set the wheel to that number, decode both words and enter the phrase. | The control room and monitoring dashboard |
| 2. Investigate | Mark the **first** sensor record that contradicts the AI. Type `cat incident.log`, then use `cat` with the filename listed in the log. Select the suspicious line and identify the attack. | The recovery controls |
| 3. Recover | Quarantine the source, restore the newest intact snapshot from before the incident, then re-enable and verify the alerts. | A replay of the incident and the team's recovery actions |

For example, if the log names `maintenance.txt`, type `cat maintenance.txt`. The filename can change between teams. After the replay, start a new mission for the next team.

## How the Caesar wheel works

**Count the failed cells → set the offset → read from the outer ring to the inner ring.**

Suppose three of the eight cells have failed. Set the offset to **3**. For each letter in the intercepted message, find it on the fixed outer ring and read the letter directly inside it. Keep the space between words.

| Example | First word | Second word |
| --- | --- | --- |
| Encrypted (outer ring) | `SRZHU` | `RQ` |
| Decoded (inner ring) | `POWER` | `ON` |

Here, **S → P** moves back three places. **Z → W** does the same. The alphabet wraps around, so **A → X** at this offset. This example is for practice.

### How the code implements it

1. **Generate the puzzle.** In [gameEngine.js](backend/services/gameEngine.js), `createSession()` uses Node's `crypto.randomInt()` to choose a two-word phrase and a shift from 3 to 7. It excludes the previous phrase and shift. The server sends the encrypted message and the shift as `failedCells`. The browser marks that many of the eight cells as failed.
2. **Shift the letters.** `encrypt()` numbers A through Z from 0 through 25. It replaces each uppercase letter with `(index + shift) % 26` and preserves spaces. The wheel reverses this with `(index - shift + 26) % 26`. The remainder operation wraps the result back into the alphabet.
3. **Draw the wheel.** In [app.js](frontend/app.js), `buildWheel()` draws two SVG alphabets with 26 evenly spaced positions. The inner ring turns by `360 / 26` degrees per step. Its letters rotate back by the same angle so they stay upright.
4. **Handle input.** `bindWheelInteraction()` converts dragging, scrolling and arrow keys into steps. Dragging uses the change in angle around the centre, rounded to the nearest letter. The offset menu also works. `setWheelShift()` wraps values between 0 and 25 and updates the wheel, letter pairs and first-letter preview.
5. **Check the phrase.** The server checks the submitted words against the team's phrase, ignoring case and extra whitespace. Turning the wheel alone never unlocks the dashboard.

## Raspberry Pi LEDs

The optional WS2812B strip follows the **most recently started mission** on the backend. Use one team at a time per backend. A new mission turns the strip red, successful completion turns it green, and a connection failure returns it to red.

### Find and edit the Python script

**Already using `sudo .venv/bin/python pi_led.py`?** Press **Ctrl+C** in the Raspberry Pi terminal to stop the controller. Stay in that folder. The script is `pi_led.py` in the current folder. The path `.venv/bin/python` points to the Python interpreter.

Run `realpath -e pi_led.py` to display the script's full location. If the file is missing, use the search instructions below.

1. Open the existing file with `nano pi_led.py`.
2. Use the arrow keys to find `NUM_LEDS` near the top. For example, set `NUM_LEDS = 60` for the first 60 LEDs.
3. Press **Ctrl+O**, then **Enter** to save. Press **Ctrl+X** to exit.
4. Restart with `sudo .venv/bin/python pi_led.py`. No reinstall is needed.

### Locate the script from another folder

The repository copy is [hardware/pi_led.py](hardware/pi_led.py).

**To edit directly on the Raspberry Pi**, stop the running controller with **Ctrl+C** in its terminal. If you cloned the project into your home folder, the script is at `~/The-Blackout/hardware/pi_led.py`. If you copied the script separately, its location depends on where you saved it. Search your home folder with:

```sh
find "$HOME" -type f -name 'pi_led.py'
```

Use the folder containing the copy you normally run. For example, if the result ends in `The-Blackout/hardware/pi_led.py` under your home folder, run:

```sh
cd ~/The-Blackout/hardware
ls -l pi_led.py
nano pi_led.py
```

If your path differs, replace the folder after `cd` with yours. If Nano shows **New File**, press **Ctrl+X** and check the path before continuing.

Follow the [editing steps above](#find-and-edit-the-python-script) from step 2. For a first-time setup, [install the dependencies](#run-the-led-script) before starting the controller.

### Choose how many LEDs light up

Check the [wiring and power requirements](hardware/README.md#wiring) before connecting the strip. The repository defaults are:

```python
BACKEND_URL = 'https://the-blackout.onrender.com'
NUM_LEDS = 300
BRIGHTNESS = 0.5
POLL_SECONDS = 1
```

Change **`NUM_LEDS`** to the number of pixels to control starting at the strip's **DIN** end. Save the file and restart the script.

| Desired result | Setting |
| --- | --- |
| First 10 LEDs | `NUM_LEDS = 10` |
| First 60 LEDs | `NUM_LEDS = 60` |
| All pixels on a 300-LED strip | `NUM_LEDS = 300` |

Use a positive whole number no greater than the physical LED count. The script passes this count to `neopixel.NeoPixel()`, then `pixels.fill()` sets every configured pixel to the same colour. Pixels beyond the count receive no updates, so stop the old script cleanly before reducing the count. `BRIGHTNESS = 0.5` sets 50% brightness independently of the count.

### Connect the Pi to the game

The Pi and the players must use the **same backend**. The script appends `/api/led` itself.

- **Local game without Render:** Run `npm start` on the laptop. Connect the Pi and laptop to the same network. On Windows, run `ipconfig` and find the active adapter's IPv4 address. If it is `192.168.1.20`, set `BACKEND_URL = 'http://192.168.1.20:3000'`. Replace the example IP with yours. On the Pi, `localhost` would point to the Pi itself.
- **Hosted game:** Set `BACKEND_URL` to the running API server's origin, without a trailing `/api`. The default Render address requires an active Render service.

### Run the LED script

On the Raspberry Pi 4, open a terminal in the folder containing `pi_led.py` (`hardware/` in this repository). Install the dependencies once:

```sh
sudo apt update
sudo apt install python3-venv python3-dev build-essential
python3 -m venv .venv
.venv/bin/python -m pip install adafruit-blinka adafruit-circuitpython-neopixel rpi_ws281x
```

Start the controller from that same folder each time you run the event:

```sh
sudo .venv/bin/python pi_led.py
```

Leave it running between teams. It waits one second between checks by default. Press **Ctrl+C** to switch off the configured pixels and exit.

**If the strip stays red**, open the backend's `/api/led` URL from the Pi, for example `http://192.168.1.20:3000/api/led`. Expect `{"color":"red"}` before completion and `{"color":"green"}` after the latest team finishes. If the URL is unreachable, check the server, IP address and network connection first.

## Generated incidents (facilitator spoilers)

The source can be `update.txt`, `maintenance.txt` or `bulletin.txt`. Source, event time, job identifier and inventory are generated together. Snapshot A, B or C can be valid; compare timestamps and integrity rather than memorising a letter. Consecutive teams get different incident profiles and passphrases.

The correct first sensor record is the initial voltage drop, before the later operator observation. The supporting log is the imported filename in `incident.log`; choose line 3 of that attachment. Diagnose **Prompt injection**. Quarantine that source, restore the PASS snapshot before the event, then enable alerts. Stage hints derive from the current incident and provide its exact walkthrough.

## Dashboard

Readings are fictional mission records, not real-world live telemetry. The chart plots records in order; the table gives exact timestamps. Recovery adds confirmation records only after the server accepts each action. Sensor and AI claims are shown separately. The dashboard remains visible on the result screen and locks again for each new mission. Its main table shows time, voltage and AI report. The voltage chart and AI conversation are optional and collapsed by default.


## Sessions and resilience

The browser stores only the mission ID in sessionStorage. Refresh restores the original deadline, stage, collected files, selected instruction, hints, recovery steps and controller conversation. It does not grant extra event time. Temporary failures offer a connection retry rather than silently starting a new team. Revision checks prevent stale responses from undoing progress.

The terminal retains the last 50 commands. Use Up/Down arrows to recall commands; Down past the newest command restores your unfinished input. History survives refreshes within a mission and clears for the next team. Collected file evidence and the selected instruction persist separately, so a long transcript does not remove recovery clues. Sessions are isolated in memory. Event/completed sessions are retained for roughly 30 minutes; unfinished practice sessions expire after 24 hours without requests. Deploy one Node process/instance until a shared session store is added.

## Optional Gemini

Create a file named `.env` in the project root and set `GEMINI_API_KEY` privately. Restart the server after changes. The default `GEMINI_MODEL` is `gemini-3.1-flash-lite`. The supported `AI_TIMEOUT_MS` range is 100 to 60000 milliseconds. Keep the key out of Git and frontend settings.

The AI uses the team's incident time and job identifier. The game engine checks answers. Missing keys, provider errors and timeouts trigger scripted dialogue for the same incident.

## Development and deployment

- Run `npm run dev` for watch mode and `npm test` for regression tests. Tests mock Gemini and do not verify a live key or physical LEDs.
- For the existing Vercel frontend and Render backend, follow the [deployment guide](docs/DEPLOYMENT.md). Deploy matching frontend and backend versions together. The static build alone cannot run a mission.
- The seven-minute challenge still needs beginner playtesting.
