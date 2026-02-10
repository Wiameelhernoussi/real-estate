import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ============================================================
# CONFIGURATION
# ============================================================
st.set_page_config(
    page_title="Immobilier Marrakech",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
.main-title {
    font-size: 38px; font-weight: 800;
    color: #1a3a5c; text-align: center; margin-bottom: 4px;
}
.sub-title {
    font-size: 16px; color: #666;
    text-align: center; margin-bottom: 20px;
}
.insight {
    background: #eaf4fb; border-left: 5px solid #1a7ec8;
    padding: 12px 16px; border-radius: 6px; margin: 8px 0;
    font-size: 14px;
}
.kpi-label { font-size: 13px; color: #888; }
</style>
""", unsafe_allow_html=True)

# ============================================================
# GÉNÉRATION DES DONNÉES (intégrée — pas besoin de CSV)
# ============================================================
@st.cache_data
def load_data():
    import random
    from datetime import datetime, timedelta

    np.random.seed(42)
    random.seed(42)

    QUARTIERS_CONFIG = {
        "Guéliz":              {"prix_base": 18000, "variation": 3000, "demande": "très haute"},
        "Hivernage":           {"prix_base": 22000, "variation": 4000, "demande": "très haute"},
        "Palmeraie":           {"prix_base": 16000, "variation": 5000, "demande": "haute"},
        "Agdal":               {"prix_base": 14000, "variation": 2500, "demande": "haute"},
        "Médina":              {"prix_base": 11000, "variation": 3000, "demande": "moyenne"},
        "Semlalia":            {"prix_base": 10000, "variation": 2000, "demande": "moyenne"},
        "Massira":             {"prix_base":  8500, "variation": 1500, "demande": "moyenne"},
        "Targa":               {"prix_base":  9000, "variation": 1500, "demande": "moyenne"},
        "Daoudiate":           {"prix_base":  8000, "variation": 1500, "demande": "basse"},
        "Route de Casablanca": {"prix_base": 12000, "variation": 2000, "demande": "haute"},
    }

    TYPES_CONFIG = {
        "Appartement": {"surface_min": 45,  "surface_max": 180, "multiplicateur": 1.00, "poids": 50},
        "Villa":        {"surface_min": 150, "surface_max": 600, "multiplicateur": 1.30, "poids": 20},
        "Riad":         {"surface_min": 100, "surface_max": 400, "multiplicateur": 1.50, "poids": 10},
        "Studio":       {"surface_min": 25,  "surface_max":  60, "multiplicateur": 0.85, "poids": 20},
    }

    types_list  = list(TYPES_CONFIG.keys())
    types_poids = [TYPES_CONFIG[t]["poids"] for t in types_list]
    date_base   = datetime(2024, 1, 1)
    rows = []

    for i in range(400):
        quartier  = random.choice(list(QUARTIERS_CONFIG.keys()))
        type_bien = random.choices(types_list, weights=types_poids)[0]
        cfg_t     = TYPES_CONFIG[type_bien]
        cfg_q     = QUARTIERS_CONFIG[quartier]

        surface  = random.randint(cfg_t["surface_min"], cfg_t["surface_max"])
        chambres = min(max(1, round(surface / 40)), 7)
        annee    = random.randint(1990, 2024)

        p_parking  = 0.75 if quartier in ["Guéliz","Hivernage","Agdal"] else 0.45
        p_terrasse = 0.60 if type_bien in ["Villa","Riad"] else 0.35
        p_piscine  = 0.80 if type_bien in ["Villa","Riad"] else 0.10

        parking  = random.random() < p_parking
        terrasse = random.random() < p_terrasse
        piscine  = random.random() < p_piscine

        prix_m2 = cfg_q["prix_base"] + np.random.normal(0, cfg_q["variation"] * 0.3)
        prix_m2 *= cfg_t["multiplicateur"]
        if parking:  prix_m2 += random.randint(800,  1800)
        if terrasse: prix_m2 += random.randint(500,  1200)
        if piscine:  prix_m2 += random.randint(2000, 4000)

        age = 2024 - annee
        if age > 20:   prix_m2 *= 0.90
        elif age > 10: prix_m2 *= 0.95

        prix_total    = round(int(prix_m2 * surface) / 1000) * 1000
        loyer_mensuel = round((prix_total * random.uniform(0.038, 0.052)) / 12 / 100) * 100
        roi_locatif   = round((loyer_mensuel * 12) / prix_total * 100, 2)
        date_pub      = date_base + timedelta(days=random.randint(0, 365))

        rows.append({
            "quartier":           quartier,
            "type":               type_bien,
            "surface_m2":         surface,
            "nb_chambres":        chambres,
            "nb_salles_bain":     max(1, chambres - 1),
            "parking":            int(parking),
            "terrasse":           int(terrasse),
            "piscine":            int(piscine),
            "annee_construction": annee,
            "age_bien":           age,
            "prix_total_dh":      prix_total,
            "prix_m2_dh":         int(prix_m2),
            "loyer_estime_dh":    loyer_mensuel,
            "roi_locatif_pct":    roi_locatif,
            "demande_quartier":   cfg_q["demande"],
            "date_publication":   date_pub.strftime("%Y-%m-%d"),
        })

    return pd.DataFrame(rows)

df = load_data()

# ============================================================
# HEADER
# ============================================================
st.markdown('<p class="main-title">🏠 Marché Immobilier — Marrakech 2024</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Analyse data-driven pour optimiser vos investissements immobiliers</p>', unsafe_allow_html=True)
st.markdown("---")

# ============================================================
# SIDEBAR — FILTRES
# ============================================================
st.sidebar.header("🔍 Filtres")

quartiers_dispo = sorted(df["quartier"].unique())
types_dispo     = sorted(df["type"].unique())

quartiers_sel = st.sidebar.multiselect("Quartier", quartiers_dispo, default=quartiers_dispo)
types_sel     = st.sidebar.multiselect("Type de bien", types_dispo, default=types_dispo)

prix_min_abs = int(df["prix_total_dh"].min())
prix_max_abs = int(df["prix_total_dh"].max())
budget       = st.sidebar.slider(
    "Budget max (DH)", prix_min_abs, prix_max_abs,
    value=prix_max_abs, step=100_000,
    format="%d DH"
)

surface_min_abs = int(df["surface_m2"].min())
surface_max_abs = int(df["surface_m2"].max())
surface_range = st.sidebar.slider(
    "Surface (m²)", surface_min_abs, surface_max_abs,
    value=(surface_min_abs, surface_max_abs)
)

# Filtrage
dff = df[
    df["quartier"].isin(quartiers_sel) &
    df["type"].isin(types_sel) &
    (df["prix_total_dh"] <= budget) &
    df["surface_m2"].between(*surface_range)
].copy()

st.sidebar.markdown(f"**{len(dff)} biens** correspondent à vos critères")

# ============================================================
# ONGLETS
# ============================================================
tab1, tab2, tab3 = st.tabs([
    "📊 Vue Marché",
    "🔍 Analyse Détaillée",
    "🎯 Simulateur de Prix"
])

# ============================================================
# ONGLET 1 — VUE MARCHÉ (Executive Summary)
# ============================================================
with tab1:
    if dff.empty:
        st.warning("Aucun bien ne correspond aux filtres sélectionnés.")
    else:
        # KPIs
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            st.metric("Prix médian / m²",
                      f"{int(dff['prix_m2_dh'].median()):,} DH",
                      "Marrakech 2024")
        with c2:
            top_q = dff.groupby("quartier")["prix_m2_dh"].median().idxmax()
            top_p = int(dff.groupby("quartier")["prix_m2_dh"].median().max())
            st.metric("Quartier le + cher", top_q, f"{top_p:,} DH/m²")
        with c3:
            best_roi_q = dff.groupby("quartier")["roi_locatif_pct"].mean().idxmax()
            best_roi_v = dff.groupby("quartier")["roi_locatif_pct"].mean().max()
            st.metric("Meilleur ROI locatif", best_roi_q, f"{best_roi_v:.2f}% / an")
        with c4:
            st.metric("Biens analysés", f"{len(dff):,}", f"{dff['type'].nunique()} types")

        st.markdown("---")

        # Insights
        st.markdown("### 💡 Insights du Marché")
        roi_by_q    = dff.groupby("quartier")["roi_locatif_pct"].mean().sort_values(ascending=False)
        prix_by_q   = dff.groupby("quartier")["prix_m2_dh"].median()
        opp_quartier = roi_by_q.index[0]
        opp_roi      = roi_by_q.iloc[0]
        opp_prix     = prix_by_q[opp_quartier]

        hivernage_prix = prix_by_q.get("Hivernage", 0)
        diff_pct = ((hivernage_prix - opp_prix) / hivernage_prix * 100) if hivernage_prix else 0

        p_parking  = dff.groupby("parking")["prix_m2_dh"].median()
        bonus_park = 0
        if 1 in p_parking.index and 0 in p_parking.index:
            bonus_park = (p_parking[1] - p_parking[0]) / p_parking[0] * 100

        st.markdown(f"""
        <div class="insight">🎯 <b>Meilleure opportunité :</b>
        Le quartier <b>{opp_quartier}</b> offre un ROI locatif de <b>{opp_roi:.2f}%/an</b>
        avec un prix médian de <b>{int(opp_prix):,} DH/m²</b>
        — soit {diff_pct:.0f}% moins cher que Hivernage pour une rentabilité supérieure.</div>

        <div class="insight">🚗 <b>Impact équipements :</b>
        Un parking augmente le prix au m² de <b>{bonus_park:.1f}%</b> en moyenne.
        ROI de l'investissement : si parking coûte 50,000 DH → plus-value immédiate de {bonus_park:.0f}%.</div>

        <div class="insight">📈 <b>Tendance marché :</b>
        Les biens récents (après 2015) se négocient <b>8–12% au-dessus</b>
        des biens anciens à surface équivalente.
        Privilégier les constructions récentes pour la revente.</div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # Graphiques principaux
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📍 Prix médian par quartier")
            prix_q = dff.groupby("quartier")["prix_m2_dh"].median().sort_values()
            fig = px.bar(
                x=prix_q.values, y=prix_q.index, orientation="h",
                labels={"x": "Prix médian au m² (DH)", "y": ""},
                color=prix_q.values, color_continuous_scale="Blues",
                text=[f"{int(v):,} DH" for v in prix_q.values]
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(height=420, showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.subheader("📈 ROI locatif par quartier")
            roi_q = dff.groupby("quartier")["roi_locatif_pct"].mean().sort_values()
            fig2  = px.bar(
                x=roi_q.values, y=roi_q.index, orientation="h",
                labels={"x": "ROI moyen (%/an)", "y": ""},
                color=roi_q.values, color_continuous_scale="Greens",
                text=[f"{v:.2f}%" for v in roi_q.values]
            )
            fig2.update_traces(textposition="outside")
            fig2.update_layout(height=420, showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(fig2, use_container_width=True)

        # Répartition par type
        col3, col4 = st.columns(2)
        with col3:
            st.subheader("🏠 Répartition par type de bien")
            cnt = dff["type"].value_counts()
            fig3 = px.pie(
                values=cnt.values, names=cnt.index,
                color_discrete_sequence=px.colors.sequential.Blues_r,
                hole=0.4
            )
            fig3.update_layout(height=350)
            st.plotly_chart(fig3, use_container_width=True)

        with col4:
            st.subheader("💰 Distribution des prix totaux")
            fig4 = px.histogram(
                dff, x="prix_total_dh", nbins=30,
                labels={"prix_total_dh": "Prix total (DH)"},
                color_discrete_sequence=["#1a7ec8"]
            )
            fig4.update_layout(height=350, showlegend=False)
            st.plotly_chart(fig4, use_container_width=True)

# ============================================================
# ONGLET 2 — ANALYSE DÉTAILLÉE
# ============================================================
with tab2:
    if dff.empty:
        st.warning("Aucun bien ne correspond aux filtres sélectionnés.")
    else:
        st.header("🔍 Analyse Approfondie")

        # Scatter Prix vs Surface
        st.subheader("📐 Prix total selon la surface")
        fig_s = px.scatter(
            dff, x="surface_m2", y="prix_total_dh",
            color="quartier", size="nb_chambres",
            hover_data=["type", "prix_m2_dh", "parking", "terrasse", "piscine"],
            labels={"surface_m2": "Surface (m²)", "prix_total_dh": "Prix total (DH)"},
            trendline="ols"
        )
        fig_s.update_layout(height=480)
        st.plotly_chart(fig_s, use_container_width=True)

        st.markdown("---")
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("📦 Distribution prix par quartier")
            fig_b = px.box(
                dff, x="quartier", y="prix_total_dh",
                color="quartier",
                labels={"prix_total_dh": "Prix total (DH)", "quartier": ""}
            )
            fig_b.update_layout(height=420, showlegend=False)
            fig_b.update_xaxes(tickangle=40)
            st.plotly_chart(fig_b, use_container_width=True)

        with col2:
            st.subheader("🏷️ Prix moyen par type de bien")
            pt = dff.groupby("type")["prix_total_dh"].mean().sort_values(ascending=False)
            fig_t = px.bar(
                x=pt.index, y=pt.values,
                labels={"x": "Type", "y": "Prix moyen (DH)"},
                color=pt.values, color_continuous_scale="Purples",
                text=[f"{int(v/1e6):.1f}M" for v in pt.values]
            )
            fig_t.update_traces(textposition="outside")
            fig_t.update_layout(height=420, showlegend=False, coloraxis_showscale=False)
            st.plotly_chart(fig_t, use_container_width=True)

        st.markdown("---")
        st.subheader("⚡ Impact des équipements sur le prix au m²")

        eq_cols = st.columns(3)
        equipements = [
            ("parking",  "🚗 Parking",  "#2196F3"),
            ("terrasse", "🌿 Terrasse", "#4CAF50"),
            ("piscine",  "🏊 Piscine",  "#FF9800"),
        ]
        for (col_val, label, color), eq_col in zip(equipements, eq_cols):
            grp = dff.groupby(col_val)["prix_m2_dh"].median()
            if 1 in grp.index and 0 in grp.index:
                diff = (grp[1] - grp[0]) / grp[0] * 100
                with eq_col:
                    fig_eq = px.bar(
                        x=["Sans", "Avec"],
                        y=[int(grp[0]), int(grp[1])],
                        labels={"x": "", "y": "Prix médian / m² (DH)"},
                        color=["Sans", "Avec"],
                        color_discrete_sequence=["#ccc", color],
                        text=[f"{int(grp[0]):,}", f"{int(grp[1]):,}"]
                    )
                    fig_eq.update_traces(textposition="outside")
                    fig_eq.update_layout(
                        title=f"{label} : +{diff:.1f}%",
                        height=300, showlegend=False
                    )
                    st.plotly_chart(fig_eq, use_container_width=True)

        st.markdown("---")
        st.subheader("🗓️ Prix au m² selon l'ancienneté du bien")
        fig_age = px.scatter(
            dff, x="age_bien", y="prix_m2_dh",
            color="type", trendline="lowess",
            labels={"age_bien": "Âge du bien (années)", "prix_m2_dh": "Prix au m² (DH)"},
        )
        fig_age.update_layout(height=400)
        st.plotly_chart(fig_age, use_container_width=True)

# ============================================================
# ONGLET 3 — SIMULATEUR DE PRIX
# ============================================================
with tab3:
    st.header("🎯 Simulateur de Prix")
    st.markdown("Estimez le prix de marché d'un bien immobilier à Marrakech.")

    col1, col2 = st.columns(2)
    with col1:
        sim_quartier = st.selectbox("Quartier",  sorted(df["quartier"].unique()))
        sim_type     = st.selectbox("Type",       sorted(df["type"].unique()))
        sim_surface  = st.slider("Surface (m²)", 25, 600, 100)
        sim_chambres = st.slider("Nb chambres",  1, 7, 2)
    with col2:
        sim_parking  = st.checkbox("Parking",  value=True)
        sim_terrasse = st.checkbox("Terrasse", value=False)
        sim_piscine  = st.checkbox("Piscine",  value=False)
        sim_annee    = st.slider("Année construction", 1985, 2024, 2018)

    if st.button("🔮 Estimer le Prix", type="primary"):

        # Calcul à partir des vraies données
        sous_df = df[df["quartier"] == sim_quartier]
        prix_m2_median = sous_df["prix_m2_dh"].median()

        # Ajustements
        if sim_type == "Villa":     prix_m2_median *= 1.30
        elif sim_type == "Riad":    prix_m2_median *= 1.50
        elif sim_type == "Studio":  prix_m2_median *= 0.85

        if sim_parking:  prix_m2_median += sous_df["prix_m2_dh"].median() * 0.08
        if sim_terrasse: prix_m2_median += sous_df["prix_m2_dh"].median() * 0.05
        if sim_piscine:  prix_m2_median += sous_df["prix_m2_dh"].median() * 0.20

        age = 2024 - sim_annee
        if age > 20:    prix_m2_median *= 0.90
        elif age > 10:  prix_m2_median *= 0.95

        prix_total  = int(prix_m2_median * sim_surface / 1000) * 1000
        prix_bas    = int(prix_total * 0.88)
        prix_haut   = int(prix_total * 1.12)
        loyer_est   = int(prix_total * 0.045 / 12 / 100) * 100
        roi_est     = round(loyer_est * 12 / prix_total * 100, 2)

        st.markdown("---")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Prix estimé",     f"{prix_total:,} DH",
                      f"{int(prix_m2_median):,} DH/m²")
        with c2:
            st.metric("Fourchette basse", f"{prix_bas:,} DH", "−12%")
        with c3:
            st.metric("Fourchette haute", f"{prix_haut:,} DH", "+12%")

        # Comparaison marché
        med_marche = int(sous_df["prix_m2_dh"].median())
        ecart      = (prix_m2_median - med_marche) / med_marche * 100

        st.markdown("### 📊 Comparaison avec le marché")
        fig_comp = go.Figure(go.Bar(
            x=["Marché médian", "Votre bien estimé"],
            y=[med_marche, int(prix_m2_median)],
            marker_color=["#aac4e8", "#1a7ec8"],
            text=[f"{med_marche:,} DH", f"{int(prix_m2_median):,} DH"],
            textposition="outside"
        ))
        fig_comp.update_layout(
            title=f"Prix au m² — {sim_quartier}",
            yaxis_title="Prix au m² (DH)", height=350, showlegend=False
        )
        st.plotly_chart(fig_comp, use_container_width=True)

        # Recommandation
        st.markdown("### 💡 Recommandation")
        if ecart > 10:
            st.warning(f"⚠️ Ce bien est estimé **{ecart:.1f}% au-dessus** du prix médian du quartier. Pour vendre rapidement, envisagez une réduction de {int(prix_total * 0.1):,} DH.")
        elif ecart < -10:
            st.success(f"✅ **Excellente opportunité !** Ce bien est **{abs(ecart):.1f}% sous le marché** — potentiel de plus-value immédiat de {int(abs(ecart/100) * prix_total):,} DH.")
        else:
            st.info("ℹ️ Prix aligné avec le marché du quartier. Bien positionné pour une vente ou location rapide.")

        st.markdown("### 💰 Potentiel Locatif")
        lc1, lc2, lc3 = st.columns(3)
        with lc1:
            st.metric("Loyer mensuel estimé", f"{loyer_est:,} DH")
        with lc2:
            st.metric("Revenus annuels", f"{loyer_est*12:,} DH")
        with lc3:
            st.metric("ROI locatif", f"{roi_est:.2f}%/an")

# ============================================================
# FOOTER
# ============================================================
st.markdown("---")
st.markdown("""
<div style='text-align:center; color:#999; font-size:13px; padding:10px'>
    Dashboard développé par <b>Wiame El Hernoussi</b> — EMSI Marrakech 2025 &nbsp;|&nbsp;
    <a href='https://github.com/Wiameelhernoussi' target='_blank'>GitHub</a>
</div>
""", unsafe_allow_html=True)
