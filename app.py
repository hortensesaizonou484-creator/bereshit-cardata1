import io
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import cleaning, database, scraper

# ------------------------------------------------------------------ config
BROWN, ORANGE, CREAM = "#7C2D12", "#F97316", "#FFF7ED"
PALETTE = [ORANGE, BROWN, "#FB923C", "#C2410C", "#FDBA74", "#9A3412", "#FED7AA", "#431407"]
KOBO_URL = "https://ee.kobotoolbox.org/x/JqzUNYOX"
GOOGLE_URL = ("https://docs.google.com/forms/d/e/1FAIpQLSfDJ_xh7Pp2R8wzeHaOCoIxSksuSOCUQ7PR3xHbHegOsWYM0g/viewform")
RAW_FILES = {
    "Dakar-Auto": ("data/dakar_auto_raw.csv", "dakar_auto_raw_webscraper.csv"),
    "Gaaraas": ("data/gaaraas_raw.csv", "gaaraas_raw_webscraper.csv"),
}
MENU = ["🏠  Home", "🚀  Scrape data", "📥  Raw data", "📊  Dashboard", "📝  Evaluation"]

st.set_page_config(page_title="BERESHIT CarData", page_icon="🚗", layout="wide",
                   initial_sidebar_state="expanded")

# --------------------------------------------------------------------- CSS
st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;800&display=swap');
html, body, [class*="css"], .stMarkdown, button, input {{ font-family:'Plus Jakarta Sans',sans-serif; }}
.stApp {{ background:{CREAM}; }}
#MainMenu, footer {{ visibility:hidden; }}
.block-container {{ padding-top:2rem; animation:fadeUp .7s ease both; max-width:1250px; }}
@keyframes fadeUp {{ from {{opacity:0; transform:translateY(18px);}} to {{opacity:1; transform:none;}} }}
@keyframes floaty {{ 0%,100% {{transform:translateY(0) rotate(-2deg);}} 50% {{transform:translateY(-14px) rotate(2deg);}} }}
@keyframes drive {{ from {{transform:translateX(-120px);}} to {{transform:translateX(120%);}} }}
@keyframes shine {{ to {{background-position:200% center;}} }}

