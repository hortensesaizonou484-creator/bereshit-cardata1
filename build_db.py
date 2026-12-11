"""Build cars.db from the two raw Web Scraper CSV files (run once: python build_db.py)."""
import pandas as pd
from utils import cleaning, database

a = pd.read_csv("data/dakar_auto_raw.csv", encoding="utf-8-sig")
g = pd.read_csv("data/gaaraas_raw.csv", encoding="utf-8-sig")
c1 = cleaning.clean_source1(cleaning.from_webscraper_source1(a))
c2 = cleaning.clean_source2(cleaning.from_webscraper_source2(g))
print("source 1:", len(a), "raw ->", len(c1), "clean")
print("source 2:", len(g), "raw ->", len(c2), "clean")
database.save(c1, 1, replace=True)
database.save(c2, 2, replace=True)
