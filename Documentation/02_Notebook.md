# Notebook 2

Le notebook 2 sert à construire une surface de volatilite implicite et trois smiles à partir des prix de marché des calls.

## Fonctions

- `rank_surface_dates` : classe les dates selon le nombre de calls disponibles pour choisir celle ayant le plus de data
- `rank_smile_candidates` : classe les meilleurs couples `(date, expiration)` autour d'une maturite cible pour choisir un smile
- `estimate_spot_from_parity` : estime le prix du sous-jacent avec la parite call-put
- `call_price` : calcule le prix d'un call avec Black-Scholes
- `call_vega` : calcule la volatilité de Black-Scholes, utile pour Newton-Raphson
- `solve_call_iv_newton` : inverse Black-Scholes pour retrouver la volatilité implicite.
- `build_call_surface` : construit la surface de volatilité implicite pour une date et un taux donné
- `build_smile_slice` : construit un smile pour une date, une maturité avec le taux sans risque correspondant (FED)
- `plot_iv_surface` : trace la surface 3D
- `plot_iv_smile` : trace un smile

## Methodo

La methode utilisée est la suivante :

- on part des prix de marché des calls (mid_price)
- on calcule la maturité avec `T = (expiration - date) / 252`,
- on estime le spot avec la parité call-put,
- on inverse Black-Scholes avec Newton-Raphson pour chaque call,
- on organise les résultats selon :
  - le strike
  - la maturité
  - la moneyness `K / S`
  - la volatilité implicite

## Pourquoi ces dates sont choisies

Le notebook montre d'abord les tableaux de classement.

- pour la surface : on prend la date avec le plus de calls,
- pour les smiles : on prend les couples `(date, expiration)` avec beaucoup de données et une maturité proche de la cible.

L'idee est simple : on veut des graphes lisibles, avec assez de points, et des maturites proches de `1M`, `3M` et `1Y`.

## Ce que le notebook doit te permettre de voir

- pourquoi une date a été retenue,
- quel taux a été utilisé,
- comment la géométrie du marché apparait :
  - en 3D avec la surface
  - en 2D avec les smiles
