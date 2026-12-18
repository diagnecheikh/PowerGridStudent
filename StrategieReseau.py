
from Terrain import Terrain, Case
import heapq


class StrategieReseau:
    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:
        return -1, {}, []


class StrategieReseauManuelle(StrategieReseau):

    def __init__(self, saisie=input, sortie=print):
        self.saisie = saisie
        self.sortie = sortie

    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:

        entree = t.get_entree()

        if entree == (-1, -1):
            return -1, {}, []

        noeuds = {0: entree}
        arcs = []
        numero = 1

        while True:
            reponse = self.saisie("Coordonnees du noeud (ligne colonne) ou fin : ")

            if reponse.lower() == "fin":
                break

            try:
                ligne, colonne = map(int, reponse.split())
                coords = (ligne, colonne)
            except ValueError:
                self.sortie("Coordonnees invalides.")
                continue

            # Vérification des limites du terrain
            if ligne < 0 or ligne >= len(t.cases):
                self.sortie("Coordonnees hors terrain.")
                continue

            if colonne < 0 or colonne >= len(t.cases[ligne]):
                self.sortie("Coordonnees hors terrain.")
                continue

            # Vérification que le noeud n'existe pas déjà
            if coords in noeuds.values():
                self.sortie("Un noeud existe déjà ici.")
                continue

            # Recherche d'un noeud voisin
            voisin = None

            for n, position in noeuds.items():
                distance = abs(position[0] - ligne) + abs(position[1] - colonne)

                if distance == 1:
                    voisin = n
                    break

            if voisin is None:
                self.sortie("La case n'est voisine d'aucun noeud.")
                continue

            # Ajout du nouveau noeud
            noeuds[numero] = coords

            choix = self.saisie("Voulez-vous relier ce noeud ? (o/n) : ")

            if choix.lower() == "o":
                arcs.append((voisin, numero))

            numero += 1

        return 0, noeuds, arcs


class StrategieReseauAuto(StrategieReseau):

    def configurer(self, t: Terrain) -> tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]:

        entree = t.get_entree()

        if entree == (-1, -1):
            return -1, {}, []

        # Fonction qui calcule le coût d'une case
        def cout_case(position):
            ligne, colonne = position

            if t[ligne][colonne] == Case.OBSTACLE:
                return 2

            return 1

        # Recherche du chemin le moins coûteux avec Dijkstra
        def chercher_chemin(depart, arrivee):

            distances = {depart: 0}
            precedents = {}
            file = [(0, depart)]

            while file:
                cout_actuel, courant = heapq.heappop(file)

                if courant == arrivee:
                    break

                if cout_actuel > distances[courant]:
                    continue

                ligne, colonne = courant

                voisins = [
                    (ligne - 1, colonne),
                    (ligne + 1, colonne),
                    (ligne, colonne - 1),
                    (ligne, colonne + 1)
                ]

                for voisin in voisins:

                    l, c = voisin

                    if l < 0 or l >= len(t.cases):
                        continue

                    if c < 0 or c >= len(t.cases[l]):
                        continue

                    nouveau_cout = cout_actuel + cout_case(voisin) + 1.5

                    if nouveau_cout < distances.get(voisin, float("inf")):
                        distances[voisin] = nouveau_cout
                        precedents[voisin] = courant
                        heapq.heappush(file, (nouveau_cout, voisin))

            if arrivee not in distances:
                return []

            chemin = []
            courant = arrivee

            while courant != depart:
                chemin.append(courant)
                courant = precedents[courant]

            chemin.append(depart)
            chemin.reverse()

            return chemin

        # Construction du réseau
        positions = [entree]
        arcs_positions = []

        for client in t.get_clients():

            chemin = chercher_chemin(entree, client)

            if not chemin:
                continue

            for i in range(len(chemin) - 1):
                p1 = chemin[i]
                p2 = chemin[i + 1]

                if p2 not in positions:
                    positions.append(p2)

                if (p1, p2) not in arcs_positions and (p2, p1) not in arcs_positions:
                    arcs_positions.append((p1, p2))

        # Attribution des identifiants aux noeuds
        noeuds = {}

        for i, position in enumerate(positions):
            noeuds[i] = position

        # Remplacement des coordonnées par les identifiants
        arcs = []

        for p1, p2 in arcs_positions:
            n1 = positions.index(p1)
            n2 = positions.index(p2)
            arcs.append((n1, n2))

        return 0, noeuds, arcs
