/**
 * main.js — DeliPredict Frontend
 * Projet : MKADEM AHLAIM - Prédiction du délai de livraison
 */

async function predict() {
  // Récupération des valeurs du formulaire
  const data = {
    distance_km:        document.getElementById('distance_km').value,
    poids_kg:           document.getElementById('poids_kg').value,
    categorie_produit:  document.getElementById('categorie_produit').value,
    region_destination: document.getElementById('region_destination').value,
    priorite:           document.getElementById('priorite').value,
    nb_articles:        document.getElementById('nb_articles').value,
    fragile:            document.getElementById('fragile').checked ? 1 : 0
  };

  // Validation simple
  if (!data.distance_km || !data.poids_kg || !data.nb_articles) {
    showError('Veuillez remplir tous les champs obligatoires.');
    return;
  }

  // UI : chargement
  const btn     = document.getElementById('btnPredict');
  const btnText = document.getElementById('btnText');
  const btnLoad = document.getElementById('btnLoader');
  btn.disabled   = true;
  btnText.style.display = 'none';
  btnLoad.style.display = 'block';
  hideError();
  hideResult();

  try {
    const response = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data)
    });

    const result = await response.json();

    if (result.status === 'success') {
      showResult(result);
    } else {
      showError(result.message || 'Erreur lors de la prédiction.');
    }

  } catch (err) {
    showError('Impossible de contacter le serveur. Vérifiez que Flask est en cours d\'exécution.');
  } finally {
    btn.disabled  = false;
    btnText.style.display = 'block';
    btnLoad.style.display = 'none';
  }
}

function showResult(result) {
  const days    = result.delai_predit_jours;
  const inputs  = result.inputs;

  // Affichage des jours
  document.getElementById('resultDays').textContent = days;

  // Badge selon la durée
  const badge = document.getElementById('resultBadge');
  if (days <= 2) {
    badge.textContent = '⚡ Livraison Rapide';
    badge.className   = 'result-badge badge-fast';
  } else if (days <= 5) {
    badge.textContent = '📦 Livraison Standard';
    badge.className   = 'result-badge badge-medium';
  } else {
    badge.textContent = '🐢 Livraison Longue';
    badge.className   = 'result-badge badge-slow';
  }

  // Détails
  const detailsEl = document.getElementById('resultDetails');
  const fields = [
    { label: 'Distance',    val: inputs.distance_km + ' km' },
    { label: 'Poids',       val: inputs.poids_kg + ' kg' },
    { label: 'Catégorie',   val: inputs.categorie },
    { label: 'Région',      val: inputs.region },
    { label: 'Priorité',    val: inputs.priorite },
    { label: 'Articles',    val: inputs.nb_articles },
    { label: 'Fragile',     val: inputs.fragile },
  ];
  detailsEl.innerHTML = fields.map(f => `
    <div class="detail-item">
      <div class="di-label">${f.label}</div>
      <div class="di-val">${f.val}</div>
    </div>
  `).join('');

  // Barre de progression (1 → 14 jours)
  const pct = Math.min(100, Math.round((days / 14) * 100));
  setTimeout(() => {
    document.getElementById('resultBar').style.width = pct + '%';
  }, 80);

  document.getElementById('resultCard').style.display = 'block';
  document.getElementById('resultCard').scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function hideResult() {
  document.getElementById('resultCard').style.display = 'none';
  document.getElementById('resultBar').style.width = '0%';
}

function showError(msg) {
  document.getElementById('errorMsg').textContent = msg;
  document.getElementById('errorCard').style.display = 'flex';
}

function hideError() {
  document.getElementById('errorCard').style.display = 'none';
}

// Permettre la soumission avec Entrée
document.addEventListener('keydown', e => {
  if (e.key === 'Enter') predict();
});
