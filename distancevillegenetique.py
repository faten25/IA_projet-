import sys
import random
import matplotlib.pyplot as plt
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton, QComboBox, QSpinBox, QLineEdit, QLabel, QHBoxLayout
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure 

# Définition des villes (coordonnées) et des distances (coût de passage entre chaque paire de villes)
villes = []

#i: {j: random.randint(1, 10) for j in range(len(villes))} for i in range(len(villes))

# distances entre les villes (valeurs aléatoires entre 1 et 10)
distances = {}

# Fonction pour calculer la distance entre deux villes
def calculerDistance(ville1, ville2):
    x1, y1 = ville1
    x2, y2 = ville2
    return ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5

# Fonction pour calculer le coût total d'un individu
def calculerCout(individu, distances):
    cout_total = 0
    for i in range(len(individu) - 1):
        ville1 = individu[i]
        ville2 = individu[i + 1]
        
        # Vérifier si le chemin existe dans les deux directions
        if ville1 in distances and ville2 in distances[ville1]:
            cout_total += distances[ville1][ville2]  # Poids entre les villes
        else:
            print(f"Chemin manquant entre {ville1} et {ville2}")
            return float('inf')  # Retourner un coût infini si le chemin est manquant
    return cout_total

# 1. Initialiser une population avec des individus aléatoires
def initialiserPopulation(n_villes, taillepopulation):
    pop = []
    for _ in range(taillepopulation):  # Initialisation de la population avec 20 * nb_villes individus
        individu = random.sample(range(n_villes), n_villes)  # Permutation des indices des villes
        pop.append(individu)
    return pop

def trierPopulationParCout(pop, distances):
    pop_triee = pop[:]  # Créer une copie de la population
    for i in range(len(pop_triee)):
        for j in range(i + 1, len(pop_triee)):
            # Comparer les coûts des individus en appelant calculer_cout
            if calculerCout(pop_triee[i], distances) > calculerCout(pop_triee[j], distances):
                # Échanger les individus si le coût de population_triee[i] est plus élevé que population_triee[j]
                pop_triee[i], pop_triee[j] = pop_triee[j], pop_triee[i]
                
    return pop_triee

# Fonction de sélection des meilleurs individus (élite)
def selection(pop, t_meilleur, distances):
    # Trier la population par coût (sans modifier l'original)
    pop_tries = trierPopulationParCout(pop, distances)
    # Sélectionner les meilleurs individus (les 30 premiers)
    meilleur = pop_tries[:t_meilleur]
    return meilleur

# 3. Croisement (crossover) entre deux individus
def croisement(parent1, parent2):
    # Choisir un point de croisemente
    point_croisement = random.randint(1, len(parent1) - 1)

    # Créer l'enfant en prenant la première partie du parent1 jusqu'au point de croisement
    enfant = parent1[:point_croisement]

    # Ajouter les villes du parent2 à l'enfant, en évitant les doublons
    for ville in parent2[point_croisement:]:
        if ville not in enfant:
            enfant.append(ville)

    # Compléter avec les villes restantes du parent1 si nécessaire (celles qui manquent dans l'enfant)
    for ville in parent1:
        if ville not in enfant:
            enfant.append(ville)

    return enfant

# 4. Mutation d'un individu
def mutation(individu):
    # Choisir deux indices aléatoires
    i, j = random.sample(range(len(individu)), 2)
    # Échanger les villes à ces indices
    individu[i], individu[j] = individu[j], individu[i]
    return individu

def genererNouvelleGeneration(pop, meilleur, enfants):
    # Remplacer la population par l'élite + les enfants croisés
    pop[:] = meilleur + enfants
    return pop

