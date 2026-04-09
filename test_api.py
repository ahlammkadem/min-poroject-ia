"""
Script de test pour l'API DeliPredict
Projet : MKADEM AHLAIM
"""

import requests
import json

BASE_URL = "http://localhost:5000"

def test_api_info():
    """Test de l'endpoint /api/info"""
    print("\n=== Test 1: API Info ===")
    try:
        response = requests.get(f"{BASE_URL}/api/info")
        if response.status_code == 200:
            print("✓ API Info: SUCCESS")
            print(json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print(f"✗ API Info: FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"✗ API Info: ERROR - {e}")

def test_prediction():
    """Test de l'endpoint /predict"""
    print("\n=== Test 2: Prédiction ===")
    
    test_cases = [
        {
            "name": "Livraison Express Électronique",
            "data": {
                "distance_km": 350,
                "poids_kg": 5.5,
                "categorie_produit": "Électronique",
                "region_destination": "Nord",
                "priorite": 1,
                "nb_articles": 3,
                "fragile": 0
            }
        },
        {
            "name": "Livraison Urgente Fragile",
            "data": {
                "distance_km": 100,
                "poids_kg": 2.0,
                "categorie_produit": "Vêtements",
                "region_destination": "Centre",
                "priorite": 2,
                "nb_articles": 1,
                "fragile": 1
            }
        },
        {
            "name": "Livraison Longue Distance",
            "data": {
                "distance_km": 1200,
                "poids_kg": 35.0,
                "categorie_produit": "Mobilier",
                "region_destination": "Sud",
                "priorite": 0,
                "nb_articles": 5,
                "fragile": 0
            }
        }
    ]
    
    for i, test in enumerate(test_cases, 1):
        print(f"\n--- Test Case {i}: {test['name']} ---")
        try:
            response = requests.post(
                f"{BASE_URL}/predict",
                json=test['data'],
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                result = response.json()
                if result.get('status') == 'success':
                    print(f"✓ Prédiction: SUCCESS")
                    print(f"  Délai prédit: {result['delai_predit_jours']} jour(s)")
                    print(f"  Message: {result['message']}")
                else:
                    print(f"✗ Prédiction: FAILED - {result.get('message')}")
            else:
                print(f"✗ Prédiction: FAILED (Status: {response.status_code})")
                print(f"  Response: {response.text}")
        except Exception as e:
            print(f"✗ Prédiction: ERROR - {e}")

def test_invalid_data():
    """Test avec des données invalides"""
    print("\n=== Test 3: Données Invalides ===")
    
    invalid_data = {
        "distance_km": "invalid",  # Devrait être un nombre
        "poids_kg": 5.5,
        "categorie_produit": "Électronique",
        "region_destination": "Nord",
        "priorite": 1,
        "nb_articles": 3,
        "fragile": 0
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=invalid_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 400:
            print("✓ Validation des erreurs: SUCCESS")
            print(f"  Message d'erreur: {response.json().get('message')}")
        else:
            print(f"✗ Validation des erreurs: FAILED (Expected 400, got {response.status_code})")
    except Exception as e:
        print(f"✗ Validation des erreurs: ERROR - {e}")

def test_missing_fields():
    """Test avec des champs manquants"""
    print("\n=== Test 4: Champs Manquants ===")
    
    incomplete_data = {
        "distance_km": 350,
        "poids_kg": 5.5
        # Champs manquants
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=incomplete_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 400:
            print("✓ Détection des champs manquants: SUCCESS")
            print(f"  Message d'erreur: {response.json().get('message')}")
        else:
            print(f"✗ Détection des champs manquants: FAILED")
    except Exception as e:
        print(f"✗ Détection des champs manquants: ERROR - {e}")

def main():
    print("=" * 60)
    print("TEST DE L'API DELIPREDICT")
    print("=" * 60)
    print("\nAssurez-vous que l'API est en cours d'exécution:")
    print("  python app.py")
    print("\nURL de base:", BASE_URL)
    
    # Vérifier si l'API est accessible
    try:
        response = requests.get(BASE_URL, timeout=2)
        print("\n✓ API accessible")
    except Exception as e:
        print(f"\n✗ API non accessible: {e}")
        print("\nVeuillez démarrer l'API avec: python app.py")
        return
    
    # Exécuter les tests
    test_api_info()
    test_prediction()
    test_invalid_data()
    test_missing_fields()
    
    print("\n" + "=" * 60)
    print("TESTS TERMINÉS")
    print("=" * 60)

if __name__ == "__main__":
    main()
