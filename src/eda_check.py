import pandas as pd

df = pd.read_csv("data/raw/katalog_gempa.csv")

print("shape:", df.shape)
print("\ndtypes:\n", df.dtypes)
print("\nmissing values:\n", df.isna().sum())

df["tgl"] = pd.to_datetime(df["tgl"], format="%Y/%m/%d", errors="coerce")
print("\ndate range:", df["tgl"].min(), "to", df["tgl"].max())

print("\nmag describe:\n", df["mag"].describe())
print("\ndepth describe:\n", df["depth"].describe())

print("\nmag value counts (rounded):\n", df["mag"].round().value_counts().sort_index())

print("\ndepth quantiles:\n", df["depth"].quantile([0, .1, .25, .5, .75, .9, .95, .99, 1]))

print("\nrows with mag missing or 0:", ((df["mag"].isna()) | (df["mag"] <= 0)).sum())
print("rows with depth missing or negative:", ((df["depth"].isna()) | (df["depth"] < 0)).sum())

print("\ntop 15 remark (region) values:\n", df["remark"].value_counts().head(15))
