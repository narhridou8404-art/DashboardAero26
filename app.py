"""DashboardAero26 : dashboard aéronautique (Streamlit + Pandas + Plotly)."""
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ---------- Identifiants de connexion (à modifier ici) ----------
USERNAME = "ARHRIDOU_NOHAYLA"
PASSWORD = "GATE2026!"

# ---------- Réglages ----------
st.set_page_config(page_title="DashboardAero26", page_icon="✈️", layout="wide")

NUIT, CARTE, CIEL, ORANGE, TEXTE = "#0B1B3A", "#132A52", "#5CC8FF", "#FF8A3D", "#EAF4FF"
PALETTE = [CIEL, ORANGE, "#8EE3C8", "#B9A7FF", "#FFD166", "#FF6F91"]

# Coordonnées des aéroports : (latitude, longitude)
AEROPORTS = {
    "CMN": (33.3675, -7.5897), "RAK": (31.6069, -8.0363), "TNG": (35.7269, -5.9169),
    "AGA": (30.3250, -9.4131), "ORY": (48.7233, 2.3794), "MAD": (40.4722, -3.5608),
    "LHR": (51.4700, -0.4543), "IST": (41.2603, 28.7420),
}

# ---------- Style CSS ----------
st.markdown(f"""
<style>
.stApp {{ background: {NUIT}; color: {TEXTE}; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stSidebar"] {{ background: #081530; border-right: 1px solid {CARTE}; }}
.stApp h1, .stApp h2, .stApp h3, .stApp label, .stApp [data-testid="stMarkdownContainer"] p {{ color: {TEXTE}; }}
/* Champs de saisie et listes déroulantes */
.stApp [data-baseweb="input"], .stApp [data-baseweb="base-input"], .stApp input,
.stApp [data-baseweb="select"] > div, [data-baseweb="popover"] ul {{
    background-color: {CARTE} !important; color: {TEXTE} !important; }}
[data-baseweb="popover"] li {{ color: {TEXTE} !important; }}
.stApp [data-baseweb="tag"] {{ background: #1F6FB2 !important; }}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{
    background: {ORANGE}; color: {NUIT}; border: none; font-weight: 700; }}
.stApp button p {{ color: inherit !important; }}
.stApp [data-baseweb="tab"] {{ color: {TEXTE}; }}
/* Bandeau de titre avec une trajectoire en pointillés */
.bandeau {{ padding: 1.2rem 1.6rem; border-radius: 6px 36px 6px 6px; margin-bottom: 1rem;
    background: linear-gradient(110deg, {CARTE}, #1F6FB2); }}
.bandeau h1 {{ margin: 0; padding: 0; font-size: 2rem; }}
.trajet {{ border-top: 2px dashed {ORANGE}; margin-top: .8rem; text-align: right; height: 14px; }}
.trajet span {{ position: relative; top: -15px; font-size: 1.2rem; }}
/* Cartes KPI */
.kpi {{ background: linear-gradient(145deg, #1D4E86, {CARTE}); border-top: 3px solid {ORANGE};
    border-radius: 12px; padding: .9rem; margin-bottom: .6rem; min-height: 112px;
    box-shadow: 0 8px 18px rgba(0,0,0,.45); }}
.kpi small {{ color: {CIEL}; font-size: .9rem; }}
.kpi div {{ font-size: 1.6rem; font-weight: 800; margin-top: .4rem; color: {TEXTE}; }}
</style>
""", unsafe_allow_html=True)


def bandeau(titre, sous_titre):
    """Affiche le bandeau de titre."""
    st.markdown(f'<div class="bandeau"><h1>{titre}</h1>{sous_titre}'
                '<div class="trajet"><span>✈️</span></div></div>', unsafe_allow_html=True)


# ---------- 1. Connexion ----------
def page_connexion():
    _, centre, _ = st.columns([1, 1.3, 1])
    with centre:
        bandeau("DashboardAero26", "Connectez-vous pour accéder au dashboard")
        with st.form("connexion"):
            utilisateur = st.text_input("Nom d'utilisateur")
            mot_de_passe = st.text_input("Mot de passe", type="password")
            valider = st.form_submit_button("Se connecter")
        if valider:
            if utilisateur == USERNAME and mot_de_passe == PASSWORD:
                st.session_state["connecte"] = True
                st.rerun()  # recharge la page pour afficher le dashboard
            else:
                st.error("Nom d'utilisateur ou mot de passe incorrect.")