/* sidebar = brown menu */
[data-testid="stSidebar"] {{ background:linear-gradient(180deg,{BROWN} 0%,#5A1F0B 100%); }}
[data-testid="stSidebar"] * {{ color:{CREAM} !important; }}
[data-testid="stSidebar"] div[role="radiogroup"] {{ gap:.35rem; }}
[data-testid="stSidebar"] div[role="radiogroup"] label {{
    background:rgba(255,247,237,.06); padding:.75rem 1rem; border-radius:14px; width:100%;
    border:1px solid transparent; transition:all .25s ease; cursor:pointer; }}
[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
    background:rgba(249,115,22,.35); transform:translateX(6px); }}
[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
    background:{ORANGE}; box-shadow:0 6px 18px rgba(249,115,22,.45); font-weight:800; }}
[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {{ display:none; }}
.brand-box {{ text-align:center; padding:.6rem 0 1.2rem; }}
.brand-box h2 {{ margin:0; font-weight:800; letter-spacing:.5px; font-size:1.55rem; }}
.brand-box h2 span {{ color:{ORANGE} !important; }}
.brand-box p {{ margin:.2rem 0 0; opacity:.75; font-size:.85rem; }}

/* hero */
.hero {{ position:relative; overflow:hidden; border-radius:28px; padding:3rem 3rem 3.4rem;
    background:linear-gradient(120deg,{BROWN} 0%,#B45309 55%,{ORANGE} 100%);
    color:{CREAM}; box-shadow:0 18px 40px rgba(124,45,18,.35); }}
.hero h1 {{ font-size:3rem; font-weight:800; margin:0; line-height:1.1; }}
.hero h1 span {{ background:linear-gradient(90deg,#fff,#FED7AA,#fff); background-size:200% auto;
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; animation:shine 4s linear infinite; }}
.hero p {{ font-size:1.15rem; max-width:620px; opacity:.92; margin-top:.8rem; }}
.hero .car {{ position:absolute; right:3rem; top:1.2rem; font-size:7rem; animation:floaty 4s ease-in-out infinite; }}
.hero .road {{ position:absolute; left:0; bottom:0; width:100%; height:6px; background:rgba(255,247,237,.25); overflow:hidden; }}
.hero .road::after {{ content:"🚙"; position:absolute; bottom:-4px; font-size:1.3rem; animation:drive 7s linear infinite; }}
.pill {{ display:inline-block; background:rgba(255,247,237,.18); border:1px solid rgba(255,247,237,.35);
    padding:.3rem .9rem; border-radius:99px; margin:.8rem .4rem 0 0; font-size:.85rem; font-weight:600; }}

/* cards */
.card {{ background:#fff; border-radius:22px; padding:1.5rem; border:1px solid #FED7AA;
    box-shadow:0 4px 14px rgba(124,45,18,.08); transition:all .3s ease; height:100%; }}
.card:hover {{ transform:translateY(-8px); box-shadow:0 16px 30px rgba(249,115,22,.28); border-color:{ORANGE}; }}
.card .ico {{ font-size:2.2rem; }}
.card h4 {{ color:{BROWN}; margin:.5rem 0 .3rem; font-weight:800; }}
.card p {{ color:#7c5a48; margin:0; font-size:.93rem; }}
h1, h2, h3 {{ color:{BROWN}; font-weight:800; }}
.page-title {{ font-size:2.1rem; font-weight:800; color:{BROWN}; margin-bottom:.2rem; }}
.page-sub {{ color:#9a6a52; margin-bottom:1.4rem; }}

/* metrics + buttons + tabs */
[data-testid="stMetric"] {{ background:#fff; border:1px solid #FED7AA; border-left:6px solid {ORANGE};
    padding:1rem 1.2rem; border-radius:16px; transition:all .25s; overflow:hidden; }}
[data-testid="stMetric"]:hover {{ transform:translateY(-4px); box-shadow:0 10px 22px rgba(249,115,22,.25); }}
[data-testid="stMetricValue"] {{ color:{BROWN}; font-weight:800; font-size:clamp(1.15rem,1.9vw,1.6rem); }}
[data-testid="stMetricValue"] > div {{ white-space:normal !important; overflow:visible !important; text-overflow:clip !important; }}
.stButton>button, .stDownloadButton>button, .stLinkButton>a {{
    background:linear-gradient(90deg,{ORANGE},#EA580C) !important; color:#fff !important; border:none !important;
    border-radius:14px !important; padding:.6rem 1.4rem !important; font-weight:700 !important; transition:all .25s !important; }}
.stButton>button:hover, .stDownloadButton>button:hover, .stLinkButton>a:hover {{
    transform:translateY(-3px) scale(1.02); box-shadow:0 10px 22px rgba(234,88,12,.4) !important; }}
.stTabs [data-baseweb="tab-list"] {{ gap:.5rem; }}
.stTabs [data-baseweb="tab"] {{ background:#fff; border-radius:12px 12px 0 0; padding:.6rem 1.4rem; font-weight:700; }}
.stTabs [aria-selected="true"] {{ background:{BROWN} !important; color:#fff !important; }}
.stTabs [aria-selected="true"] p {{ color:#fff !important; }}
.car-card {{ background:#fff; border-radius:18px; overflow:hidden; border:1px solid #FED7AA; transition:all .3s; margin-bottom:1rem; }}
.car-card:hover {{ transform:translateY(-6px); box-shadow:0 14px 26px rgba(124,45,18,.25); }}
.car-card img {{ width:100%; height:150px; object-fit:cover; }}
.car-card .body {{ padding:.7rem .9rem; }}
.car-card .t {{ font-weight:800; color:{BROWN}; }}
.car-card .p {{ color:{ORANGE}; font-weight:800; font-size:1.05rem; }}
.car-card .m {{ color:#8a6a58; font-size:.8rem; }}
</style>
""", unsafe_allow_html=True)


# ----------------------------------------------------------------- helpers
def fmt_money(x):
    return f"{x:,.0f}".replace(",", " ") + " FCFA"


def fmt_num(x):
    return f"{x:,.0f}".replace(",", " ")


def title(text, sub=""):
    st.markdown(f'<div class="page-title">{text}</div><div class="page-sub">{sub}</div>',
                unsafe_allow_html=True)


def style_fig(fig, height=380):
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Plus Jakarta Sans", color=BROWN), colorway=PALETTE,
                      margin=dict(l=10, r=10, t=50, b=10), title_font=dict(size=17, color=BROWN))
    fig.update_xaxes(gridcolor="#FFEDD5")
    fig.update_yaxes(gridcolor="#FFEDD5")
    return fig


def go_to(page):
    st.session_state["nav"] = page


@st.cache_data(show_spinner=False)
def load_db(source, version):
    return database.load(source)


@st.cache_data(show_spinner=False)
def load_raw(path):
    return pd.read_csv(path, encoding="utf-8-sig")


@st.cache_data(show_spinner=False)
def raw_bytes(path):
    with open(path, "rb") as f:
        return f.read()


def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8-sig")


# ----------------------------------------------------------------- sidebar
with st.sidebar:
    st.markdown('<div class="brand-box"><h2>🚗 BERESHIT <span>CarData</span></h2>'
                '<p>Cars for sale in Senegal</p></div>', unsafe_allow_html=True)
    if "nav" not in st.session_state:
        st.session_state["nav"] = MENU[0]
    page = st.radio("Menu", MENU, key="nav", label_visibility="collapsed")
    st.markdown("---")
    st.caption("Sources: Dakar-Auto · Gaaraas")
    st.caption("Selenium · Web Scraper · SQLite · Streamlit")


# -------------------------------------------------------------------- HOME
def page_home():
    st.markdown("""
    <div class="hero">
      <div class="car">🚗</div>
      <h1>BERESHIT <span>CarData</span></h1>
      <p>Scrape, clean and explore the Senegalese used-car market —
         from the listing page to the dashboard, in a few clicks.</p>
      <span class="pill">🕷️ Live scraping</span><span class="pill">🧹 Clean data</span>
      <span class="pill">📊 Interactive dashboard</span><span class="pill">🗄️ SQL database</span>
      <div class="road"></div>
    </div>""", unsafe_allow_html=True)
    st.write("")
    st.markdown("### What do you want to do?")
    cards = [
        ("🚀", "Scrape data", "Choose a source and a number of pages, then watch Selenium collect and clean the listings live.", MENU[1]),
        ("📥", "Raw data", "Download the uncleaned files collected with the Web Scraper extension.", MENU[2]),
        ("📊", "Dashboard", "Filter brands, prices and years, and explore the cleaned data with interactive charts.", MENU[3]),
        ("📝", "Evaluation", "Give your feedback on the app with the Kobo or Google form.", MENU[4]),
    ]
    cols = st.columns(4)
    for col, (ico, name, desc, target) in zip(cols, cards):
        with col:
            st.markdown(f'<div class="card"><div class="ico">{ico}</div><h4>{name}</h4><p>{desc}</p></div>',
                        unsafe_allow_html=True)
            st.button(f"Open {name} →", key=f"go_{name}", on_click=go_to, args=(target,),
                      width="stretch")
    st.write("")
    st.markdown("### How it works")
    c1, c2, c3, c4 = st.columns(4)
    for c, (n, t, d) in zip([c1, c2, c3, c4], [
        ("1", "Scrape", "Selenium opens the pages and reads every listing card."),
        ("2", "Clean", "Types, duplicates, missing values and outliers are handled."),
        ("3", "Store", "Cleaned rows are saved in a SQLite database, one table per source."),
        ("4", "Explore", "The dashboard reads the database and updates instantly.")]):
        c.markdown(f'<div class="card"><div class="ico" style="color:{ORANGE};font-weight:800">{n}</div>'
                   f'<h4>{t}</h4><p>{d}</p></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ SCRAPE
def page_scrape():
    title("🚀 Scrape data", "Collect listings across several pages with Selenium, then clean them automatically.")
    left, right = st.columns([1, 2], gap="large")
    with left:
        with st.container(border=True):
            source = st.radio("Source", ["Dakar-Auto", "Gaaraas"], horizontal=True)
            max_pages = 2780 if source == "Dakar-Auto" else 100
            first = int(st.number_input("First page", 1, max_pages, 1))
            remaining = max_pages - first + 1
            all_pages = st.checkbox(f"Scrape all remaining pages ({remaining})")
            n_pages = int(st.number_input("Number of pages", 1, remaining, min(3, remaining),
                                          disabled=all_pages,
                                          help=f"Any number up to the last page ({max_pages})."))
            if all_pages:
                n_pages = remaining
            est = n_pages * (20 if source == "Dakar-Auto" else 12)
            st.caption(f"≈ {est:,} listings expected".replace(",", " "))
            if n_pages > 30:
                st.warning(f"{n_pages} pages can take a long time (about 3–5 s per page). "
                           "Keep this tab open until it finishes.")
            run = st.button("🕷️ Start scraping", width="stretch")

    with right:
        if run:
            bar = st.progress(0.0, text="Launching headless Chrome…")

            def on_progress(p, msg):
                bar.progress(p, text=msg)

            try:
                if source == "Dakar-Auto":
                    raw = scraper.scrape_source1(first, n_pages, on_progress)
                    clean = cleaning.clean_source1(raw) if not raw.empty else raw
                else:
                    raw = scraper.scrape_source2(first, n_pages, on_progress)
                    clean = cleaning.clean_source2(raw) if not raw.empty else raw
                bar.empty()
                if raw.empty:
                    st.error("No listing found. The site may be slow or blocking the robot — try again.")
                else:
                    st.session_state["scrape"] = dict(source=source, raw=raw, clean=clean)
            except Exception as e:
                bar.empty()
                st.error(f"Scraping failed: {e}")

        res = st.session_state.get("scrape")
        if res:
            raw, clean = res["raw"], res["clean"]
            src_id = 1 if res["source"] == "Dakar-Auto" else 2
            k1, k2, k3 = st.columns(3)
            k1.metric("Listings scraped", len(raw))
            k2.metric("After cleaning", len(clean))
            k3.metric("Median price (FCFA)", fmt_num(clean["price"].median()) if len(clean) else "–")
            t1, t2 = st.tabs(["🧹 Cleaned data", "🗂️ Raw scraped data"])
            with t1:
                st.dataframe(clean, width="stretch", height=330)
            with t2:
                st.dataframe(raw, width="stretch", height=330)
            b1, b2, _ = st.columns([1, 1, 2])
            b1.download_button("⬇️ Download cleaned CSV", csv_bytes(clean),
                               f"{res['source'].lower()}_scraped_clean.csv", "text/csv",
                               width="stretch")
            if b2.button("💾 Save to database", width="stretch"):
                total = database.save(clean, src_id)
                st.cache_data.clear()
                st.success(f"Saved! The table now holds {total} rows — see it in the Dashboard.")
        else:
            st.markdown(f"""<div class="card" style="text-align:center;padding:3rem">
              <div style="font-size:4rem">🕷️</div><h4>Ready when you are</h4>
              <p>Pick a source, choose the pages and press <b>Start scraping</b>.</p></div>""",
                        unsafe_allow_html=True)


# ---------------------------------------------------------------- RAW DATA
def page_raw():
    title("📥 Raw data", "Uncleaned data collected with the no-code Web Scraper (Chrome extension).")
    cols = st.columns(2, gap="large")
    for col, (name, (path, fname)) in zip(cols, RAW_FILES.items()):
        df = load_raw(path)
        with col:
            st.markdown(f'<div class="card"><div class="ico">{"🚙" if name=="Dakar-Auto" else "🚘"}</div>'
                        f'<h4>{name}</h4><p>Raw export — duplicates, shifted columns and units still included.</p></div>',
                        unsafe_allow_html=True)
            m1, m2 = st.columns(2)
            m1.metric("Rows", f"{len(df):,}".replace(",", " "))
            m2.metric("Columns", df.shape[1])
            st.download_button(f"⬇️ Download {name} (CSV)", raw_bytes(path), fname, "text/csv",
                               width="stretch", key=f"dl_{name}")
            with st.expander("👀 Preview the first 100 rows"):
                st.dataframe(df.head(100), width="stretch")


# --------------------------------------------------------------- DASHBOARD
def card_html(r):
    return (f'<div class="car-card"><img src="{r.img_url}" onerror="this.style.display=\'none\'">'
            f'<div class="body"><div class="t">{r.brand} {r.model}</div>'
            f'<div class="p">{fmt_money(r.price)}</div>'
            f'<div class="m">{r.year} · {r.mileage:,} km · {r.transmission} · {r.fuel_type}</div></div></div>').replace(",", " ")


def dash_source1(df):
    with st.expander("🎛️ Filters", expanded=True):
        f1, f2, f3, f4 = st.columns(4)
        brands = f1.multiselect("Brand", sorted(df["brand"].unique()))
        cats = f2.multiselect("Category", sorted(df["vehi_categ"].unique()))
        y0, y1 = int(df.year.min()), int(df.year.max())
        years = f3.slider("Year", y0, y1, (y0, y1))
        pcap = int(-(-df.price.max() // 250_000) * 250_000)
        prices = f4.slider("Price (FCFA)", 0, pcap, (0, pcap), step=250_000)
    d = df[df.year.between(*years) & df.price.between(*prices)]
    if brands:
        d = d[d.brand.isin(brands)]
    if cats:
        d = d[d.vehi_categ.isin(cats)]
    if d.empty:
        st.warning("No listing matches these filters.")
        return

    k = st.columns(4)
    k[0].metric("Listings", f"{len(d):,}".replace(",", " "))
    k[1].metric("Median price (FCFA)", fmt_num(d.price.median()))
    k[2].metric("Median mileage (km)", fmt_num(d.mileage.median()))
    k[3].metric("Automatic share", f"{(d.transmission == 'Automatique').mean():.0%}")
    st.write("")

    c1, c2 = st.columns(2)
    top = d.brand.value_counts().head(10).sort_values().reset_index()
    top.columns = ["brand", "listings"]
    c1.plotly_chart(style_fig(px.bar(top, x="listings", y="brand", orientation="h",
                                     title="Top 10 brands by listings", color="listings",
                                     color_continuous_scale=["#FED7AA", BROWN]).update_coloraxes(showscale=False)),
                    width="stretch")
    clipped = d[d.price <= d.price.quantile(0.99)]
    c2.plotly_chart(style_fig(px.histogram(clipped, x="price", nbins=40, title="Price distribution",
                                           color_discrete_sequence=[ORANGE])), width="stretch")

    c3, c4 = st.columns(2)
    by_year = d.groupby("year").price.median().reset_index()
    c3.plotly_chart(style_fig(px.area(by_year, x="year", y="price", title="Median price by year",
                                      color_discrete_sequence=[BROWN]).update_traces(line_color=BROWN, fillcolor="rgba(249,115,22,.35)")),
                    width="stretch")
    bp = d.groupby("brand").price.median().sort_values(ascending=False).head(10).reset_index()
    c4.plotly_chart(style_fig(px.bar(bp, x="brand", y="price", title="Median price – top 10 priciest brands",
                                     color="price", color_continuous_scale=["#FDBA74", BROWN]).update_coloraxes(showscale=False)),
                    width="stretch")

    c5, c6, c7 = st.columns(3)
    for col, field, ttl in [(c5, "fuel_type", "Fuel type"), (c6, "transmission", "Transmission"),
                            (c7, "condition", "Condition")]:
        vc = d[field].value_counts().reset_index()
        vc.columns = [field, "n"]
        col.plotly_chart(style_fig(px.pie(vc, names=field, values="n", hole=.55, title=ttl,
                                          color_discrete_sequence=PALETTE), 320), width="stretch")

    cat = d.vehi_categ.value_counts().reset_index()
    cat.columns = ["category", "listings"]
    c8, c9 = st.columns(2)
    c8.plotly_chart(style_fig(px.treemap(cat, path=["category"], values="listings", title="Vehicle categories",
                                         color="listings", color_continuous_scale=["#FED7AA", BROWN]).update_coloraxes(showscale=False)),
                    width="stretch")
    sample = d[d.mileage <= 500_000].sample(min(3000, len(d)), random_state=1)
    c9.plotly_chart(style_fig(px.scatter(sample, x="mileage", y="price", color="transmission",
                                         opacity=.6, title="Mileage vs price", log_y=True,
                                         hover_data=["brand", "model", "year"])), width="stretch")

    st.markdown("### 🖼️ Gallery")
    g1, g2 = st.columns([1, 3])
    order = g1.selectbox("Show", ["Best deals (cheapest)", "Most recent", "Lowest mileage", "Random"])
    pool = d[d.img_url.notna()]
    if order.startswith("Best"):
        pool = pool[pool.price > 500_000].sort_values("price")
    elif order == "Most recent":
        pool = pool.sort_values(["year", "price"], ascending=[False, True])
    elif order == "Lowest mileage":
        pool = pool[pool.mileage > 1000].sort_values("mileage")
    else:
        pool = pool.sample(min(8, len(pool)))
    cols = st.columns(4)
    for i, r in enumerate(pool.head(8).itertuples()):
        cols[i % 4].markdown(card_html(r), unsafe_allow_html=True)

    with st.expander("🗃️ Data table"):
        st.dataframe(d, width="stretch", height=350)
        st.download_button("⬇️ Download filtered data", csv_bytes(d), "dakar_auto_clean.csv", "text/csv")


def dash_source2(df):
    f1, f2 = st.columns(2)
    brands = f1.multiselect("Brand ", sorted(df.brand.unique()), key="g_brand")
    y0, y1 = int(df.year.min()), int(df.year.max())
    years = f2.slider("Year ", y0, y1, (y0, y1), key="g_year")
    d = df[df.year.between(*years)]
    if brands:
        d = d[d.brand.isin(brands)]
    if d.empty:
        st.warning("No listing matches these filters.")
        return
    k = st.columns(4)
    k[0].metric("Listings", len(d))
    k[1].metric("Median price (FCFA)", fmt_num(d.price.median()))
    k[2].metric("Median mileage (km)", fmt_num(d.mileage.median()))
    k[3].metric("Automatic share", f"{(d.gearbox_type == 'Automatique').mean():.0%}")
    st.write("")
    c1, c2 = st.columns(2)
    top = d.brand.value_counts().head(10).sort_values().reset_index()
    top.columns = ["brand", "listings"]
    c1.plotly_chart(style_fig(px.bar(top, x="listings", y="brand", orientation="h", title="Top brands",
                                     color="listings", color_continuous_scale=["#FED7AA", BROWN]).update_coloraxes(showscale=False)),
                    width="stretch")
    c2.plotly_chart(style_fig(px.histogram(d, x="price", nbins=30, title="Price distribution",
                                           color_discrete_sequence=[ORANGE])), width="stretch")
    c3, c4 = st.columns(2)
    c3.plotly_chart(style_fig(px.scatter(d, x="year", y="price", color="gearbox_type", size="mileage",
                                         title="Year vs price (bubble = mileage)", hover_data=["brand", "model"])),
                    width="stretch")
    vc = d.gearbox_type.value_counts().reset_index()
    vc.columns = ["gearbox", "n"]
    c4.plotly_chart(style_fig(px.pie(vc, names="gearbox", values="n", hole=.55, title="Gearbox type",
                                     color_discrete_sequence=PALETTE)), width="stretch")
    with st.expander("🗃️ Data table"):
        st.dataframe(d, width="stretch", height=350)
        st.download_button("⬇️ Download filtered data", csv_bytes(d), "gaaraas_clean.csv", "text/csv")


def page_dashboard():
    title("📊 Dashboard", "Cleaned data stored in the SQL database — filter, compare, explore.")
    v = database.db_version()
    d1, d2 = load_db(1, v), load_db(2, v)
    n1, n2 = len(d1), len(d2)

    last = st.session_state.get("scrape")
    options = [f"Full database ({n1:,} Dakar-Auto · {n2:,} Gaaraas)".replace(",", " ")]
    if last:
        options.append(f"Last scraping only ({last['source']} · {len(last['clean'])} listings)")
    mode = st.radio("Data shown", options, index=len(options) - 1, horizontal=True, key="dash_mode")
    if last and mode == options[1]:
        empty = pd.DataFrame()
        d1, d2 = (last["clean"], empty) if last["source"] == "Dakar-Auto" else (empty, last["clean"])
    st.write("")

    t1, t2 = st.tabs(["🚙 Dakar-Auto", "🚘 Gaaraas"])
    with t1:
        dash_source1(d1) if not d1.empty else st.info("No data for this source in the current selection.")
    with t2:
        dash_source2(d2) if not d2.empty else st.info("No data for this source in the current selection.")


# -------------------------------------------------------------- EVALUATION
def page_eval():
    title("📝 Evaluation", "Your feedback helps improve BERESHIT CarData. Pick the form you prefer.")
    c1, c2 = st.columns(2, gap="large")
    with c1:
        st.markdown('<div class="card"><div class="ico">🟤</div><h4>Kobo form</h4>'
                    '<p>Evaluate the application with the KoboToolbox version of the form.</p></div>',
                    unsafe_allow_html=True)
        st.link_button("Open the Kobo form ↗", KOBO_URL, width="stretch")
    with c2:
        st.markdown('<div class="card"><div class="ico">🟠</div><h4>Google Form</h4>'
                    '<p>Evaluate the application with the Google Forms version of the form.</p></div>',
                    unsafe_allow_html=True)
        st.link_button("Open the Google Form ↗", GOOGLE_URL, width="stretch")
    st.write("")
    which = st.radio("Or fill it right here:", ["Google Form", "Kobo form"], horizontal=True)
    url = GOOGLE_URL + "?embedded=true" if which == "Google Form" else KOBO_URL
    st.iframe(url, height=750) if hasattr(st, "iframe") else st.components.v1.iframe(url, height=750, scrolling=True)


{MENU[0]: page_home, MENU[1]: page_scrape, MENU[2]: page_raw,
 MENU[3]: page_dashboard, MENU[4]: page_eval}[page]()