def init(villes, distances):
    # 1. Initialiser une population aléatoire
    taillepopulation = 20 * len(villes)
    pop = initialiserPopulation(len(villes), taillepopulation)
    t_meilleur = int(15 * len(pop) / 100)
    t_mutation = 0.05
    conv = False
    cmp = 0
    meilleur_cout = float('inf')
    # 2. Initialiser une boucle pour les générations
    while conv == False:
        # 3. Sélectionner l'élite
        meilleur = selection(pop, t_meilleur,distances)

        # 4. Générer des enfants croisés et mutés
        enfants = []
        parents_disponibles = meilleur[:]
        random.shuffle(parents_disponibles)
        for _ in range(len(meilleur) // 2 - len(meilleur) % 2):
            parent1, parent2 = parents_disponibles.pop(), parents_disponibles.pop()
            enfant = croisement(parent1, parent2)
            if round(random.random(), 2) < t_mutation:
                enfant = mutation(enfant)
            enfants.append(enfant)

        # 5. Remplacer la population par l'élite et les nouveaux enfants
        genererNouvelleGeneration(pop, meilleur, enfants)

        print(f"population : {pop}")
        cout_gen = calculerCout(pop[0], distances)  # le meilleur car trié
        if cout_gen == meilleur_cout:
            cmp += 1
        else:
            cmp = 0
            meilleur_cout = cout_gen

        if cmp >= 10:  # si on stagne pendant 10 générations
            conv = True
    population_unique = []
    for individu in pop:
        if individu not in population_unique:
            population_unique.append(individu)
        
    # Remplacer la population par la population unique
    pop = population_unique
    for i, ind in enumerate(pop):
        print(f"individu cout : {calculerCout(pop[i], distances)}")
    print('fin')
    return pop

#villes = [(31.78123435252327, 91.94256004877622),(7.787622518724202, 57.4537397222941),(61.28608957883927, 7.149239789047601),(79.03299724099755, 10.794687216316623),(3.78123435252327, 9.94256004877622),(74.787622518724202, 5.4537397222941),(6.28608957883927, 7.149239789047601),(7.03299724099755, 10.794687216316623)]
#dico = {i: {j: random.randint(1, 10) for j in range(len(villes))} for i in range(len(villes))}
#print(init(villes, dico))

# Tracer le voyage optimal
def tracerVoyage(meilleur_solution, villes):
    x = [villes[i][0] for i in meilleur_solution]
    y = [villes[i][1] for i in meilleur_solution]
    x.append(villes[meilleur_solution[0]][0])
    y.append(villes[meilleur_solution[0]][1])
    
    plt.figure(figsize=(10, 6))
    plt.plot(x, y, marker='o', linestyle='-', color='b')
    plt.scatter(x, y, color='r')
    plt.title("Trajet optimal du voyageur de commerce")
    plt.xlabel("Latitude")
    plt.ylabel("Longitude")
    plt.show()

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


        # Matplotlib Canvas
        self.canvas = FigureCanvas(Figure(figsize=(5, 4)))
        self.ax = self.canvas.figure.add_subplot(111)
        layout.addWidget(self.canvas)

        # Bouton pour calculer et afficher le meilleur chemin
        self.show_solution_btn = QPushButton("Afficher le chemin optimal")
        layout.addWidget(self.show_solution_btn)
        self.setLayout(layout)

        # Connect actions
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
            print("les coordonnées ne sont pas valides")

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

        # Ajouter les villes au dictionnaire si elles n'existent pas encore
        if ville1 != ville2:
            if ville1 not in self.distances:
                self.distances[ville1] = {}
            if ville2 not in self.distances:
                self.distances[ville2] = {}
            
            # Ajouter le chemin dans les deux sens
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

        for i, (x, y) in enumerate(self.villes):
            self.ax.plot(x, y, 'bo')
            self.ax.text(x + 0.5, y + 0.5, f"{i}", fontsize=9)

        for i in self.distances:
            for j in self.distances[i]:
                x1, y1 = self.villes[i]
                x2, y2 = self.villes[j]
                self.ax.plot([x1, x2], [y1, y2], 'k-')
                xm, ym = (x1 + x2) / 2, (y1 + y2) / 2
                self.ax.text(xm, ym, f"{self.distances[i][j]}", color='red', fontsize=8)

        self.ax.set_title("Graphe des villes")
        self.ax.set_xlim(0, 100)
        self.ax.set_ylim(0, 100)
        self.canvas.draw()

    def afficherSolution(self):
        meilleur_solutions = init(self.villes, self.distances)
        
        # Initialiser la meilleure solution et sa fitness
        meilleur_solution = meilleur_solutions[0]
        meilleur_fitness = self.fitness(meilleur_solution)
        
        # Parcourir les autres solutions pour trouver la meilleure
        for solution in meilleur_solutions[1:]:
            current_fitness = self.fitness(solution)
            if current_fitness < meilleur_fitness:  # On suppose que plus la fitness est basse, meilleure est la solution
                meilleur_solution = solution
                meilleur_fitness = current_fitness
        
        # Afficher la meilleure solution trouvée
        tracerVoyage(meilleur_solution, self.villes)
    
    def fitness(self, solution):
        distance_totale = 0
        for i in range(len(solution) - 1):
            ville_depart = solution[i]
            ville_arrivee = solution[i + 1]

            # Vérification que les indices existent dans la matrice
            if ville_depart < len(self.distances) and ville_arrivee < len(self.distances):
                distance_totale += self.distances[ville_depart][ville_arrivee]
            else:
                print(f"Chemin manquant entre {ville_depart} et {ville_arrivee}")
                return float('inf')  # Retourne une fitness infinie en cas de chemin manquant
        
        return distance_totale

# Lancer l'application PyQt6
if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = GrapheWidget()
    window.show()
    sys.exit(app.exec())


#pas optimal mais fonctionne 