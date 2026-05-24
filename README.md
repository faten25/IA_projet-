# Résolution du Problème du Voyageur de Commerce (TSP) - Algorithme Génétique

Une application interactive en Python permettant de simuler et de résoudre le problème du Voyageur de Commerce (TSP) à l'aide d'un Algorithme Génétique. Ce projet intègre une interface graphique utilisateur (GUI) permettant de placer des villes de manière dynamique et d'observer la convergence de l'algorithme vers le chemin le plus court.

## Le Problème du Voyageur de Commerce

L'objectif du problème est de trouver le cycle le plus court qui passe exactement une seule fois par chaque ville d'une liste donnée et revient à la ville de départ. C'est un problème d'optimisation combinatoire NP-difficile très connu en informatique.

## Fonctionnalités de l'Application

* **Algorithme Génétique Évolutif :** Génération d'une population initiale de chemins, calcul de la fonction de performance (*fitness* basée sur la distance Euclidienne totale), sélection, croisement et mutation pour converger vers la solution optimale.
* **Interface Graphique Interactive (GUI) :** Conçue avec PyQt pour ajouter des villes de manière dynamique à l'aide de coordonnées (X, Y).
* **Visualisation Graphique en Temps Réel :** Intégration de Matplotlib dans l'interface pour tracer instantanément le graphe des villes et le tracé du parcours optimisé trouvé par l'algorithme.
* **Matrice de Distances Réelles :** Calcul rigoureux du coût et des distances entre chaque paire de nœuds pour s'assurer que le graphe est complet avant de lancer la recherche.
* **Langage :** Python 3
* **Interfaces Graphiques :** PyQt5 / PyQt6
* **Tracés Visuels :** Matplotlib

## Structure du Dépôt

```text
TSP-Genetic-Algorithm-Python/
├── distancegenetique.py       # Code principal de l'application (version PyQt5 / Matplotlib)
├── distancevillegenetique.py  # Variante de l'application adaptée pour PyQt6
├── test.py                    # Script utilitaire de test pour l'environnement Matplotlib
├── teste.py                   # Script de vérification graphique
└── README.md                  # Présentation et documentation du projet