if not st.session_state.get("connecte", False):
    page_connexion()
    st.stop()  # rien d'autre ne s'exécute tant qu'on n'est pas connecté


# ---------- 2. Chargement des données ----------
@st.cache_data  # le fichier n'est lu qu'une fois
def charger_donnees():
    df = pd.read_csv(Path(__file__).parent / "flights_aero.csv")
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["route"] = df["origin"] + " → " + df["destination"]
    return df


donnees = charger_donnees()

# ---------- 3. Filtres ----------
with st.sidebar:
    st.header("Filtres")
    debut_min, fin_max = donnees["date"].min().date(), donnees["date"].max().date()
    periode = st.date_input("Période", (debut_min, fin_max), min_value=debut_min,
                            max_value=fin_max, format="DD/MM/YYYY")

    def choix(titre, colonne):
        valeurs = sorted(donnees[colonne].unique())
        return st.multiselect(titre, valeurs, default=valeurs)

    compagnies = choix("Compagnies", "airline")
    avions = choix("Types d'avion", "aircraft_type")
    departs = choix("Aéroports de départ", "origin")

    if st.button("Se déconnecter"):
        st.session_state.clear()
        st.rerun()

# Pendant la sélection, une seule date peut être choisie
if len(periode) != 2:
    st.info("Choisissez aussi la date de fin dans le calendrier.")
    st.stop()

df = donnees[
    donnees["date"].between(pd.Timestamp(periode[0]), pd.Timestamp(periode[1]))
    & donnees["airline"].isin(compagnies)
    & donnees["aircraft_type"].isin(avions)
    & donnees["origin"].isin(departs)
]

bandeau("Dashboard aéronautique", f"{len(df)} vols affichés sur {len(donnees)}")
if df.empty:
    st.warning("Aucun vol ne correspond. Élargissez les filtres.")
    st.stop()

# ---------- 4. Cartes KPI ----------
def nombre(x, decimales=0):
    """Format français : 1 234,5"""
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


kpis = [
    ("Nombre de vols", nombre(len(df))),
    ("Retard moyen", nombre(df["delay_min"].mean(), 1) + " min"),
    ("Carburant moyen", nombre(df["fuel_burn_kg"].mean()) + " kg"),
    ("CO₂ total", nombre(df["co2_kg"].sum() / 1000) + " t"),
    ("Load factor moyen", nombre(df["load_factor"].mean() * 100, 1) + " %"),
    ("Passagers moyens", nombre(df["passengers"].mean())),
]
for colonne, (titre, valeur) in zip(st.columns(6), kpis):
    colonne.markdown(f'<div class="kpi"><small>{titre}</small><div>{valeur}</div></div>',
                     unsafe_allow_html=True)

# ---------- 5. Graphiques ----------
LIBELLES = {
    "date": "Date", "delay_min": "Retard (min)", "airline": "Compagnie", "route": "Route",
    "count": "Nombre de vols", "distance_km": "Distance (km)",
    "fuel_burn_kg": "Carburant (kg)", "co2_kg": "CO₂ (kg)", "aircraft_type": "Type d'avion",
}


def afficher(fig, hauteur=420):
    """Applique le même thème à tous les graphiques puis les affiche."""
    fig.update_layout(height=hauteur, paper_bgcolor=CARTE, plot_bgcolor=CARTE,
                      font_color=TEXTE, title_font_color=TEXTE,
                      margin=dict(l=20, r=20, t=60, b=20))
    fig.update_xaxes(gridcolor="#27457A")
    fig.update_yaxes(gridcolor="#27457A")
    st.plotly_chart(fig, width="stretch", theme=None)


vue, routes, flotte, carburant, carte, table = st.tabs(
    ["Vue d'ensemble", "Routes & compagnies", "Flotte", "Carburant & CO₂", "Carte des flux", "Données"])

with vue:
    jour = df.groupby("date", as_index=False)["delay_min"].mean()
    afficher(px.line(jour, x="date", y="delay_min", labels=LIBELLES, markers=True,
                     title="Retard moyen par jour", color_discrete_sequence=[CIEL]))
    moyenne = df.groupby("airline", as_index=False)["delay_min"].mean()
    afficher(px.bar(moyenne.sort_values("delay_min", ascending=False), x="airline", y="delay_min",
                    labels=LIBELLES, title="Retard moyen par compagnie",
                    color_discrete_sequence=[ORANGE]))

