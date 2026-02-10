import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import seaborn as sns
import matplotlib.pyplot as plt

# Configuration de la page
st.set_page_config(
    page_title="Dashboard Immobilier Marrakech",
    page_icon="🏠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# CSS personnalisé pour un look professionnel
st.markdown("""
    <style>
    .main-header {
        font-size: 42px;
        font-weight: bold;
        color: #1f4788;
        text-align: center;
        margin-bottom: 30px;
    }
    .metric-container {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        border-left: 5px solid #1f4788;
    }
    .insight-box {
        background-color: #e8f4f8;
        padding: 15px;
        border-radius: 5px;
        border-left: 4px solid #2196F3;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Titre principal
st.markdown('<p class="main-header">🏠 Analyse du Marché Immobilier - Marrakech</p>', unsafe_allow_html=True)
st.markdown("**Dashboard Analytique pour l'Optimisation des Investissements Immobiliers**")
st.markdown("---")

# Génération de données fictives (À REMPLACER par tes vraies données)
@st.cache_data
def load_data():
    """
    TODO: Remplacer par le chargement de vraies données
    Options:
    1. Scraping Avito.ma / Mubawab (avec Beautiful Soup)
    2. Dataset Kaggle
    3. API immobilière si disponible
    """
    np.random.seed(42)
    n_properties = 500
    
    quartiers = ['Guéliz', 'Hivernage', 'Massira', 'Agdal', 'Palmeraie', 
                 'Médina', 'Targa', 'Daoudiate', 'Semlalia', 'Route de Casablanca']
    types = ['Appartement', 'Villa', 'Riad', 'Studio']
    
    data = {
        'quartier': np.random.choice(quartiers, n_properties),
        'type': np.random.choice(types, n_properties),
        'surface_m2': np.random.randint(40, 300, n_properties),
        'nb_chambres': np.random.randint(1, 6, n_properties),
        'nb_salles_bain': np.random.randint(1, 4, n_properties),
        'parking': np.random.choice([0, 1], n_properties, p=[0.4, 0.6]),
        'terrasse': np.random.choice([0, 1], n_properties, p=[0.5, 0.5]),
        'piscine': np.random.choice([0, 1], n_properties, p=[0.7, 0.3]),
        'annee_construction': np.random.randint(1990, 2025, n_properties)
    }
    
    df = pd.DataFrame(data)
    
    # Calcul du prix basé sur les caractéristiques (modèle simplifié)
    base_price_per_m2 = {
        'Guéliz': 22000, 'Hivernage': 25000, 'Massira': 8500, 
        'Agdal': 15000, 'Palmeraie': 18000, 'Médina': 12000,
        'Targa': 11000, 'Daoudiate': 9500, 'Semlalia': 10000,
        'Route de Casablanca': 13000
    }
    
    df['prix_m2'] = df['quartier'].map(base_price_per_m2)
    df['prix_m2'] += df['parking'] * 1500 + df['terrasse'] * 1000 + df['piscine'] * 3000
    df['prix_m2'] += np.random.normal(0, 1500, n_properties)  # Variation aléatoire
    
    df['prix_total'] = df['prix_m2'] * df['surface_m2']
    df['prix_total'] = df['prix_total'].round(-3)  # Arrondir aux milliers
    
    # Estimation loyer (4-5% du prix annuel)
    df['loyer_mensuel'] = (df['prix_total'] * 0.045 / 12).round(-2)
    
    # ROI locatif annuel
    df['roi_locatif'] = ((df['loyer_mensuel'] * 12) / df['prix_total'] * 100).round(2)
    
    # Date de publication (simulation)
    df['date_publication'] = pd.date_range(end=datetime.now(), periods=n_properties, freq='D')
    
    return df

# Chargement des données
df = load_data()

# SIDEBAR - Filtres
st.sidebar.header("🔍 Filtres")

# Filtre quartier
quartiers_selected = st.sidebar.multiselect(
    "Quartier",
    options=sorted(df['quartier'].unique()),
    default=sorted(df['quartier'].unique())
)

# Filtre type
types_selected = st.sidebar.multiselect(
    "Type de bien",
    options=sorted(df['type'].unique()),
    default=sorted(df['type'].unique())
)

# Filtre budget
budget_range = st.sidebar.slider(
    "Budget (DH)",
    min_value=int(df['prix_total'].min()),
    max_value=int(df['prix_total'].max()),
    value=(int(df['prix_total'].min()), int(df['prix_total'].max())),
    step=100000,
    format="%d DH"
)

# Filtre surface
surface_range = st.sidebar.slider(
    "Surface (m²)",
    min_value=int(df['surface_m2'].min()),
    max_value=int(df['surface_m2'].max()),
    value=(int(df['surface_m2'].min()), int(df['surface_m2'].max()))
)

# Application des filtres
df_filtered = df[
    (df['quartier'].isin(quartiers_selected)) &
    (df['type'].isin(types_selected)) &
    (df['prix_total'].between(budget_range[0], budget_range[1])) &
    (df['surface_m2'].between(surface_range[0], surface_range[1]))
]

st.sidebar.markdown(f"**{len(df_filtered)} biens** correspondent à vos critères")

# ========================================
# PAGE 1: EXECUTIVE SUMMARY
# ========================================

tab1, tab2, tab3 = st.tabs(["📊 Executive Summary", "🔍 Analyse Approfondie", "🎯 Simulateur de Prix"])

with tab1:
    st.header("📊 Vue d'Ensemble du Marché")
    
    # KPIs principaux
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        prix_median = df_filtered['prix_m2'].median()
        st.metric(
            label="Prix Médian au m²",
            value=f"{prix_median:,.0f} DH",
            delta="↑ 5.2% vs 2024"
        )
    
    with col2:
        quartier_cher = df_filtered.groupby('quartier')['prix_m2'].median().idxmax()
        prix_quartier_cher = df_filtered.groupby('quartier')['prix_m2'].median().max()
        st.metric(
            label="Quartier le Plus Cher",
            value=quartier_cher,
            delta=f"{prix_quartier_cher:,.0f} DH/m²"
        )
    
    with col3:
        roi_moyen = df_filtered['roi_locatif'].mean()
        st.metric(
            label="ROI Locatif Moyen",
            value=f"{roi_moyen:.2f}%",
            delta="Rentabilité annuelle"
        )
    
    with col4:
        nb_biens = len(df_filtered)
        st.metric(
            label="Biens Disponibles",
            value=f"{nb_biens:,}",
            delta="Sur le marché"
        )
    
    st.markdown("---")
    
    # Business Insights
    st.markdown("### 💡 Insights Clés")
    
    # Top opportunité
    df_opportunite = df_filtered.groupby('quartier').agg({
        'prix_m2': 'median',
        'roi_locatif': 'mean'
    }).sort_values('roi_locatif', ascending=False)
    
    meilleur_quartier = df_opportunite.index[0]
    meilleur_roi = df_opportunite.iloc[0]['roi_locatif']
    
    st.markdown(f"""
    <div class="insight-box">
    <b>🎯 Meilleure Opportunité d'Investissement:</b><br>
    Le quartier <b>{meilleur_quartier}</b> offre le meilleur ROI locatif ({meilleur_roi:.2f}% annuel) 
    tout en restant accessible financièrement.
    </div>
    """, unsafe_allow_html=True)
    
    # Tendance parking
    impact_parking = df_filtered.groupby('parking')['prix_m2'].median()
    diff_parking = ((impact_parking[1] - impact_parking[0]) / impact_parking[0] * 100)
    
    st.markdown(f"""
    <div class="insight-box">
    <b>🚗 Impact des Équipements:</b><br>
    Un parking augmente le prix au m² de <b>{diff_parking:.1f}%</b> en moyenne. 
    ROI optimal pour les investisseurs cherchant à maximiser la valeur de revente.
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Visualisations principales
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📍 Prix Médian par Quartier")
        prix_quartier = df_filtered.groupby('quartier')['prix_m2'].median().sort_values(ascending=True)
        
        fig_quartier = px.bar(
            x=prix_quartier.values,
            y=prix_quartier.index,
            orientation='h',
            labels={'x': 'Prix au m² (DH)', 'y': 'Quartier'},
            color=prix_quartier.values,
            color_continuous_scale='Blues'
        )
        fig_quartier.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_quartier, use_container_width=True)
    
    with col2:
        st.subheader("🏆 Top 5 - Meilleur ROI Locatif")
        top_roi = df_filtered.groupby('quartier')['roi_locatif'].mean().sort_values(ascending=False).head(5)
        
        fig_roi = px.bar(
            x=top_roi.values,
            y=top_roi.index,
            orientation='h',
            labels={'x': 'ROI Locatif (%)', 'y': 'Quartier'},
            color=top_roi.values,
            color_continuous_scale='Greens'
        )
        fig_roi.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_roi, use_container_width=True)
    
    # Distribution des prix
    st.subheader("📈 Distribution des Prix au m²")
    fig_dist = px.histogram(
        df_filtered,
        x='prix_m2',
        nbins=30,
        labels={'prix_m2': 'Prix au m² (DH)'},
        color_discrete_sequence=['#1f4788']
    )
    fig_dist.update_layout(showlegend=False)
    st.plotly_chart(fig_dist, use_container_width=True)

