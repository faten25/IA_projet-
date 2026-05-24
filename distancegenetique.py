import sys
import random
import matplotlib.pyplot as plt

from PyQt5.QtWidgets import (
    QApplication, QWidget, QPushButton, QComboBox,
    QSpinBox, QLineEdit, QLabel, QHBoxLayout, QVBoxLayout
)

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


# =========================
# Fonctions de base
# =========================

def calculerDistance(ville1, ville2):
    x1, y1 = ville1
    x2, y2 = ville2
    return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5


def calculerCout(individu, distances):
    """
    Calcule le coût total d'un cycle complet :
    ville 1 -> ville 2 -> ... -> dernière ville -> première ville
    """
    if len(individu) < 2:
        return float('inf')

    cout_total = 0

    for i in range(len(individu) - 1):
        ville1 = individu[i]
        ville2 = individu[i + 1]

        if ville1 in distances and ville2 in distances[ville1]:
            cout_total += distances[ville1][ville2]
        else:
            return float('inf')

    # Retour à la ville de départ
    ville1 = individu[-1]
    ville2 = individu[0]

    if ville1 in distances and ville2 in distances[ville1]:
        cout_total += distances[ville1][ville2]
    else:
        return float('inf')

    return cout_total


# =========================
# Algorithme génétique
# =========================

def initialiserPopulation(n_villes, taillepopulation):
    pop = []
    for _ in range(taillepopulation):
        individu = random.sample(range(n_villes), n_villes)
        pop.append(individu)
    return pop


def trierPopulationParCout(pop, distances):
    return sorted(pop, key=lambda individu: calculerCout(individu, distances))


def selection(pop, t_meilleur, distances):
    pop_tries = trierPopulationParCout(pop, distances)
    return pop_tries[:t_meilleur]


def croisement(parent1, parent2):
    """
    Croisement de type 'ordre partiel simple'
    qui respecte la permutation des villes.
    """
    n = len(parent1)
    debut, fin = sorted(random.sample(range(n), 2))

    enfant = [-1] * n

    # Copier une partie du parent1
    for i in range(debut, fin + 1):
        enfant[i] = parent1[i]

    # Compléter avec l'ordre du parent2
    pos = 0
    for ville in parent2:
        if ville not in enfant:
            while enfant[pos] != -1:
                pos += 1
            enfant[pos] = ville

    return enfant


def mutation(individu):
    i, j = random.sample(range(len(individu)), 2)
    individu[i], individu[j] = individu[j], individu[i]
    return individu


def genererNouvelleGeneration(meilleur, enfants, taillepopulation, n_villes):
    nouvelle_population = meilleur + enfants

    # Compléter pour garder une taille constante
    while len(nouvelle_population) < taillepopulation:
        nouvelle_population.append(random.sample(range(n_villes), n_villes))

    return nouvelle_population[:taillepopulation]


def init(villes, distances):
    if len(villes) < 3:
        print("Il faut au moins 3 villes.")
        return []

    taillepopulation = 20 * len(villes)
    pop = initialiserPopulation(len(villes), taillepopulation)

    t_meilleur = max(2, int(15 * len(pop) / 100))
    t_mutation = 0.05

    conv = False
    cmp = 0
    meilleur_cout = float('inf')
    max_generations = 200
    generation = 0

    while not conv and generation < max_generations:
        # Trier la population
        pop = trierPopulationParCout(pop, distances)

        # Sélection
        meilleur = selection(pop, t_meilleur, distances)

        # Génération des enfants
        enfants = []
        while len(enfants) < (taillepopulation - len(meilleur)):
            parent1, parent2 = random.sample(meilleur, 2)
            enfant = croisement(parent1, parent2)

            if random.random() < t_mutation:
                enfant = mutation(enfant)

            enfants.append(enfant)

        # Nouvelle génération
        pop = genererNouvelleGeneration(meilleur, enfants, taillepopulation, len(villes))

        # Trier à nouveau pour évaluer le meilleur
        pop = trierPopulationParCout(pop, distances)
        cout_gen = calculerCout(pop[0], distances)

        print(f"Génération {generation + 1} - meilleur coût : {cout_gen}")

        if cout_gen == meilleur_cout:
            cmp += 1
        else:
            cmp = 0
            meilleur_cout = cout_gen

        if cmp >= 10:
            conv = True

        generation += 1

    # Supprimer les doublons
    population_unique = []
    for individu in pop:
        if individu not in population_unique:
            population_unique.append(individu)

    print("Fin de l'algorithme")
    for i, ind in enumerate(population_unique[:10]):
        print(f"Individu {i} : {ind} | coût = {calculerCout(ind, distances)}")

    return population_unique


# =========================
# Affichage du trajet final
# =========================

def tracerVoyage(meilleur_solution, villes):
    x = [villes[i][0] for i in meilleur_solution]
    y = [villes[i][1] for i in meilleur_solution]

    # Retour au point de départ
    x.append(villes[meilleur_solution[0]][0])
    y.append(villes[meilleur_solution[0]][1])

    plt.figure(figsize=(10, 6))
    plt.plot(x, y, marker='o', linestyle='-')
    plt.scatter(x, y)
    plt.title("Trajet optimal du voyageur de commerce")
    plt.xlabel("X")
    plt.ylabel("Y")
    plt.grid(True)
    plt.show()


# =========================
# Interface graphique
# =========================

