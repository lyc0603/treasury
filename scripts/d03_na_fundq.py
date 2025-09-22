"""
Script to merge the treasury list with Compustat North America data.
"""

import pandas as pd
from environ.constants import DATA_PATH, PROCESSED_DATA_PATH

panel = []

# Load the Compustat North America dataset

df = pd.read_sas(
    f"{DATA_PATH}/d_na/fundq.sas7bdat", format="sas7bdat", encoding="latin1"
)

IDENTIFIERS = [
    # "tic",
    # "cusip",
    "conm",
    "gvkey",
    "fyr",
    "datafqtr",
    "fqtr",
    "fyearq",
    "indfmt",  # Industrial Format
    "datafmt",  # Data Format
    "popsrc",  # Population Source
    "consol",  # Consolidation
]

BANKRUPT = [
    # Debt to Asset Ratio
    "atq",  # Assets - Total
    "ltq",  # Liabilities - Total
    # Interest Coverage Ratio
    "oibdpq",  # Operating Income Before Depreciation - Quarterly (EBITDA)
    "xintq",  # Interest and Related Expense - Total
]


df = df[
    IDENTIFIERS
    + BANKRUPT  ## Fundamentals
    # + [
    #     "atq",  # Assets - Total
    #     "actq",  # Current Assets - Total
    #     "intanq",  # Intangible Assets - Total
    #     "ltq",  # Liabilities - Total
    #     "lctq",  # Current Liabilities - Total
    #     "cheq",  # Cash and Short Term Investments
    #     "oibdpq",  # Operating Income Before Depreciation - Quarterly (EBITDA)
    #     "capxy",  # Capital Expenditures
    #     "dd1q",  # Long-Term Debt Due in One Year
    #     "dlttq",  # Long-Term Debt - Total
    #     "dlcq",  # Debt in Current Liabilities
    #     "dvpq",  # Dividends - Preferred
    #     "niq",  # Net Income (Loss)
    #     "saleq",  # Sales/Turnover
    #     "oancfy",  # Operating Activities - Net Cash Flow
    #     "xintq",  # Interest and Related Expense - Total
    #     "req",  # Retained Earnings
    #     "cshoq",  # Common Shares Outstanding
    #     "prccq",  # Price Close - Quarterly
    # ]
].dropna()

df["gvkey"] = df["gvkey"].astype(int)

# Filter for industrial companies with standard data format, domestic population source, and consolidated data
df = df.loc[
    (df["indfmt"] == "INDL")
    & (df["datafmt"] == "STD")
    & (df["popsrc"] == "D")
    & (df["consol"] == "C")
].copy()
df.drop_duplicates(subset=["gvkey", "datafqtr"], inplace=True)

# Load the treasury list and treasury introduction date
dft = pd.read_csv(
    PROCESSED_DATA_PATH / "d01_treasury_comp_na.csv", keep_default_na=False
)
dftd = pd.read_csv(PROCESSED_DATA_PATH / "d30_treasury_date.csv", keep_default_na=False)
dftd = dftd.drop_duplicates(subset=["name", "introduction"])[["name", "introduction"]]
dft = dft.merge(dftd, on="name", how="left").dropna()
dft["introduction"] = pd.to_datetime(dft["introduction"])

# Merge the treasury list with Compustat data
df = df.merge(dft, on=["gvkey", "conm"], how="outer")
df["quarter_end"] = pd.PeriodIndex(df["datafqtr"], freq="Q").to_timestamp("Q")
df["intro_prev_q"] = df["introduction"] - pd.offsets.QuarterEnd(1)
df["btc"] = (df["quarter_end"] == df["intro_prev_q"]).astype(int)

# Remove the data for adopted companies after the adoption quarter
dft["intro_prev_q"] = dft["introduction"] - pd.offsets.QuarterEnd(1)
for idx, row in dft.iterrows():
    df = df.loc[
        ~((df["gvkey"] == row["gvkey"]) & (df["quarter_end"] > row["intro_prev_q"]))
    ]

df.to_csv(PROCESSED_DATA_PATH / "d03_treasury_fundq_na.csv", index=False)