# ========================================
# PAGE 2: ANALYSE APPROFONDIE
# ========================================

with tab2:
    st.header("🔍 Analyse Détaillée")
    
    # Scatterplot Prix vs Surface
    st.subheader("💰 Relation Prix Total vs Surface")
    
    fig_scatter = px.scatter(
        df_filtered,
        x='surface_m2',
        y='prix_total',
        color='quartier',
        size='nb_chambres',
        hover_data=['type', 'parking', 'terrasse', 'prix_m2'],
        labels={
            'surface_m2': 'Surface (m²)',
            'prix_total': 'Prix Total (DH)',
            'quartier': 'Quartier'
        },
        trendline="ols"
    )
    fig_scatter.update_layout(height=500)
    st.plotly_chart(fig_scatter, use_container_width=True)
    
    st.markdown("---")
    
    # Boxplots par quartier
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Distribution Prix par Quartier")
        fig_box = px.box(
            df_filtered,
            x='quartier',
            y='prix_total',
            color='quartier',
            labels={'prix_total': 'Prix Total (DH)', 'quartier': 'Quartier'}
        )
        fig_box.update_layout(showlegend=False, height=400)
        fig_box.update_xaxes(tickangle=45)
        st.plotly_chart(fig_box, use_container_width=True)
    
    with col2:
        st.subheader("🏠 Prix Moyen par Type de Bien")
        prix_type = df_filtered.groupby('type')['prix_total'].mean().sort_values(ascending=False)
        
        fig_type = px.bar(
            x=prix_type.index,
            y=prix_type.values,
            labels={'x': 'Type', 'y': 'Prix Moyen (DH)'},
            color=prix_type.values,
            color_continuous_scale='Viridis'
        )
        fig_type.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_type, use_container_width=True)
    
    # Heatmap corrélation
    st.subheader("🔥 Facteurs Influençant le Prix")
    
    numeric_cols = ['surface_m2', 'nb_chambres', 'nb_salles_bain', 'parking', 
                    'terrasse', 'piscine', 'prix_m2', 'prix_total']
    corr_matrix = df_filtered[numeric_cols].corr()
    
    fig_corr, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', center=0, ax=ax)
    st.pyplot(fig_corr)
    
    # Impact des équipements
    st.markdown("---")
    st.subheader("⚡ Impact des Équipements sur le Prix")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        impact_parking = df_filtered.groupby('parking')['prix_m2'].median()
        diff_p = ((impact_parking[1] - impact_parking[0]) / impact_parking[0] * 100) if 1 in impact_parking.index else 0
        st.metric("Parking", f"+{diff_p:.1f}%", delta="Augmentation prix/m²")
    
    with col2:
        impact_terrasse = df_filtered.groupby('terrasse')['prix_m2'].median()
        diff_t = ((impact_terrasse[1] - impact_terrasse[0]) / impact_terrasse[0] * 100) if 1 in impact_terrasse.index else 0
        st.metric("Terrasse", f"+{diff_t:.1f}%", delta="Augmentation prix/m²")
    
    with col3:
        impact_piscine = df_filtered.groupby('piscine')['prix_m2'].median()
        diff_pi = ((impact_piscine[1] - impact_piscine[0]) / impact_piscine[0] * 100) if 1 in impact_piscine.index else 0
        st.metric("Piscine", f"+{diff_pi:.1f}%", delta="Augmentation prix/m²")

