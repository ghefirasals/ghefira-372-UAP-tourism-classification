import json
import joblib
import pandas as pd
import shap
import streamlit as st
import tensorflow as tf
from scenery import THEMES, theme_css

st.set_page_config(page_title="Tripmates", layout="wide")

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]
NAMES = {"VisitYear": "Year", "VisitMonth": "Month", "Continent": "Continent", "Region": "Region",
         "Country": "Country", "CityName": "Home city", "Attraction": "Attraction",
         "AttractionType": "Attraction type", "AttractionCityId": "Attraction city"}
MODELS = ["Random Forest", "Logistic Regression", "FNN", "Ensemble"]


@st.cache_resource  # model cukup dimuat sekali
def muat():
    with open("models/metadata.json") as f:
        meta = json.load(f)
    lr = joblib.load("models/logistic_regression.joblib")
    rf = joblib.load("models/random_forest.joblib")
    prep = joblib.load("models/preprocessor_fnn.joblib")
    fnn = tf.keras.models.load_model("models/fnn.keras")
    return meta, lr, rf, prep, fnn, shap.TreeExplainer(rf.named_steps["model"])


META, lr, rf, prep_fnn, fnn, penjelas = muat()


def prediksi(nama_model, data):
    """Mengembalikan daftar (kelas, persen), diurutkan dari yang terbesar."""
    semua = {
        "Random Forest": lambda: rf.predict_proba(data)[0],
        "Logistic Regression": lambda: lr.predict_proba(data)[0],
        "FNN": lambda: fnn.predict(prep_fnn.transform(data), verbose=0)[0],
    }
    if nama_model == "Ensemble":  # rata-rata peluang ketiga model (soft voting)
        peluang = sum(f() for f in semua.values()) / 3
    else:
        peluang = semua[nama_model]()
    pasangan = zip(META["kelas"], (float(p) * 100 for p in peluang))
    return sorted(pasangan, key=lambda x: x[1], reverse=True)


def jelaskan_semua(data, kelas):
    """SHAP: seberapa besar tiap isian menaikkan/menurunkan peluang satu kelas di Random Forest."""
    prep = rf.named_steps["prep"]
    nilai = penjelas.shap_values(prep.transform(data))[0][:, META["kelas"].index(kelas)]
    kolom = prep.get_feature_names_out()
    total = {f: 100 * sum(v for k, v in zip(kolom, nilai) if k.startswith(f"onehot__{f}_"))
             for f in META["fitur"]}
    return list(total.items())


# ---------- Tampilan ----------
with open("assets/style.css") as f:
    CSS = f.read()
with open("assets/stats.json") as f:
    STATS = json.load(f)

# persentase tiap jenis rombongan per bulan, dan rata-rata sepanjang tahun
MONTHLY = pd.DataFrame(STATS["months"], index=MONTHS)
SHARE = MONTHLY.div(MONTHLY.sum(axis=1), axis=0) * 100
AVERAGE = MONTHLY.sum() / MONTHLY.sum().sum() * 100
WHO = {"Couples": "couples", "Solo": "solo travellers", "Family": "families",
       "Friends": "groups of friends", "Business": "business travellers"}
TOPICS = {"the month": ["VisitMonth", "VisitYear"], "where you come from": ["Continent", "Region", "Country", "CityName"],
          "the place you picked": ["Attraction", "AttractionType", "AttractionCityId"]}


def html(text):
    st.markdown(text, unsafe_allow_html=True)


def bar(label, width, value):
    return (f'<div class="row"><span>{label}</span><span class="bar">'
            f'<i style="width:{width:.1f}%"></i></span><b>{value}</b></div>')


def month_story(month):
    """Cerita satu bulan: kelompok mana yang porsinya paling naik dibanding biasanya."""
    change = SHARE.loc[month] - AVERAGE
    up, down = change.idxmax(), change.idxmin()
    return (f"In {month}, **{WHO[up]}** stand out: they make up {SHARE.loc[month, up]:.1f}% of visits, "
            f"compared with {AVERAGE[up]:.1f}% over the whole year. Meanwhile **{WHO[down]}** are less "
            f"common than usual ({SHARE.loc[month, down]:.1f}% against {AVERAGE[down]:.1f}%).")


