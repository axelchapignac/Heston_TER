# Notebook 1

## But

Le notebook 1 sert à charger les donnees brutes d'options puis à construire un dataset propre, simple et exploitable pour la suite.

## Fonctions

- `load_latest_option_file` : charge le fichier JSON d'options SPY disponible dans `Data/raw/sp500`.
- `flatten_option_days` : transforme la structure JSON en un seul tableau pandas.
- `prepare_option_data` : nettoie les colonnes utiles, calcule le `mid_price` et la `maturity`, puis retire les observations invalides.
- `summarize_option_data` : donne un resume rapide du dataset.

## Methodo

Le nettoyage suit cette logique :

- convertir les colonnes utiles en nombres et dates,
- calculer le prix de marché avec `mid_price = (bid + ask) / 2`,
- calculer la maturité avec `maturity = (expiration - date) / 252`,
- supprimer les lignes inutilisables :
  - `ask < bid`
  - `mid_price <= 0`
  - `maturity <= 0`