# ========================================
# PAGE 3: SIMULATEUR DE PRIX
# ========================================

with tab3:
    st.header("🎯 Simulateur de Prix - Estimation Automatique")
    st.markdown("Estimez le prix de marché de votre bien immobilier")
    
    col1, col2 = st.columns(2)
    
    with col1:
        sim_quartier = st.selectbox("Quartier", sorted(df['quartier'].unique()))
        sim_type = st.selectbox("Type de bien", sorted(df['type'].unique()))
        sim_surface = st.number_input("Surface (m²)", min_value=30, max_value=500, value=100)
        sim_chambres = st.number_input("Nombre de chambres", min_value=1, max_value=10, value=2)
    
    with col2:
        sim_parking = st.checkbox("Parking", value=True)
        sim_terrasse = st.checkbox("Terrasse", value=False)
        sim_piscine = st.checkbox("Piscine", value=False)
        sim_annee = st.number_input("Année de construction", min_value=1950, max_value=2025, value=2020)
    
    if st.button("🔮 Estimer le Prix", type="primary"):
        # Modèle simple de prédiction (À AMÉLIORER avec ML)
        base_price_per_m2 = {
            'Guéliz': 22000, 'Hivernage': 25000, 'Massira': 8500,
            'Agdal': 15000, 'Palmeraie': 18000, 'Médina': 12000,
            'Targa': 11000, 'Daoudiate': 9500, 'Semlalia': 10000,
            'Route de Casablanca': 13000
        }
        
        prix_estime_m2 = base_price_per_m2.get(sim_quartier, 15000)
        prix_estime_m2 += sim_parking * 1500
        prix_estime_m2 += sim_terrasse * 1000
        prix_estime_m2 += sim_piscine * 3000
        
        prix_estime_total = prix_estime_m2 * sim_surface
        
        # Intervalle de confiance (±15%)
        prix_min = prix_estime_total * 0.85
        prix_max = prix_estime_total * 1.15
        
        st.markdown("---")
        st.subheader("📊 Résultats de l'Estimation")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric(
                "Prix Estimé",
                f"{prix_estime_total:,.0f} DH",
                delta=f"{prix_estime_m2:,.0f} DH/m²"
            )
        
        with col2:
            st.metric(
                "Fourchette Basse",
                f"{prix_min:,.0f} DH",
                delta="-15%"
            )
        
        with col3:
            st.metric(
                "Fourchette Haute",
                f"{prix_max:,.0f} DH",
                delta="+15%"
            )
        
        # Comparaison marché
        quartier_median = df[df['quartier'] == sim_quartier]['prix_m2'].median()
        diff_marche = ((prix_estime_m2 - quartier_median) / quartier_median * 100)
        
        st.markdown("---")
        st.markdown("### 💡 Recommandations")
        
        if diff_marche > 10:
            st.warning(f"⚠️ Votre bien est estimé **{diff_marche:.1f}% au-dessus** du prix médian du quartier ({quartier_median:,.0f} DH/m²). Pour vendre rapidement, considérez un ajustement de prix.")
        elif diff_marche < -10:
            st.success(f"✅ Excellente opportunité ! Votre bien est **{abs(diff_marche):.1f}% en-dessous** du prix médian du marché. Potentiel de forte plus-value.")
        else:
            st.info(f"ℹ️ Votre bien est aligné avec le marché du quartier ({quartier_median:,.0f} DH/m²). Prix compétitif.")
        
        # Estimation loyer et ROI
        loyer_estime = (prix_estime_total * 0.045 / 12)
        roi_estime = (loyer_estime * 12 / prix_estime_total * 100)
        
        st.markdown("### 💰 Potentiel Locatif")
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Loyer Mensuel Estimé", f"{loyer_estime:,.0f} DH")
        
        with col2:
            st.metric("ROI Locatif Annuel", f"{roi_estime:.2f}%")

