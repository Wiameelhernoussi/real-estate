import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)

# ============================================================
# DONNÉES RÉALISTES BASÉES SUR LE VRAI MARCHÉ MARRAKECH 2024
# ============================================================

# Prix réels au m² par quartier (source : Avito/Mubawab 2024)
QUARTIERS_CONFIG = {
    "Guéliz":              {"prix_base": 18000, "variation": 3000, "demande": "très haute"},
    "Hivernage":           {"prix_base": 22000, "variation": 4000, "demande": "très haute"},
    "Palmeraie":           {"prix_base": 16000, "variation": 5000, "demande": "haute"},
    "Agdal":               {"prix_base": 14000, "variation": 2500, "demande": "haute"},
    "Médina":              {"prix_base": 11000, "variation": 3000, "demande": "moyenne"},
    "Semlalia":            {"prix_base": 10000, "variation": 2000, "demande": "moyenne"},
    "Massira":             {"prix_base": 8500,  "variation": 1500, "demande": "moyenne"},
    "Targa":               {"prix_base": 9000,  "variation": 1500, "demande": "moyenne"},
    "Daoudiate":           {"prix_base": 8000,  "variation": 1500, "demande": "basse"},
    "Route de Casablanca": {"prix_base": 12000, "variation": 2000, "demande": "haute"},
}

TYPES_CONFIG = {
    "Appartement": {"surface_min": 45,  "surface_max": 180, "multiplicateur": 1.0,  "poids": 50},
    "Villa":        {"surface_min": 150, "surface_max": 600, "multiplicateur": 1.3,  "poids": 20},
    "Riad":         {"surface_min": 100, "surface_max": 400, "multiplicateur": 1.5,  "poids": 10},
    "Studio":       {"surface_min": 25,  "surface_max": 60,  "multiplicateur": 0.85, "poids": 20},
}

VILLES_PROCHES = ["Marrakech", "Marrakech", "Marrakech", "Marrakech", "Marrakech"]

TITRES_TEMPLATES = {
    "Appartement": [
        "Bel appartement {chambres} ch à {quartier}",
        "Appartement moderne {surface}m² {quartier}",
        "Appartement {etage} étage {quartier} avec {extra}",
        "À vendre appartement {chambres} pièces {quartier}",
    ],
    "Villa": [
        "Villa de luxe {surface}m² {quartier}",
        "Magnifique villa avec piscine {quartier}",
        "Villa {chambres} chambres {quartier} {extra}",
        "Belle villa moderne à {quartier}",
    ],
    "Riad": [
        "Riad authentique {surface}m² Médina",
        "Riad rénové avec {extra} {quartier}",
        "Sublime riad {chambres} chambres {quartier}",
    ],
    "Studio": [
        "Studio meublé {surface}m² {quartier}",
        "Joli studio {quartier} proche commodités",
        "Studio moderne {surface}m² {quartier}",
    ]
}

def generer_titre(type_bien, quartier, surface, chambres, a_piscine, a_terrasse):
    templates = TITRES_TEMPLATES.get(type_bien, TITRES_TEMPLATES["Appartement"])
    template = random.choice(templates)
    etages = ["2ème", "3ème", "4ème", "1er", "rez-de-chaussée"]
    extras = []
    if a_piscine:
        extras.append("piscine")
    if a_terrasse:
        extras.append("terrasse")
    extra = " et ".join(extras) if extras else "vue dégagée"
    return template.format(
        chambres=chambres,
        quartier=quartier,
        surface=surface,
        etage=random.choice(etages),
        extra=extra
    )

def calculer_prix(quartier, type_bien, surface, chambres, parking, terrasse, piscine, annee):
    config_q = QUARTIERS_CONFIG[quartier]
    config_t = TYPES_CONFIG[type_bien]

    # Prix de base au m²
    prix_m2 = config_q["prix_base"] + np.random.normal(0, config_q["variation"] * 0.3)

    # Multiplicateur selon type
    prix_m2 *= config_t["multiplicateur"]

    # Bonus équipements
    if parking:  prix_m2 += random.randint(800, 1800)
    if terrasse: prix_m2 += random.randint(500, 1200)
    if piscine:  prix_m2 += random.randint(2000, 4000)

    # Malus ancienneté
    age = 2024 - annee
    if age > 20:   prix_m2 *= 0.90
    elif age > 10: prix_m2 *= 0.95

    # Prix total
    prix_total = prix_m2 * surface

    # Arrondir au millier
    prix_total = round(prix_total / 1000) * 1000
    prix_m2    = round(prix_m2)

    return int(prix_total), int(prix_m2)

