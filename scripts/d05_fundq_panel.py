"""Script to merge the bitcoin adoption quarterly fundamental panel."""

import pandas as pd
import numpy as np

from environ.constants import DATA_PATH, PROCESSED_DATA_PATH

# Load the industrial companies list
ind_global = pd.read_sas(
    f"{DATA_PATH}/d_global/g_co_industry.sas7bdat", format="sas7bdat", encoding="latin1"
)
ind_na = pd.read_sas(
    f"{DATA_PATH}/d_na/co_industry.sas7bdat", format="sas7bdat", encoding="latin1"
)
ind_global["source"] = "Global"
ind_global["gvkey"] = ind_global["gvkey"].astype(int)
ind_na["source"] = "NA"
ind_na["gvkey"] = ind_na["gvkey"].astype(int)

REMOVE_NAME = [
    "MARA Holdings, Inc.",
    "Sphere 3D",
    "LM Funding America",
    "Galaxy Digital Holdings Ltd",
    "Canaan Inc.",
    "AgriFORCE Growing Systems Ltd.",
    "Trump Media & Technology Group Corp.",
    "Cipher Mining",
    "TeraWulf",
    "Riot Platforms, Inc.",
    "CleanSpark, Inc.",
    "Argo Blockchain PLC",
]

df_na = pd.read_csv(PROCESSED_DATA_PATH / "d03_treasury_fundq_na.csv")
df_na["source"] = "NA"
df_global = pd.read_csv(PROCESSED_DATA_PATH / "d03_treasury_fundq_global.csv")
df_global["source"] = "Global"
df = pd.concat([df_na, df_global], axis=0)
df.sort_values(by=["source"], ascending=False, inplace=True)  # Keep NA if duplicated
df.drop_duplicates(subset=["gvkey", "datafqtr"], keep="first", inplace=True)
df["year"] = df["fyearq"]

# Adoption companies list
adoption_companies = df.loc[
    df["btc"] == 1, ["name", "gvkey", "datafqtr", "source", "consol", "popsrc", "year"]
].copy()


for col in [
    "atq",  # Assets - Total
    "ltq",  # Liabilities - Total
]:
    df[col] = df[col].clip(lower=df[col].quantile(0.01), upper=df[col].quantile(0.99))

# Merge Global SIC
adoption_companies = adoption_companies.merge(
    ind_global.rename(columns={"sich": "sich_global"})[
        ["gvkey", "source", "consol", "popsrc", "year", "sich_global"]
    ],
    on=["gvkey", "source", "consol", "popsrc", "year"],
    how="left",
)

# Merge NA SIC
adoption_companies = adoption_companies.merge(
    ind_na.rename(columns={"sich": "sich_na"})[
        ["gvkey", "source", "consol", "popsrc", "year", "sich_na"]
    ],
    on=["gvkey", "source", "consol", "popsrc", "year"],
    how="left",
)

# Final SIC column: prefer NA, fall back to Global
adoption_companies["sich"] = adoption_companies["sich_na"].combine_first(
    adoption_companies["sich_global"]
)

remove_name = (
    adoption_companies.loc[
        adoption_companies["sich"].astype(str).str.startswith("7"), "name"
    ]
    .unique()
    .tolist()
)

df = df[~df["name"].isin(REMOVE_NAME)].copy()
# df = df[~df["name"].isin(remove_name)].copy()
df = df.loc[df["datafqtr"] >= "2024Q1"].copy()


# Calculate the Debt to Asset Ratio
df["debt_to_asset"] = df["ltq"] / df["atq"]


# convert the inf to nan
df.replace([np.inf, -np.inf], np.nan, inplace=True)
df.dropna(subset=["debt_to_asset", "datafqtr"], inplace=True)

# Winsorize the ratios at 1% and 99%
df["debt_to_asset"] = df["debt_to_asset"].clip(
    lower=df["debt_to_asset"].quantile(0.01), upper=df["debt_to_asset"].quantile(0.99)
)

df.to_csv(PROCESSED_DATA_PATH / "d05_treasury_fundq_panel.csv", index=False)
