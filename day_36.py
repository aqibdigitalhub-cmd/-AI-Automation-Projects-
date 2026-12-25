import pandas as pd

print("Pandas is working!")

print("Pandas Version:", pd.__version__)

import pandas as pd

df = pd.read_csv("books_data.csv")

print("Books Data Successfully Loaded!")

print(df)
import pandas as pd

df = pd.read_csv("books_data.csv")

print("First 5 Books:")
print(df.head())
print("\nData Summary:")
print(df.describe())
# Convert Price into numeric values

df["Price"] = (
    df["Price"]
    .str.replace("£", "", regex=False)
    .astype(float)
)

print("\nNumeric Price Data:")
print(df.head())
df["Price Category"] = pd.cut(
    df["Price"],
    bins=[0, 25, 50, 100],
    labels=["Low", "Medium", "High"]
)

print("\nPrice Categories:")
print(df[["Book Title", "Price", "Price Category"]])

print("\nGrouped Price Analysis:")

result = df.groupby(
    "Price Category",
    observed=False
)["Price"].agg(["count", "mean", "sum"])

print(result)