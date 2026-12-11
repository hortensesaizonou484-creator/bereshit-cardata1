# 🚗 BERESHIT CarData

Streamlit app to scrape (Selenium), clean, store (SQLite) and visualize used-car listings in Senegal.
Sources: **Dakar-Auto** and **Gaaraas**.

## Pages
- **Home** – presentation and shortcuts
- **Scrape data** – live Selenium scraping over several pages, automatic cleaning, save to the database
- **Raw data** – download the uncleaned Web Scraper CSV files
- **Dashboard** – interactive dashboard on the cleaned data (database `cars.db`)
- **Evaluation** – Kobo and Google Forms

## Structure
```
app.py                 # Streamlit app
utils/scraper.py       # Selenium scrapers (Selenium only)
utils/cleaning.py      # cleaning functions
utils/database.py      # SQLite (tables source_1_table, source_2_table)
build_db.py            # rebuilds cars.db from data/*.csv
data/                  # raw Web Scraper exports
cars.db                # pre-filled database
packages.txt           # chromium + driver for Streamlit Cloud
```

## Run locally
```
pip install -r requirements.txt
streamlit run app.py
```
Deploy: push to GitHub, then Streamlit Community Cloud → main file `app.py` (`packages.txt` installs Chromium).
