# AG TSP Maarif (Casablanca)

Projet complet d'Algorithme Genetique (AG) pour un TSP de 20 points GPS reels de l'agglomeration Maarif. Interface multi-quadrants (PyQt5 + Tkinter) avec convergence, plan cartesien et carte Folium.

## Fonctionnalites
- TSP a 20 points GPS (lat/lon) avec matrice de distance Haversine
- ORSM (Optimization Routing System Model): chargement points, couts, export
- AG avec selection, crossover OX/PMX, mutation swap/inversion
- Interface 4 quadrants (PyQt5 + Tkinter integre)
- Carte Folium integree (QWebEngine si dispo) + export HTML
- Export des resultats en JSON/CSV

## Arborescence
```
benhraa/
  main.py
  requirements.txt
  README.md
  app/
    core/
      ga.py
      geo.py
      orsm.py
      tsp.py
    ui/
      qt_main.py
      tkinter_panel.py
      plots.py
      map_view.py
  data/
    points.csv
  outputs/
```

## Installation
```bash
pip install -r requirements.txt
```

## Lancer
```bash
python main.py
```

## Utilisation
- Q1: regler les hyperparametres et lancer/stop/reset/export
- Q2: courbe de convergence (distance vs generation)
- Q3: plan cartesien de la route
- Q4: carte Folium (fichier HTML genere dans outputs/)

## Export
Le bouton Export Results genere:
- `outputs/results_YYYYMMDD_HHMMSS.json`
- `outputs/results_YYYYMMDD_HHMMSS.csv`

## Notes
- PyQtWebEngine est optionnel: si non installe, le bouton "Open in Browser" ouvre la carte.
- Les points GPS sont fournis dans `data/points.csv` (exemples realistes Maarif).

## Debug
Vous pouvez changer le seed dans Q1 pour reproduire les resultats.
