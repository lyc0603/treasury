"""Script to get the panel of company bitcoin holdings"""

import json
import numpy as np
import pandas as pd
from environ.constants import DATA_PATH, PROCESSED_DATA_PATH

lst = pd.read_csv(DATA_PATH / "d10_bitcoin_treasury_list.csv")

df = []

for idx, row in lst.iterrows():

    if (row["idx"] == 440) | (row["idx"] == 586):
        continue

    with open(
        f"{DATA_PATH}/d20_treasury/{row['idx']}.json", "r", encoding="utf-8"
    ) as f:
        data = json.load(f)

    # get btc balances
    btc_balances = data["btcBalances"]
    df_btc_balances = {
        "date": [_[0] for _ in btc_balances],
        "btc_balances": [_[1] for _ in btc_balances],
    }
    df_btc_balances = pd.DataFrame(df_btc_balances)
    df_btc_balances["date"] = pd.to_datetime(df_btc_balances["date"], unit="ms")
    df_btc_balances.sort_values("date", ascending=True, inplace=True)
    df_btc_balances["idx"] = row["idx"]
    df_btc_balances["name"] = row["name"]
    df_btc_balances["ticker"] = row["ticker"]
    df_btc_balances["nation"] = row["nation"]
    df_btc_balances["introduction"] = (
        df_btc_balances.loc[
            (df_btc_balances["name"] == row["name"])
            & (df_btc_balances["btc_balances"] != 0),
            "date",
        ].min()
        if not df_btc_balances.loc[
            (df_btc_balances["name"] == row["name"])
            & (df_btc_balances["btc_balances"] != 0),
            "date",
        ].empty
        else np.nan
    )
    df.append(df_btc_balances)

df = pd.concat(df, axis=0)
df.dropna(inplace=True)
df.to_csv(PROCESSED_DATA_PATH / "d30_treasury_date.csv", index=False)
