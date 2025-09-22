"""Fuzzy matching between treasury list and company name dataset."""

import pandas as pd
from environ.constants import DATA_PATH, PROCESSED_DATA_PATH
from environ.utils import clean_name, match_top

# NON_PUBLIC_NA = [
#     # Private
#     "ABR Wealth Fund",
#     "XXI",
#     "Bitcoin Standard Treasury Company",
#     "ProCap BTC",
#     # No Ticker Until Recently September 2025
#     "BitMine",
#     # Rcently get ticker
#     "K Wave Media",
#     # OTC
#     "Coin Citadel",
#     # SOLANA Holding
#     "Classover Holdings Inc.",
# ]


NAME_TICKER_NA = {
    # Ticker change
    "AirNet Technology Inc": "YDKG",
    # Ticker different
    "DeFi Technologies": "DEFT",
    # Same company but otc
    "LQWD Technologies Corp.": "LQWDF",
    # Same company but otc
    "Belgravia Hartford Capital Inc.": "BLGVF",
    # Same company but otc
    "WonderFi": "WONDF",
    # Same company but otc
    "Goodfood Market Corp": "GDDFF",
}


# Load the treasury list
dft = pd.read_csv(DATA_PATH / "d10_bitcoin_treasury_list.csv", keep_default_na=False)
dft["namec"] = dft["name"].apply(clean_name)
dft_na = dft.loc[dft["nation"].isin(["united-states", "canada"])].copy()

for k, v in NAME_TICKER_NA.items():
    dft_na.loc[dft_na["name"] == k, "ticker"] = v

# Load the Compustat North America dataset
df = pd.read_sas(
    f"{DATA_PATH}/d_na/fundq.sas7bdat", format="sas7bdat", encoding="latin1"
)
df = df[["tic", "conm", "gvkey", "cusip"]].drop_duplicates().reset_index(drop=True)
df["namec"] = df["conm"].apply(clean_name)
cands = set(df["namec"])

# Company name fuzzy matching
dft_na["match"] = dft_na["namec"].apply(
    lambda x: match_top(x, cands, n=3, method="jaro_win")
)
dft_na["match1"], dft_na["match2"], dft_na["match3"] = zip(
    *list(dft_na["match"].values)
)
for i in range(3):
    i += 1
    dft_na[f"score{i}"], dft_na[f"m_namec{i}"] = zip(*list(dft_na[f"match{i}"].values))

dft_na = dft_na.drop(columns=[x for x in dft_na.columns if "match" in x])
dft_na = dft_na.merge(
    df[["namec", "conm", "tic", "gvkey", "cusip"]],
    left_on="m_namec1",
    right_on="namec",
    how="left",
    suffixes=("", "_y"),
).drop(columns=["namec_y"])

dft_na = dft_na.loc[
    (dft_na["ticker"] == dft_na["tic"]) | (dft_na["ticker"] == dft_na["tic"] + "."),
]

dft_na.loc[:, ["name", "idx", "conm", "gvkey"]].to_csv(
    PROCESSED_DATA_PATH / "d01_treasury_comp_na.csv", index=False
)