with routes:
    top = df["route"].value_counts().head(10).rename_axis("route").reset_index(name="count")
    fig = px.bar(top, x="count", y="route", orientation="h", labels=LIBELLES,
                 title="Top 10 des routes", color_discrete_sequence=[CIEL])
    fig.update_yaxes(autorange="reversed")  # la route n°1 en haut
    afficher(fig)
    afficher(px.box(df, x="delay_min", y="airline", labels=LIBELLES,
                    title="Distribution des retards par compagnie",
                    color_discrete_sequence=[ORANGE]))

with flotte:
    gauche, droite = st.columns(2)
    with gauche:
        types = df["aircraft_type"].value_counts().reset_index()
        afficher(px.pie(types, names="aircraft_type", values="count", hole=.45, labels=LIBELLES,
                        title="Répartition par type d'avion", color_discrete_sequence=PALETTE))
    with droite:
        afficher(px.histogram(df, x="delay_min", nbins=30, labels=LIBELLES,
                              title="Distribution des retards",
                              color_discrete_sequence=[CIEL]).update_yaxes(title="Nombre de vols"))

with carburant:
    for colonne, y, titre in zip(st.columns(2), ["fuel_burn_kg", "co2_kg"],
                                 ["Distance et carburant", "Distance et CO₂"]):
        with colonne:
            afficher(px.scatter(df, x="distance_km", y=y, color="airline", opacity=.75,
                                labels=LIBELLES, title=titre, color_discrete_sequence=PALETTE))
    noms = ["distance_km", "duration_min", "delay_min", "cruise_altitude_ft",
            "cruise_speed_kts", "fuel_burn_kg", "co2_kg", "load_factor", "passengers"]
    if len(df) > 1:
        afficher(px.imshow(df[noms].corr(), text_auto=".2f", zmin=-1, zmax=1, aspect="auto",
                           color_continuous_scale=[CIEL, NUIT, ORANGE],
                           title="Matrice de corrélation"), 600)
    else:
        st.info("Il faut au moins 2 vols pour calculer les corrélations.")

with carte:
    flux = df.groupby(["origin", "destination"]).size().reset_index(name="count")
    fig = go.Figure()
    for vol in flux.itertuples():  # une ligne par route
        lat1, lon1 = AEROPORTS[vol.origin]
        lat2, lon2 = AEROPORTS[vol.destination]
        fig.add_trace(go.Scattergeo(
            lat=[lat1, lat2], lon=[lon1, lon2], mode="lines", opacity=.45,
            line=dict(width=.5 + 3 * vol.count / flux["count"].max(), color=CIEL),
            name=f"{vol.origin} → {vol.destination} : {vol.count} vols", hoverinfo="name"))
    fig.add_trace(go.Scattergeo(
        lat=[p[0] for p in AEROPORTS.values()], lon=[p[1] for p in AEROPORTS.values()],
        text=list(AEROPORTS), mode="markers+text", textposition="top center",
        marker=dict(size=10, color=ORANGE), hoverinfo="text"))
    fig.update_geos(fitbounds="locations", showcountries=True, bgcolor=CARTE,
                    landcolor="#1D3A68", countrycolor="#5B7BB0", showocean=True, oceancolor=NUIT)
    fig.update_layout(title="Flux entre les aéroports", showlegend=False)
    afficher(fig, 560)

    positions = go.Figure(go.Scattergeo(lat=df["lat"], lon=df["lon"], mode="markers",
                                        text=df["flight_id"], marker=dict(color=ORANGE, opacity=.6)))
    positions.update_geos(fitbounds="locations", showcountries=True, bgcolor=CARTE,
                          landcolor="#1D3A68", countrycolor="#5B7BB0")
    positions.update_layout(title="Positions géographiques des vols")
    afficher(positions, 500)

with table:
    st.dataframe(df, width="stretch", hide_index=True,
                 column_config={"date": st.column_config.DateColumn(format="DD/MM/YYYY")})
    st.download_button("Télécharger le CSV filtré", df.to_csv(index=False).encode("utf-8-sig"),
                       "vols_filtres.csv", "text/csv")
    st.subheader("Statistiques descriptives")
    st.dataframe(df.describe(include="number").T, width="stretch")
    a, b, c = st.columns(3)
    a.write("Vols par compagnie")
    a.dataframe(df["airline"].value_counts())
    b.write("Vols par type d'avion")
    b.dataframe(df["aircraft_type"].value_counts())
    c.write("Colonnes : type et valeurs manquantes")
    c.dataframe(pd.DataFrame({"type": df.dtypes.astype(str), "manquantes": df.isna().sum()}))
