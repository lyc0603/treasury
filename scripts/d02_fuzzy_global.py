"""Fuzzy matching between treasury list and company name dataset."""

import pandas as pd
from environ.constants import DATA_PATH, PROCESSED_DATA_PATH
from environ.utils import clean_name, match_top
import jellyfish

# Easy to fuzzy match but wrong match
SPECIAL_CASE = ["Next Technology Holding Inc."]


# Load the treasury list
dft = pd.read_csv(DATA_PATH / "d10_bitcoin_treasury_list.csv", keep_default_na=False)
dft["namec"] = dft["name"].apply(clean_name)
dft_global = dft.loc[~dft["nation"].isin(["united-states"])].copy()
dft_global = dft_global.loc[~dft_global["name"].isin(SPECIAL_CASE)].copy()

# Load the Compustat North America dataset
df = pd.read_sas(
    f"{DATA_PATH}/d_global/g_fundq.sas7bdat", format="sas7bdat", encoding="latin1"
)
df = (
    df[
        [
            "conm",
            "gvkey",
        ]
    ]
    .drop_duplicates()
    .reset_index(drop=True)
)
df["namec"] = df["conm"].apply(clean_name)
cands = set(df["namec"])

# Company name fuzzy matching
dft_global["match"] = dft_global["namec"].apply(
    lambda x: match_top(x, cands, n=3, method="jaro_win")
)
dft_global["match1"], dft_global["match2"], dft_global["match3"] = zip(
    *list(dft_global["match"].values)
)
for i in range(3):
    i += 1
    dft_global[f"score{i}"], dft_global[f"m_namec{i}"] = zip(
        *list(dft_global[f"match{i}"].values)
    )

dft_global = dft_global.drop(columns=[x for x in dft_global.columns if "match" in x])
dft_global = dft_global.merge(
    df[
        [
            "namec",
            "conm",
            "gvkey",
        ]
    ],
    left_on="m_namec1",
    right_on="namec",
    how="left",
    suffixes=("", "_y"),
).drop(columns=["namec_y"])

dft_global = dft_global.loc[dft_global["score1"] == 1.0].copy()

# Remove duplication
dft_global["final_score"] = dft_global.apply(
    lambda x: -(
        jellyfish.levenshtein_distance(x["name"].lower(), x["conm"].lower())
        / max(len(x["name"]), len(x["conm"]))
        - 1
    ),
    axis=1,
)
dft_global = dft_global.sort_values(
    by=["final_score"], ascending=False
).drop_duplicates(subset=["name"], keep="first")

dft_global.loc[:, ["name", "idx", "conm", "gvkey"]].to_csv(
    PROCESSED_DATA_PATH / "d02_treasury_comp_global.csv", index=False
)
