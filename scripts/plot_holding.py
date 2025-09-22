"""Script to visualize the bitcoin treasury holdings"""

import pandas as pd
from environ.constants import DATA_PATH
import matplotlib.pyplot as plt
import json
from environ.constants import DATA_PATH
import numpy as np
import warnings
import seaborn as sns
import statsmodels.api as sm

warnings.filterwarnings("ignore")

lst = pd.read_csv(DATA_PATH / "bitcoin_treasury_list.csv")

EVENT_WINDOW = 3

df = []

for idx, row in lst.iterrows():

    if (row["idx"] == 440) | (row["idx"] == 586):
        continue

    with open(f"{DATA_PATH}/treasury/{row['idx']}.json", "r", encoding="utf-8") as f:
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
    introduction = df_btc_balances["date"].min()

    # get stock prices
    stock_price = data["stockPrices"]
    df_stock_price = {
        "date": [_[0] for _ in stock_price],
        "stock_prices": [_[1] for _ in stock_price],
    }
    df_stock_price = pd.DataFrame(df_stock_price)
    df_stock_price["date"] = pd.to_datetime(df_stock_price["date"], unit="ms")
    df_stock_price.sort_values("date", ascending=True, inplace=True)
    df_stock_price["ret"] = df_stock_price["stock_prices"].pct_change()
    # remove inf
    df_stock_price["ret"].replace([np.inf, -np.inf], np.nan, inplace=True)
    df_stock_price["ret"].fillna(0, inplace=True)
    df_stock_price = df_stock_price.loc[df_stock_price["ret"] != 0]

    # get event ret
    df_event = df_stock_price.loc[
        df_stock_price["date"].between(
            introduction - pd.Timedelta(days=EVENT_WINDOW),
            introduction + pd.Timedelta(days=EVENT_WINDOW),
        )
    ]

    # get btc prices
    btc_price = data["btcPrices"]
    df_btc_price = {
        "date": [_[0] for _ in btc_price],
        "btc_prices": [_[1] for _ in btc_price],
    }
    df_btc_price = pd.DataFrame(df_btc_price)
    df_btc_price["date"] = pd.to_datetime(df_btc_price["date"], unit="ms")
    df_btc_price.sort_values("date", ascending=True, inplace=True)

    df_event = df_event.merge(df_btc_price, on="date", how="left")

    # give a index from - event window to + event window
    df_event["event_index"] = df_event["date"].apply(lambda x: (x - introduction).days)
    df_event["name"] = row["name"]
    df_event["idx"] = row["idx"]
    df.append(df_event)

df = pd.concat(df, axis=0)

first_intro = df.loc[df["idx"] == 1, "date"].values[0]
df["delta"] = df["date"] - first_intro
df["cum_ret"] = df.groupby("name")["ret"].transform(lambda x: (1 + x).cumprod() - 1)
df["log_ret"] = np.log1p(df["cum_ret"])
# df["btc_prices"] = np.log(df["btc_prices"])
df = df.loc[df["event_index"] == 0]


# plot the scatter and regression line
plt.figure(figsize=(12, 6))
sns.scatterplot(x=df["btc_prices"], y=df["cum_ret"], alpha=0.5)
sns.regplot(x=df["btc_prices"], y=df["cum_ret"], scatter=False, color="blue", ci=99)
plt.axhline(y=0, color="red", linestyle="--", label="Zero Return")
plt.title("Return Scatter Plot with Regression Line")
plt.xlabel("BTC Prices")
plt.ylabel("Cumulative Return")
plt.legend()
plt.grid()
plt.show()

# Run the regression
X = df["btc_prices"]
y = df["cum_ret"]
X = sm.add_constant(X)
model = sm.OLS(y, X).fit()
print(model.summary())

# # plot the average return
# df_avg = df.groupby("event_index")["ret"].mean().reset_index()

# plt.figure(figsize=(12, 6))
# plt.plot(df_avg["event_index"], df_avg["ret"], label="Average Return", color="blue")
# plt.axvline(x=0, color="red", linestyle="--", label="Event Date")
# plt.title("Average Return Around Event Date")
# plt.xlabel("Event Index (Days)")
# plt.ylabel("Average Return")
# plt.legend()
# plt.grid()
# plt.show()