def home():
    html('<div class="hero"><h1>Every trip has<br>its company.</h1>'
         '<p>Some places are made for two, some months fill up with families. Tripmates looks at '
         'thousands of past visits to show who usually travels, when, and where.</p></div>')
    if st.button("Guess my trip type", type="primary"):
        st.switch_page(PAGES["Your trip"])
    if st.button("See which month suits whom"):
        st.switch_page(PAGES["Best months"])


def trip():
    st.header("Tell us about your trip")
    origin = pd.DataFrame(META["asal"])
    a, b = st.columns(2)
    country = a.selectbox("Where are you from?", sorted(origin["Country"].unique()))
    origin = origin[origin["Country"] == country]
    city = b.selectbox("Which city?", sorted(origin["CityName"].unique()))
    places = {p["Attraction"]: p for p in META["atraksi"]}
    place = a.selectbox("Where are you going?", list(places))
    month = b.selectbox("Which month?", MONTHS)
    if not st.button("Show my result", type="primary"):
        return
    row = origin[origin["CityName"] == city].iloc[0].to_dict()
    row.update(places[place], VisitMonth=MONTHS.index(month) + 1, VisitYear=max(META["tahun"]))
    data = pd.DataFrame([row])[META["fitur"]].astype(str)
    result = prediksi("Random Forest", data)
    name, percent = result[0]
    html(f"<style>{theme_css(name)}</style>")
    html(f'<div class="card">Trips like yours look most like<div class="num">{name}</div></div>')
    html("".join(bar(k, p, f"{p:.0f}%") for k, p in result))

    effects = dict(jelaskan_semua(data, name))
    pushed = [topic.lower() for topic, keys in TOPICS.items() if sum(effects[k] for k in keys) > 0]
    if pushed:
        st.write(f"What tipped it towards {name}: " + " and ".join(pushed) + ".")
    st.write(month_story(month))
    accuracy = next(m["Accuracy"] for m in META["metrik"] if m["Model"] == "Random Forest")
    st.caption(f"This is a playful guess, not a fact. In testing it was right about "
               f"{round(accuracy * 10)} times out of 10.")


def months():
    st.header("Which month suits whom?")
    month = st.select_slider("Pick a month", MONTHS)
    best = (SHARE.loc[month] - AVERAGE).idxmax()
    html(f"<style>{theme_css(best)}</style>")
    st.subheader(f"{month} leans towards {WHO[best]}")
    st.write(month_story(month))
    html("".join(bar(k, v, f"{v:.1f}%") for k, v in SHARE.loc[month].sort_values(ascending=False).items()))
    st.caption("These are patterns in past visits. The data does not record why people chose that month.")


def about():
    st.header("About Tripmates")
    st.write(f"Tripmates learns from {STATS['records']:,} recorded visits to {len(META['atraksi'])} "
             "attractions. It only uses the month, where visitors come from and the place they visit.")
    st.write("Machine Learning final exam project by Ghefira Salsabila (202310370311372), "
             "Universitas Muhammadiyah Malang.")


def details():  # hanya untuk asisten: buka alamat /details
    st.header("Technical details")
    st.dataframe(pd.DataFrame(META["metrik"]).set_index("Model"), use_container_width=True)


PAGES = {"Home": st.Page(home, title="Home", default=True),
         "Your trip": st.Page(trip, title="Your trip", url_path="trip"),
         "Best months": st.Page(months, title="Best months", url_path="months"),
         "About": st.Page(about, title="About", url_path="about")}
current = st.navigation(list(PAGES.values()) + [st.Page(details, title="Details", url_path="details")],
                        position="hidden")
html(f"<style>{CSS}{theme_css('Couples')}</style>")
html('<div class="brand">Tripmates</div>')
for col, (label, page) in zip(st.columns(len(PAGES)), PAGES.items()):
    if col.button(label, key="nav_" + label, use_container_width=True,
                  type="primary" if current.title == label else "secondary"):
        st.switch_page(page)
current.run()