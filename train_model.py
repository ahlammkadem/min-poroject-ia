"""
Entraînement du modèle ML - Prédiction du délai de livraison
Projet : MKADEM AHLAIM
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pickle
import os

from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score

# ── 1. Chargement des données ──────────────────────────────────────────────
df = pd.read_csv('dataset_livraison.csv')
print(f"Dataset : {df.shape[0]} lignes, {df.shape[1]} colonnes")
print(f"Valeurs manquantes :\n{df.isnull().sum()}")
print(f"Doublons : {df.duplicated().sum()}")

os.makedirs('static/img', exist_ok=True)

# ── 2. Encodage ────────────────────────────────────────────────────────────
le_cat = LabelEncoder()
le_reg = LabelEncoder()
df['categorie_enc'] = le_cat.fit_transform(df['categorie_produit'])
df['region_enc']    = le_reg.fit_transform(df['region_destination'])

# ── 3. Features / Target ───────────────────────────────────────────────────
features = ['distance_km', 'poids_kg', 'categorie_enc', 'region_enc',
            'priorite', 'nb_articles', 'fragile']
X = df[features]
y = df['delai_jours']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
print(f"\nTrain : {len(X_train)} | Test : {len(X_test)}")

# ── 4. Modèle ──────────────────────────────────────────────────────────────
model = RandomForestRegressor(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
mse  = mean_squared_error(y_test, y_pred)
rmse = np.sqrt(mse)
mae  = mean_absolute_error(y_test, y_pred)
r2   = r2_score(y_test, y_pred)

print(f"\n=== Résultats ===")
print(f"MSE  : {mse:.4f}")
print(f"RMSE : {rmse:.4f}")
print(f"MAE  : {mae:.4f}")
print(f"R²   : {r2:.4f}")

# ── 5. Sauvegarde ──────────────────────────────────────────────────────────
with open('model/model.pkl', 'wb') as f:
    pickle.dump(model, f)
with open('model/le_cat.pkl', 'wb') as f:
    pickle.dump(le_cat, f)
with open('model/le_reg.pkl', 'wb') as f:
    pickle.dump(le_reg, f)

print("\nModèle sauvegardé dans model/")

# ── 6. Visualisations ─────────────────────────────────────────────────────
colors = ['#2563eb', '#16a34a', '#dc2626', '#d97706', '#7c3aed']

# --- Histogramme délais ---
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(df['delai_jours'], bins=12, color='#2563eb', edgecolor='white', alpha=0.85)
ax.set_title('Distribution des délais de livraison', fontsize=14, fontweight='bold')
ax.set_xlabel('Délai (jours)')
ax.set_ylabel('Nombre de commandes')
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()
fig.savefig('static/img/hist_delais.png', dpi=120)
plt.close()

# --- Scatter distance vs délai ---
fig, ax = plt.subplots(figsize=(8, 4))
sc = ax.scatter(df['distance_km'], df['delai_jours'],
                c=df['priorite'], cmap='RdYlGn_r', alpha=0.6, s=25)
plt.colorbar(sc, ax=ax, label='Priorité (0=normal, 2=urgent)')
ax.set_title('Distance vs Délai de livraison', fontsize=14, fontweight='bold')
ax.set_xlabel('Distance (km)')
ax.set_ylabel('Délai (jours)')
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig('static/img/scatter_distance.png', dpi=120)
plt.close()

# --- Boxplot par catégorie ---
fig, ax = plt.subplots(figsize=(9, 4))
cats = df['categorie_produit'].unique()
data_box = [df[df['categorie_produit'] == c]['delai_jours'].values for c in cats]
bp = ax.boxplot(data_box, patch_artist=True, labels=cats)
for patch, color in zip(bp['boxes'], colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
ax.set_title('Délai par catégorie de produit', fontsize=14, fontweight='bold')
ax.set_ylabel('Délai (jours)')
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()
fig.savefig('static/img/boxplot_categorie.png', dpi=120)
plt.close()

# --- Importance des variables ---
importances = model.feature_importances_
feat_names  = ['Distance', 'Poids', 'Catégorie', 'Région', 'Priorité', 'Nb Articles', 'Fragile']
idx = np.argsort(importances)[::-1]
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(range(len(feat_names)), importances[idx],
       color=['#2563eb']*len(feat_names), alpha=0.85, edgecolor='white')
ax.set_xticks(range(len(feat_names)))
ax.set_xticklabels([feat_names[i] for i in idx], rotation=30, ha='right')
ax.set_title('Importance des variables (Random Forest)', fontsize=14, fontweight='bold')
ax.set_ylabel('Importance')
ax.grid(axis='y', alpha=0.3)
fig.tight_layout()
fig.savefig('static/img/feature_importance.png', dpi=120)
plt.close()

# --- Prédit vs Réel ---
fig, ax = plt.subplots(figsize=(6, 6))
ax.scatter(y_test, y_pred, alpha=0.5, color='#2563eb', s=30)
lims = [min(y_test.min(), y_pred.min()), max(y_test.max(), y_pred.max())]
ax.plot(lims, lims, 'r--', lw=2, label='Idéal')
ax.set_xlabel('Valeurs réelles (jours)')
ax.set_ylabel('Prédictions (jours)')
ax.set_title(f'Réel vs Prédit  —  R² = {r2:.3f}', fontsize=13, fontweight='bold')
ax.legend()
ax.grid(alpha=0.3)
fig.tight_layout()
fig.savefig('static/img/pred_vs_real.png', dpi=120)
plt.close()

print("Graphiques sauvegardés dans static/img/")
