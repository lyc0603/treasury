"""Script to fetch the bitcoin treasury data"""

import os
import pandas as pd
import requests
from environ.constants import DATA_PATH, HEADERS
from tqdm import tqdm
import json
import time

SAVE_PATH = f"{DATA_PATH}/treasury"
os.makedirs(SAVE_PATH, exist_ok=True)

lst = pd.read_csv(DATA_PATH / "bitcoin_treasury_list.csv")
for idx, row in tqdm(lst.iterrows(), total=lst.shape[0]):
    index = row["idx"]
    response = requests.get(
        f"https://bitcointreasuries.net/api/web/entities/{index}/timeseries?t=0",
        headers=HEADERS,
        timeout=10,
    )

    with open(f"{SAVE_PATH}/{index}.json", "w", encoding="utf-8") as f:
        json.dump(response.json(), f, indent=4)

    time.sleep(3)
