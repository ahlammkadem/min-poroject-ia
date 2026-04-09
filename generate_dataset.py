"""
Génération du dataset simulé pour la prédiction du délai de livraison
Projet : MKADEM AHLAIM - API ML de prédiction du délai de livraison
"""

import pandas as pd
import numpy as np

np.random.seed(42)
n = 500

categories = ['Électronique', 'Vêtements', 'Alimentaire', 'Mobilier', 'Livres']
regions = ['Nord', 'Sud', 'Est', 'Ouest', 'Centre']

data = {
    'distance_km': np.random.randint(10, 1500, n),
    'poids_kg': np.round(np.random.uniform(0.1, 50.0, n), 2),
    'categorie_produit': np.random.choice(categories, n),
    'region_destination': np.random.choice(regions, n),
    'priorite': np.random.choice([0, 1, 2], n),  # 0=normal, 1=express, 2=urgent
    'nb_articles': np.random.randint(1, 20, n),
    'fragile': np.random.choice([0, 1], n),
}

df = pd.DataFrame(data)

# Calcul du délai réaliste
df['delai_jours'] = (
    1 +
    (df['distance_km'] / 300).astype(int) +
    (df['poids_kg'] / 20).astype(int) +
    df['fragile'] * 1 +
    df['nb_articles'] // 10 -
    df['priorite'] * 1 +
    np.random.randint(0, 3, n)
).clip(1, 14)

df.to_csv('dataset_livraison.csv', index=False)
print(f"Dataset créé : {n} lignes")
print(df.head())
print(df.describe())
