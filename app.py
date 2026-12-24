import re
from datetime import datetime
from zoneinfo import ZoneInfo
import pandas as pd
import pydeck as pdk
import requests
import streamlit as st
from db import driver, kandidati, ruta
from llm import MODEL, tumaci

KLJUCNE = {"muzej": "muzej", "park": "park", "restoran": "restoran", "jes": "restoran",
           "ručak": "restoran", "kultur": "kultura", "pozori": "kultura",
           "crkv": "vjerski objekat", "hram": "vjerski objekat", "priro": "priroda",
           "kupov": "kupovina", "sport": "sport", "zabav": "zabava", "kino": "zabava", "znamenit": "znamenitost"}

def analiziraj(upit):

    u = upit.lower()
    kategorije = sorted({v for k, v in KLJUCNE.items() if re.search(r"\b" + k, u)})
    tip = "zatvoreno" if re.search(r"\b(zatvoren|unutra)", u) else \
          "otvoreno" if re.search(r"\b(otvoren|vani|napolju)", u) else None
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(km|m)\b", u)
    radius = float(m[1].replace(",", ".")) * (1000 if m[2] == "km" else 1) if m else None
    return kategorije, tip, radius

tumaci_kes = st.cache_data(show_spinner="LLM tumači upit...")(tumaci)

@st.cache_data(ttl=600)
def vrijeme(lat, lon):
    r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=5, params={
        "latitude": lat, "longitude": lon,
        "current": "temperature_2m,precipitation,weather_code,wind_speed_10m"})
    r.raise_for_status()
    return r.json()["current"]

def mjesta():
    
    records, _, _ = driver.execute_query(
        "MATCH (l:Lokacija) RETURN l.naziv AS naziv, l.koordinate.latitude AS lat, "
        "l.koordinate.longitude AS lon ORDER BY naziv")
    return {r["naziv"]: (r["lat"], r["lon"]) for r in records}

st.set_page_config(page_title="Turistički vodič", layout="wide")
st.title("Pametni turistički vodič - Banja Luka")
upit = st.text_input("Šta želite?", placeholder="muzej ili restoran, do 1.5 km")
with st.container(border=True):
    st.markdown(":blue[Postavke obilaska]")
    lijevo, desno = st.columns(2, gap="large")
    with lijevo:
        poznata = mjesta()
        nazivi = list(poznata)
        svoje = st.toggle(":orange[**📍 Unesi svoje koordinate**]")
        if svoje:
            k1, k2 = st.columns(2)
            lat = k1.number_input("Geografska širina", value=44.7724, format="%.4f")
            lon = k2.number_input("Geografska dužina", value=17.1911, format="%.4f")
        else:
            izbor = st.selectbox("Gdje se nalazite? (kucajte za pretragu)", nazivi,
                                 index=nazivi.index("Trg Krajine"))
            lat, lon = poznata[izbor]
        prognoza = st.radio("Vremenski uslovi", ["Trenutni (API)", "Lijepo", "Loše"], horizontal=True)
    with desno:
        pocetak = st.time_input("Polazak", datetime.now(ZoneInfo("Europe/Sarajevo")).time())
        radius = st.slider("Radijus (m)", 200, 20000, 2000, 100)
        sati = st.slider("Trajanje obilaska (h)", 1, 10, 4)

lose = prognoza == "Loše"
if prognoza == "Trenutni (API)":
    try:
        w = vrijeme(lat, lon)
        lose = (w["precipitation"] > 0 or w["weather_code"] >= 51
                or w["temperature_2m"] < 5 or w["wind_speed_10m"] > 40)
        st.info(f"Trenutno {w['temperature_2m']} °C, padavine {w['precipitation']} mm")
    except requests.RequestException:
        st.warning("Prognoza nije dostupna, pretpostavljam lijepo vrijeme.")

