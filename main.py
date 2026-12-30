"""
This is the main driver script that is always-on in the background.
For now, it is simply a loop that calls the API at a fixed interval and saves these as files.
In the future, potentially, consider replacing with proper queueing, jobs, and multiprocessing
"""

import argparse
import requests
import time
import datetime
from datetime import timezone
import os

INTERVAL = 300 # 5m
BASE_URL = "https://www.wienerlinien.at/ogd_realtime/trafficInfoList"
DATA_DIR = "data"

parser = argparse.ArgumentParser(description="Fetch traffic info from Wiener Linien API.")

parser.add_argument("--interval", type=int, default=INTERVAL, help="Interval in seconds between API calls.")
parser.add_argument("--debug", action="store_true", help="Enable debug mode.")

def log(message, level="INFO", debug=False):
    LOG_FILE = "app.log"
    ts = int(time.time())
    dt = datetime.datetime.fromtimestamp(ts, tz=timezone.utc).strftime('%Y-%m-%dT%H-%M-%SZ')
    if debug:
        print(f"[{dt}] {level}: {message}")
    with open(LOG_FILE, "a") as log_file:
        log_file.write(f"[{dt}] {level}: {message}\n")

def main():
    args = parser.parse_args()
    os.makedirs(DATA_DIR, exist_ok=True)
    params = {"name": "aufzugsinfo"}

    try:
        log("Starting main loop. Press Ctrl+C to stop.", debug=args.debug)
        while True:
            ts = int(time.time())
            dt = datetime.datetime.fromtimestamp(ts, tz=timezone.utc).strftime('%Y-%m-%dT%H-%M-%SZ')

            try: 
                r = requests.get(BASE_URL, params=params, timeout=100)
                if r.status_code != 200:
                    log(f"Request failed with status code: {r.status_code}", "ERROR", debug=args.debug)
                    time.sleep(args.interval)  # Wait before retrying
                    continue  # Skip to the next iteration of the loop


                # save to a temp file first to avoid malwritten files.
                with open(f"{DATA_DIR}/tmp.json", "w") as f:
                    f.write(r.text)

                if args.debug:
                    log(f"Fetched data at {dt}: {r.text[:100]}...", "DEBUG", debug=args.debug)  # Print first 100 chars for brevity
                else:
                    # rename file from tmp.json if succesfully written.
                    os.replace(f"{DATA_DIR}/tmp.json", f"{DATA_DIR}/{dt}.json")
                
            except requests.exceptions.RequestException as e:
                log(f"Request failed: {e}", "ERROR", debug=args.debug)
            except IOError as e:
                log(f"File write failed: {e}", "ERROR", debug=args.debug)

            # Consider implementing a backoff strategy here if the request fails, to avoid hammering the API; for example an exponential delay.

            time.sleep(args.interval)
    except KeyboardInterrupt:
        log("Interrupted by user", "INFO", debug=args.debug)


if __name__ == "__main__":
    main()
