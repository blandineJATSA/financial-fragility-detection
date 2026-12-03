import streamlit as st
import pandas as pd
import plotly.express as px
from utils.bq_client import get_bq_client

PROJECT_ID = "finprev-portfolio"
DATASET = "finprev"


@st.cache_data(ttl=3600)
def load_scores():
    client = get_bq_client()
    query = f"""
    SELECT *
    FROM `{PROJECT_ID}.{DATASET}.fct_client_risk_scores`
    """
    return client.query(query).to_dataframe()


st.title("Détection précoce de fragilité financière")
st.caption("Données synthétiques — outil d'aide à l'analyse, pas une décision automatisée.")
st.caption(
    "Lecture : une ligne de données = un client sur un mois. "
    "Les indicateurs « dernier mois » portent sur le mois le plus récent ; "
    "les courbes couvrent tous les mois."
)

df = load_scores()

nb_clients = df["client_id"].nunique()
dernier_mois = df["mois"].max()
df_dernier = df[df["mois"] == dernier_mois]
nb_signaux_ce_mois = df_dernier["prediction"].sum()
nb_fragiles_legaux_ce_mois = df_dernier["fragile_legal"].sum()
nb_fragiles_legaux_cumul = df["fragile_legal"].sum()
part_cible = df["target_reel"].mean() * 100
cumul_txt = f"{int(nb_fragiles_legaux_cumul):,}".replace(",", " ")


col1, col2, col3, col4 = st.columns(4)
col1.metric("Clients suivis", f"{nb_clients:,}".replace(",", " "))
col2.metric(
    "Clients signalés par le modèle (dernier mois)",
    f"{int(nb_signaux_ce_mois):,}".replace(",", " "),
    help="Clients que le modèle repère comme susceptibles de devenir fragiles "
         "dans les 3 mois, au dernier mois.",
)
col3.metric(
    "Clients déjà en fragilité légale (dernier mois)",
    f"{int(nb_fragiles_legaux_ce_mois):,}".replace(",", " "),
    help="Clients qui remplissent déjà les critères légaux au dernier mois. "
         f"Cumul sur tous les mois : {cumul_txt} "
         "situations (un client compté une fois par mois concerné).",
)
col4.metric(
    "Part de clients à risque à 3 mois (cible)",
    f"{part_cible:.1f}%".replace(".", ","),
    help="Part des lignes (client × mois, tous mois confondus) où le client "
         "devient fragile dans les 3 mois suivants. Ce n'est pas le recall du modèle.",
)

st.divider()

col_left, col_right = st.columns(2)

with col_left:
    evolution = df.groupby("mois").agg(
        signaux_precoces=("prediction", "sum"),
        incidents_legaux=("fragile_legal", "sum"),
    ).reset_index().rename(columns={
        "signaux_precoces": "Signalés par le modèle",
        "incidents_legaux": "Déjà en fragilité légale",
    })

    fig1 = px.line(
        evolution, x="mois", y=["Signalés par le modèle", "Déjà en fragilité légale"],
        title="Clients signalés par le modèle vs clients en fragilité légale, par mois",
        labels={"value": "Nombre de clients", "mois": "Mois", "variable": ""},
    )
    st.plotly_chart(fig1, use_container_width=True)

with col_right:
    repartition = df_dernier["niveau_vigilance"].value_counts().reindex(
        ["faible", "modere", "eleve", "critique"], fill_value=0
    ).reset_index()
    repartition.columns = ["niveau_vigilance", "count"]

    fig2 = px.bar(
        repartition, x="niveau_vigilance", y="count",
        title=f"Répartition des clients par niveau de vigilance (mois {int(dernier_mois)})",
        labels={"niveau_vigilance": "Niveau", "count": "Nombre de clients"},
        color="niveau_vigilance",
        color_discrete_map={
            "faible": "#1D9E75", "modere": "#C98A2D",
            "eleve": "#B8631E", "critique": "#B33F1E",
        },
    )
    fig2.update_yaxes(rangemode="tozero")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()

st.subheader("Clients à vigilance élevée ou critique")

niveau_filtre = st.multiselect(
    "Filtrer par niveau", ["eleve", "critique"], default=["eleve", "critique"]
)

table = df[df["niveau_vigilance"].isin(niveau_filtre)][
    ["client_id", "mois", "score_vigilance", "niveau_vigilance"]
].sort_values("score_vigilance", ascending=False)

st.dataframe(table, use_container_width=True, hide_index=True)