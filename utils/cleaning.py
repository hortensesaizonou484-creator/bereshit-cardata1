"""Cleaning functions for the two sources (same logic as the Colab notebooks)."""
import re
import pandas as pd

VALID_TRANSMISSION = {"Manuelle", "Automatique"}
VALID_FUEL = {"Diesel", "Essence", "Hybrides", "Hybrides rechargeables", "Electrique", "Électrique"}
YEAR_MIN, YEAR_MAX = 1980, 2027


# ---------------------------------------------------------------- helpers
def _to_number(series: pd.Series) -> pd.Series:
    """'4 500 000 F CFA' / '180000 km' -> 4500000 / 180000."""
    s = series.astype(str).str.replace(r"[^\d]", "", regex=True)
    return pd.to_numeric(s.replace("", pd.NA), errors="coerce")


def _impute(df: pd.DataFrame, num_cols, cat_cols=()):
    for c in num_cols:
        df[c] = df[c].fillna(df[c].median())
        df[c] = df[c].round().astype("Int64")
    for c in cat_cols:
        if df[c].notna().any():
            df[c] = df[c].fillna(df[c].mode()[0])
    return df


# ---------------------------------------------------- raw Web Scraper CSV
def from_webscraper_source1(raw: pd.DataFrame) -> pd.DataFrame:
    """Convert the raw Web Scraper export (Dakar-Auto) to the notebook format."""
    df = raw.copy()
    parts = df["brand_model_years"].astype(str).str.split()
    out = pd.DataFrame({
        "brand": parts.str[0],
        "model": parts.apply(lambda p: " ".join(p[1:-1]) if len(p) > 2 else None),
        "year": parts.str[-1],
        "condition": df["condition"],
        "price": df["price"],
        "mileage": df["mileage"],
        "transmission": df["transmission"],
        "fuel_type": df["Fuel_type"],
        "owner": df["Owner_Seller"],
        "img_url": df["image_url"],
        "vehi_categ": df["Vehicule_category"],
    })
    return out


def from_webscraper_source2(raw: pd.DataFrame) -> pd.DataFrame:
    parts = raw["years_brand_model"].astype(str).str.split()
    return pd.DataFrame({
        "brand": parts.str[1],
        "model": parts.apply(lambda p: " ".join(p[2:]) if len(p) > 2 else None),
        "year": parts.str[0],
        "price": raw["price"],
        "mileage": raw["mileage"],
        "gearbox_type": raw["Gearbox_type"],
        "region": raw["Region_of_sale"],
    })


# ------------------------------------------------------------ cleaning
def clean_source1(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # rows where the site skipped the mileage: values are shifted one column left
    shifted = df["mileage"].astype(str).isin(VALID_TRANSMISSION)
    df.loc[shifted, ["fuel_type", "transmission", "mileage"]] = (
        df.loc[shifted, ["transmission", "mileage"]].assign(m=None).to_numpy()
    )

    df["owner"] = df["owner"].astype(str).str.replace(r"^\s*Par\s+", "", regex=True).str.strip()
    df["vehi_categ"] = (
        df["vehi_categ"].astype(str).str.split(r"\\t|\t", regex=True).str[0].str.strip()
    )
    df["brand"] = df["brand"].astype(str).str.strip().str.title()
    df["model"] = df["model"].astype(str).str.strip()

    for col in ["year", "price", "mileage"]:
        df[col] = _to_number(df[col])

    # sanity rules -> NaN (then imputed)
    df.loc[~df["year"].between(YEAR_MIN, YEAR_MAX), "year"] = pd.NA
    df.loc[~df["price"].between(100_000, 300_000_000), "price"] = pd.NA
    df.loc[~df["mileage"].between(100, 1_000_000), "mileage"] = pd.NA
    df.loc[~df["transmission"].isin(VALID_TRANSMISSION), "transmission"] = pd.NA
    df.loc[~df["fuel_type"].isin(VALID_FUEL), "fuel_type"] = pd.NA

    df = df.replace({"None": pd.NA, "nan": pd.NA, "": pd.NA})
    df = df.drop_duplicates().reset_index(drop=True)
    df = df.dropna(subset=["brand"])
    df = _impute(df, ["year", "price", "mileage"], ["transmission", "fuel_type", "condition"])
    return df.reset_index(drop=True)


def clean_source2(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for col in ["year", "price", "mileage"]:
        df[col] = _to_number(df[col])
    df.loc[~df["year"].between(YEAR_MIN, YEAR_MAX), "year"] = pd.NA
    df.loc[~df["price"].between(100_000, 300_000_000), "price"] = pd.NA
    df.loc[~df["mileage"].between(100, 1_000_000), "mileage"] = pd.NA
    df["brand"] = df["brand"].astype(str).str.strip()
    df["model"] = df["model"].astype(str).str.strip()
    df = df.replace({"None": pd.NA, "nan": pd.NA, "": pd.NA})
    df = df.drop_duplicates().reset_index(drop=True)
    df = df.dropna(subset=["brand"])
    df = _impute(df, ["year", "price", "mileage"], ["gearbox_type", "region"])
    return df.reset_index(drop=True)
