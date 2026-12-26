# DashboardAero26

Dashboard aéronautique interactif (Streamlit, Pandas, Plotly), protégé par une page de connexion.
Il analyse 600 vols : indicateurs clés, retards, routes, flotte, carburant, CO₂, corrélations et carte des flux.

## Fichiers
`app.py`, `requirements.txt`, `flights_aero.csv`, `README.md` (tous à la racine).

## Installation (Windows, Python 3.12)
    py -3.12 -m pip install -r requirements.txt

## Lancement
    py -3.12 -m streamlit run app.py

L'application s'ouvre sur http://localhost:8501. Les identifiants sont définis en haut de `app.py`.

## Déploiement
Sur https://share.streamlit.io : choisir le dépôt GitHub, le fichier `app.py`, puis Python 3.12 dans les réglages avancés.

## Sécurité
Ce login est une démonstration : le mot de passe est visible dans le code si le dépôt est public.