# ========================================
# FOOTER
# ========================================

st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: #666; padding: 20px;'>
    <p><b>Dashboard Immobilier Marrakech</b></p>
    <p>Développé par <b>Wiame El Hernoussi</b> | EMSI 2025</p>
    <p>📧 wiameelhernoussi@gmail.com | 🔗 <a href='https://github.com/Wiameelhernoussi'>GitHub</a></p>
    </div>
""", unsafe_allow_html=True)

# TODO Liste pour améliorer le dashboard:
"""
PROCHAINES ÉTAPES:

1. DONNÉES RÉELLES:
   - Scraper Avito.ma avec BeautifulSoup/Scrapy
   - Ou utiliser un dataset Kaggle immobilier Maroc
   - Ou créer un CSV avec 50-100 vraies annonces manuellement

2. MACHINE LEARNING:
   - Ajouter un vrai modèle de prédiction (Random Forest, XGBoost)
   - Feature engineering avancé
   - Cross-validation et métriques de performance

3. VISUALISATIONS AVANCÉES:
   - Carte interactive de Marrakech avec Folium/Plotly
   - Time series des prix (évolution temporelle)
   - Clustering des quartiers similaires

4. FONCTIONNALITÉS BUSINESS:
   - Alertes email pour nouvelles opportunités
   - Export PDF des analyses
   - Comparateur de biens

5. DÉPLOIEMENT:
   - Déployer sur Streamlit Cloud (gratuit)
   - Partager le lien sur LinkedIn
   - Ajouter Google Analytics pour tracking
"""
