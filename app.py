"""
API Flask - Prédiction du délai de livraison
Projet : MKADEM AHLAIM
"""

from flask import Flask, request, jsonify, render_template
import pickle
import numpy as np
import os

app = Flask(__name__)

# Chargement du modèle et encodeurs
BASE = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(BASE, 'model', 'model.pkl'), 'rb') as f:
    model = pickle.load(f)
with open(os.path.join(BASE, 'model', 'le_cat.pkl'), 'rb') as f:
    le_cat = pickle.load(f)
with open(os.path.join(BASE, 'model', 'le_reg.pkl'), 'rb') as f:
    le_reg = pickle.load(f)


@app.route('/')
def index():
    return render_template('index.html',
                           categories=list(le_cat.classes_),
                           regions=list(le_reg.classes_))


@app.route('/predict', methods=['POST'])
def predict():
    """Endpoint de prédiction — accepte JSON ou formulaire HTML."""
    try:
        if request.is_json:
            data = request.get_json()
        else:
            data = request.form.to_dict()

        # Validation et conversion
        distance_km   = float(data['distance_km'])
        poids_kg      = float(data['poids_kg'])
        categorie     = str(data['categorie_produit'])
        region        = str(data['region_destination'])
        priorite      = int(data['priorite'])
        nb_articles   = int(data['nb_articles'])
        fragile       = int(data['fragile'])

        # Encodage
        cat_enc = le_cat.transform([categorie])[0]
        reg_enc = le_reg.transform([region])[0]

        X = np.array([[distance_km, poids_kg, cat_enc, reg_enc,
                       priorite, nb_articles, fragile]])

        prediction = round(float(model.predict(X)[0]), 1)
        prediction = max(1, int(round(prediction)))

        response = {
            'status': 'success',
            'delai_predit_jours': prediction,
            'message': f'Délai estimé : {prediction} jour(s)',
            'inputs': {
                'distance_km': distance_km,
                'poids_kg': poids_kg,
                'categorie': categorie,
                'region': region,
                'priorite': ['Normal', 'Express', 'Urgent'][priorite],
                'nb_articles': nb_articles,
                'fragile': 'Oui' if fragile else 'Non'
            }
        }
        return jsonify(response)

    except KeyError as e:
        return jsonify({'status': 'error', 'message': f'Champ manquant : {e}'}), 400
    except ValueError as e:
        return jsonify({'status': 'error', 'message': f'Valeur invalide : {e}'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/info', methods=['GET'])
def info():
    return jsonify({
        'projet': 'API ML - Prédiction du délai de livraison',
        'auteur': 'MKADEM AHLAIM',
        'version': '1.0',
        'modele': 'Random Forest Regressor',
        'categories': list(le_cat.classes_),
        'regions': list(le_reg.classes_),
        'endpoint_prediction': '/predict  [POST]',
        'champs_requis': ['distance_km', 'poids_kg', 'categorie_produit',
                          'region_destination', 'priorite', 'nb_articles', 'fragile']
    })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