# ============================================================
# GÉNÉRATION DU DATASET
# ============================================================

print("🏠 Génération du dataset immobilier Marrakech...")

rows = []
types_list   = list(TYPES_CONFIG.keys())
types_poids  = [TYPES_CONFIG[t]["poids"] for t in types_list]
date_base    = datetime(2024, 1, 1)

for i in range(400):
    quartier  = random.choice(list(QUARTIERS_CONFIG.keys()))
    type_bien = random.choices(types_list, weights=types_poids)[0]
    config_t  = TYPES_CONFIG[type_bien]

    surface   = random.randint(config_t["surface_min"], config_t["surface_max"])
    chambres  = min(max(1, round(surface / 40)), 7)
    sdb       = max(1, chambres - 1)
    annee     = random.randint(1990, 2024)

    # Probabilités équipements (selon quartier et type)
    p_parking  = 0.75 if quartier in ["Guéliz", "Hivernage", "Agdal"] else 0.45
    p_terrasse = 0.60 if type_bien in ["Villa", "Riad"]                else 0.35
    p_piscine  = 0.80 if type_bien in ["Villa", "Riad"]                else 0.10

    parking  = random.random() < p_parking
    terrasse = random.random() < p_terrasse
    piscine  = random.random() < p_piscine
    meuble   = random.random() < 0.3

    prix_total, prix_m2 = calculer_prix(
        quartier, type_bien, surface, chambres,
        parking, terrasse, piscine, annee
    )

    loyer_mensuel = round((prix_total * random.uniform(0.038, 0.052)) / 12 / 100) * 100
    roi_locatif   = round((loyer_mensuel * 12) / prix_total * 100, 2)

    date_pub      = date_base + timedelta(days=random.randint(0, 365))
    titre         = generer_titre(type_bien, quartier, surface, chambres, piscine, terrasse)

    rows.append({
        "id":               i + 1,
        "titre":            titre,
        "quartier":         quartier,
        "type":             type_bien,
        "surface_m2":       surface,
        "nb_chambres":      chambres,
        "nb_salles_bain":   sdb,
        "parking":          int(parking),
        "terrasse":         int(terrasse),
        "piscine":          int(piscine),
        "meuble":           int(meuble),
        "annee_construction": annee,
        "age_bien":         2024 - annee,
        "prix_total_dh":    prix_total,
        "prix_m2_dh":       prix_m2,
        "loyer_estime_dh":  loyer_mensuel,
        "roi_locatif_pct":  roi_locatif,
        "demande_quartier": QUARTIERS_CONFIG[quartier]["demande"],
        "date_publication": date_pub.strftime("%Y-%m-%d"),
        "ville":            "Marrakech",
    })

df = pd.DataFrame(rows)

# ============================================================
# STATISTIQUES DU DATASET GÉNÉRÉ
# ============================================================

print("\n✅ Dataset généré avec succès !")
print(f"📊 {len(df)} annonces immobilières")
print(f"📍 {df['quartier'].nunique()} quartiers")
print(f"🏠 Types : {df['type'].value_counts().to_dict()}")
print(f"\n💰 Prix au m² :")
print(f"   Min    : {df['prix_m2_dh'].min():,} DH")
print(f"   Médian : {df['prix_m2_dh'].median():,} DH")
print(f"   Max    : {df['prix_m2_dh'].max():,} DH")
print(f"\n🏡 Surface :")
print(f"   Min    : {df['surface_m2'].min()} m²")
print(f"   Médian : {df['surface_m2'].median()} m²")
print(f"   Max    : {df['surface_m2'].max()} m²")
print(f"\n📈 ROI locatif moyen : {df['roi_locatif_pct'].mean():.2f}%")
print(f"\n📋 Aperçu des données :")
print(df[['quartier','type','surface_m2','prix_total_dh','prix_m2_dh','roi_locatif_pct']].head(10).to_string(index=False))

# ============================================================
# SAUVEGARDE
# ============================================================

df.to_csv("marrakech_immobilier.csv", index=False, encoding="utf-8-sig")
print(f"\n💾 Fichier sauvegardé : marrakech_immobilier.csv")
print("🚀 Tu peux maintenant lancer le dashboard !")