class GrapheWidget(QWidget):
    def __init__(self):
        super().__init__()

        self.villes = []
        self.distances = {}

        self.initUi()

    def initUi(self):
        self.setWindowTitle("Créateur de graphe de villes")
        self.setStyleSheet("""
            QWidget {
                background-color: #3e2723;
                color: white;
                font-size: 14px;
            }

            QLineEdit, QComboBox, QSpinBox {
                background-color: #5d4037;
                color: white;
                border: 1px solid #8d6e63;
                padding: 4px;
            }

            QPushButton {
                background-color: #6d4c41;
                color: white;
                border-radius: 5px;
                padding: 6px;
            }

            QPushButton:hover {
                background-color: #8d6e63;
            }
        """)

        layout = QVBoxLayout()

        # Coordonnées manuelles
        coord_layout = QHBoxLayout()
        self.x_input = QLineEdit()
        self.y_input = QLineEdit()
        self.add_random_btn = QPushButton("Ajouter aléatoirement")
        self.add_city_btn = QPushButton("Ajouter la ville")

        coord_layout.addWidget(QLabel("x:"))
        coord_layout.addWidget(self.x_input)
        coord_layout.addWidget(QLabel("y:"))
        coord_layout.addWidget(self.y_input)
        coord_layout.addWidget(self.add_random_btn)
        coord_layout.addWidget(self.add_city_btn)

        layout.addLayout(coord_layout)

        # Ajout de chemins
        self.combo_ville1 = QComboBox()
        self.combo_ville2 = QComboBox()
        self.cost_input = QSpinBox()
        self.cost_input.setRange(1, 100)
        self.add_path_btn = QPushButton("Ajouter le chemin")

        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("Ville 1:"))
        path_layout.addWidget(self.combo_ville1)
        path_layout.addWidget(QLabel("Ville 2:"))
        path_layout.addWidget(self.combo_ville2)
        path_layout.addWidget(QLabel("Coût:"))
        path_layout.addWidget(self.cost_input)
        path_layout.addWidget(self.add_path_btn)

        layout.addLayout(path_layout)

        # Canvas matplotlib
        self.canvas = FigureCanvas(Figure(figsize=(5, 4)))
        self.ax = self.canvas.figure.add_subplot(111)
        layout.addWidget(self.canvas)

        # Bouton solution
        self.show_solution_btn = QPushButton("Afficher le chemin optimal")
        layout.addWidget(self.show_solution_btn)

        self.setLayout(layout)

        # Connexions
        self.add_city_btn.clicked.connect(self.ajouterVille)
        self.add_random_btn.clicked.connect(self.ajouterVilleAleatoire)
        self.add_path_btn.clicked.connect(self.ajouterChemin)
        self.show_solution_btn.clicked.connect(self.afficherSolution)

    def ajouterVille(self):
        try:
            x = float(self.x_input.text())
            y = float(self.y_input.text())

            self.villes.append((x, y))
            self.distances[len(self.villes) - 1] = {}

            self.MAJCombos()
            self.redessiner()

        except ValueError:
            print("Les coordonnées ne sont pas valides.")

    def ajouterVilleAleatoire(self):
        x = random.uniform(0, 100)
        y = random.uniform(0, 100)

        self.villes.append((x, y))
        self.distances[len(self.villes) - 1] = {}

        self.MAJCombos()
        self.redessiner()

    def ajouterChemin(self):
        ville1 = self.combo_ville1.currentIndex()
        ville2 = self.combo_ville2.currentIndex()
        cout = self.cost_input.value()

        if ville1 == ville2:
            print("Impossible de relier une ville à elle-même.")
            return

        if ville1 not in self.distances:
            self.distances[ville1] = {}
        if ville2 not in self.distances:
            self.distances[ville2] = {}

        # Graphe non orienté : on ajoute dans les deux sens
        self.distances[ville1][ville2] = cout
        self.distances[ville2][ville1] = cout

        self.redessiner()

    def MAJCombos(self):
        self.combo_ville1.clear()
        self.combo_ville2.clear()

        for i in range(len(self.villes)):
            self.combo_ville1.addItem(f"Ville {i}")
            self.combo_ville2.addItem(f"Ville {i}")

    def redessiner(self):
        self.ax.clear()

        # Affichage des villes
        for i, (x, y) in enumerate(self.villes):
            self.ax.plot(x, y, 'bo')
            self.ax.text(x + 0.5, y + 0.5, f"{i}", fontsize=9)

        # Affichage des chemins
        deja_trace = set()
        for i in self.distances:
            for j in self.distances[i]:
                if (j, i) in deja_trace:
                    continue

                x1, y1 = self.villes[i]
                x2, y2 = self.villes[j]

                self.ax.plot([x1, x2], [y1, y2], 'k-')
                xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
                self.ax.text(xm, ym, f"{self.distances[i][j]}", color='red', fontsize=8)

                deja_trace.add((i, j))

        self.ax.set_title("Graphe des villes")
        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, 100)
        self.canvas.draw()

    def fitness(self, solution):
        return calculerCout(solution, self.distances)

    def afficherSolution(self):
        if len(self.villes) < 3:
            print("Ajoute au moins 3 villes.")
            return

        if not self.grapheComplet():
            print("Le graphe n'est pas complet : certaines villes ne sont pas reliées.")
            print("Pour une bonne démo, relie toutes les villes entre elles.")
            return

        meilleur_solutions = init(self.villes, self.distances)

        if not meilleur_solutions:
            print("Aucune solution trouvée.")
            return

        meilleur_solution = min(meilleur_solutions, key=lambda s: self.fitness(s))
        meilleur_fitness = self.fitness(meilleur_solution)

        print("Meilleure solution trouvée :", meilleur_solution)
        print("Coût total :", meilleur_fitness)

        tracerVoyage(meilleur_solution, self.villes)

    def grapheComplet(self):
        n = len(self.villes)
        for i in range(n):
            for j in range(n):
                if i != j:
                    if i not in self.distances or j not in self.distances[i]:
                        return False
        return True


# =========================
# Lancement
# =========================

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = GrapheWidget()
    window.show()
    sys.exit(app.exec())
