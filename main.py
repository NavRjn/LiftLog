"""
This is the main driver script that is always-on in the background.
For now, it is simply a loop that calls the API at a fixed interval and saves these as files.
In the future, potentially, consider replacing with proper queueing, jobs, and multiprocessing
"""

import requests
import time
import os

INTERVAL = 300 # 5m
BASE_URL = "https://www.wienerlinien.at/ogd_realtime/trafficInfoList"
DATA_DIR = "data"

os.makedirs(DATA_DIR, exist_ok=True)
params = {"name": "aufzugsinfo"}

try:
    print("Starting main loop. Press Ctrl+C to stop.")
    while True:
        ts = int(time.time())
        
        try: 
            r = requests.get(BASE_URL, params=params, timeout=100)
            with open(f"{DATA_DIR}/{ts}.json", "w") as f:
                        f.write(r.text)
                    # print(r.text)
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
        except IOError as e:
            print(f"File write failed: {e}")
        except OSError as e:
            print(f"OS error: {e}")

        # Consider implementing a backoff strategy here if the request fails, to avoid hammering the API; for example an exponential delay.

        time.sleep(INTERVAL)
except KeyboardInterrupt:
    print("Interrupted by user")