kategorije, tip, r_upit = analiziraj(upit)
radius = r_upit or radius
if upit:
    try:
        kategorije, tip = tumaci_kes(upit, sorted(set(KLJUCNE.values())))
        izvor = MODEL
    except (requests.RequestException, ValueError, KeyError, TypeError):
        izvor = "ključne riječi (LLM nije dostupan)"
    st.caption(f"Tumačenje ({izvor}): kategorije = {', '.join(kategorije) or 'sve'}, "
               f"tip = {tip or 'svejedno'}, radijus = {radius:.0f} m")
if lose:
    tip = "zatvoreno"
    st.warning("Loše vrijeme: predlažem samo zatvorene lokacije.")

start = pocetak.hour * 60 + pocetak.minute
plan = ruta(lat, lon, radius, start, min(start + sati * 60, 1440), kategorije, tip)
sat = lambda m: f"{m // 60:02d}:{m % 60:02d}"

LABELE = {"dolazak": "Dolazak", "naziv": "Lokacija", "kategorija": "Kategorija", "tip": "Prostor",
          "radno_vrijeme": "Radno vrijeme", "udaljenost_m": "Udaljenost (m)",
          "pješačenje_min": "Pješačenje (min)", "trajanje": "Posjeta (min)"}

st.subheader("Predložena ruta")
if plan:
    df = pd.DataFrame(plan)
    kraj_prethodne = (df["dolazak"] + df["trajanje"]).shift(fill_value=start)
    df["pješačenje_min"] = df["dolazak"] - kraj_prethodne
    df["dolazak"] = df["dolazak"].map(sat)
    df.index = range(1, len(df) + 1)
    st.dataframe(df[list(LABELE)].rename(columns=LABELE), use_container_width=True)
else:
    st.write("Nema dostupnih lokacija. Povećajte radijus ili promijenite vrijeme polaska.")


tacke = [{"oznaka": "Vi ste ovdje", "poz": [lon, lat], "boja": [0, 90, 220]}]
tacke += [{"oznaka": f"{i}. {s['naziv']}", "poz": [s["lon"], s["lat"]], "boja": [255, 255, 255]}
          for i, s in enumerate(plan, 1)]

st.pydeck_chart(pdk.Deck(
    map_style=None,
    initial_view_state=pdk.ViewState(latitude=lat, longitude=lon, zoom=14),
    layers=[
        pdk.Layer("PathLayer", [{"put": [t["poz"] for t in tacke]}], get_path="put",
                  get_color=[120, 120, 120], width_min_pixels=2),

        pdk.Layer("ScatterplotLayer", tacke[1:], get_position="poz", get_fill_color=[242, 199, 250],
                  get_radius=20, radius_min_pixels=6, pickable=True),

        pdk.Layer("ScatterplotLayer", tacke[:1], get_position="poz",
                  get_fill_color=[0, 90, 220, 60],
                  get_radius=45, radius_min_pixels=16, pickable=False),

        pdk.Layer("ScatterplotLayer", tacke[:1], get_position="poz",
                  get_fill_color=[0, 90, 220],
                  get_line_color=[255, 255, 255],
                  stroked=True, line_width_min_pixels=2,
                  get_radius=12, radius_min_pixels=6, pickable=False),

        pdk.Layer("TextLayer", tacke[1:], get_position="poz", get_text="oznaka", get_size=14,
                  get_color="boja", get_pixel_offset=[0, -16],
                  character_set=pdk.types.String("auto")),
    ],
    tooltip={"text": "{oznaka}"}))


with st.expander("Sve dostupne lokacije u radijusu"):
    sve = pd.DataFrame(kandidati(lat, lon, radius, start, kategorije, tip))
    if sve.empty:
        st.write("Nema dostupnih lokacija.")
    else:
        sve["dolazak"] = sve["dolazak"].map(sat)
        kolone = [k for k in LABELE if k in sve]
        st.dataframe(sve[kolone].rename(columns=LABELE), hide_index=True, use_container_width=True)
