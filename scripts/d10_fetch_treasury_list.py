"""Script to fetch the bitcoin treasury list"""

import pandas as pd
import requests
from bs4 import BeautifulSoup
from environ.constants import DATA_PATH, HEADERS

url = "https://bitcointreasuries.net/"

response = requests.get(url, headers=HEADERS, timeout=10)
soup = BeautifulSoup(response.content, "html.parser")

df = []
for idx, item in enumerate(
    soup.find_all(
        "tr",
        {
            "data-slot": "table-row",
            "class": "hover:bg-muted/50 data-[state=selected]:bg-muted transition-colors divide-x",
        },
    )
):
    if idx == 0:
        continue
    columns = item.find_all("td")
    data = {
        "id": columns[0].text.strip(),
        "nation": columns[1].find("a")["href"].split("/")[-1],
        "name": columns[2].find("a").text.strip(),
        "ticker": columns[2].find("span").text.strip(),
    }
    df.append(data)

df = pd.DataFrame(df)
df.to_csv(DATA_PATH / "bitcoin_treasury_list.csv", index=False)
