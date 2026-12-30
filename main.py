"""
This is the main driver script that is always-on in the background.
For now, it is simply a loop that calls the API at a fixed interval and saves these as files.
In the future, potentially, consider replacing with proper queueing, jobs, and multiprocessing
"""

import requests
import time
import os

INTERVAL = 5 #s
BASE_URL = "https://www.wienerlinien.at/ogd_realtime/trafficInfoList"
DATA_DIR = "data"

os.makedirs(DATA_DIR, exist_ok=True)
params = {"name": "aufzugsinfo"}

try:
    while True:
        ts = time.time()
        r = requests.get(BASE_URL, params=params, timeout=100)
        with open(f"{DATA_DIR}/{ts}.json", "w") as f:
            f.write(r.text)
        # print(r.text)
        time.sleep(INTERVAL)
except KeyboardInterrupt:
    print("Interrupted by user")