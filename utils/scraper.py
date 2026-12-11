"""Selenium scrapers (Selenium only, no BeautifulSoup) for the two sources."""
import os
import shutil
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait

URL_1 = "https://dakar-auto.com/senegal/voitures-4?&page={}"
URL_2 = "https://www.gaaraas.com/fr/users/dakar-auto?page={}"


def get_driver():
    """Headless Chrome that works locally and on Streamlit Cloud (chromium package)."""
    opts = Options()
    for arg in ["--headless=new", "--no-sandbox", "--disable-dev-shm-usage",
                "--disable-gpu", "--window-size=1366,900"]:
        opts.add_argument(arg)
    opts.page_load_strategy = "eager"
    chromium = shutil.which("chromium") or shutil.which("chromium-browser")
    if chromium:
        opts.binary_location = chromium
    driver_path = shutil.which("chromedriver") or (
        "/usr/bin/chromedriver" if os.path.exists("/usr/bin/chromedriver") else None)
    service = Service(driver_path) if driver_path else Service()
    return webdriver.Chrome(service=service, options=opts)


def _safe(fn, default=None):
    try:
        return fn()
    except Exception:
        return default


def _wait(driver, selector, timeout=12):
    try:
        WebDriverWait(driver, timeout).until(
            lambda d: len(d.find_elements(By.CSS_SELECTOR, selector)) > 0)
    except Exception:
        pass


# ---------------------------------------------------------------- source 1
def scrape_source1(first_page=1, n_pages=3, progress=None):
    """Dakar-Auto: returns a raw DataFrame (not cleaned)."""
    driver = get_driver()
    rows = []
    try:
        for i, page in enumerate(range(first_page, first_page + n_pages), start=1):
            driver.get(URL_1.format(page))
            _wait(driver, "[class='listing-card']")
            containers = driver.find_elements(By.CSS_SELECTOR, "[class='listing-card']")
            for c in containers:
                title = _safe(lambda: c.find_element(By.CSS_SELECTOR, "a").get_attribute("title").split())
                attrs = _safe(lambda: c.find_element(
                    By.CSS_SELECTOR, "[class='listing-card__attribute-list list-inline mb-0']").text.split())
                condition = _safe(lambda: c.find_element(
                    By.CLASS_NAME, "badge.badge-pill.badge-primary.ml-2").text)
                rows.append({
                    "brand": _safe(lambda: title[0]),
                    "model": _safe(lambda: " ".join(title[1:-1])),
                    "year": _safe(lambda: title[-1]),
                    "condition": condition,
                    "price": _safe(lambda: c.find_element(By.CSS_SELECTOR, "h3").text
                                   .replace("\u202f", "").replace(" F CFA", "")),
                    "mileage": _safe(lambda: attrs[2]),
                    "transmission": _safe(lambda: attrs[4]),
                    "fuel_type": _safe(lambda: attrs[-1]),
                    "owner": _safe(lambda: c.find_element(By.CSS_SELECTOR, "[class='time-author m-0']").text
                                   .replace("Par ", "")),
                    "img_url": _safe(lambda: c.find_element(By.TAG_NAME, "img").get_attribute("src")),
                    "vehi_categ": _safe(lambda: c.find_element(
                        By.CLASS_NAME, "listing-card__header__category.font-weight-lighter.mb-1"
                    ).text.replace(condition or "", "").strip()),
                })
            if progress:
                progress(i / n_pages, f"Page {page} scraped — {len(rows)} listings so far")
    finally:
        driver.quit()
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- source 2
def scrape_source2(first_page=1, n_pages=3, progress=None):
    """Gaaraas: returns a raw DataFrame (not cleaned)."""
    driver = get_driver()
    rows = []
    try:
        for i, page in enumerate(range(first_page, first_page + n_pages), start=1):
            driver.get(URL_2.format(page))
            _wait(driver, "a.common-ad-card")
            containers = driver.find_elements(By.CSS_SELECTOR, "a.common-ad-card")
            for c in containers:
                title = _safe(lambda: c.find_element(By.CSS_SELECTOR, "h4").get_attribute("title").split())
                rows.append({
                    "brand": _safe(lambda: title[1]),
                    "model": _safe(lambda: " ".join(title[2:])),
                    "year": _safe(lambda: title[0]),
                    "price": _safe(lambda: c.find_element(By.CSS_SELECTOR, "span.price").text.replace(" ", "")),
                    "mileage": _safe(lambda: c.find_elements(By.CSS_SELECTOR, "div.value")[1].text
                                     .strip("KM").replace(" ", "")),
                    "gearbox_type": _safe(lambda: c.find_element(By.CSS_SELECTOR, "div.transmission").text),
                    "region": _safe(lambda: c.find_element(By.CSS_SELECTOR, "div.location").text),
                })
            if progress:
                progress(i / n_pages, f"Page {page} scraped — {len(rows)} listings so far")
    finally:
        driver.quit()
    return pd.DataFrame(rows)
