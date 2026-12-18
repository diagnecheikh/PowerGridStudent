
from Terrain import Terrain, Case
from StrategieReseau import StrategieReseau, StrategieReseauAuto

class Reseau:
    def __init__(self):
        self.strat = StrategieReseauAuto()
        self.noeuds = {}
        self.arcs = []

        self.noeud_entree = -1

    def definir_entree(self, n: int) -> None:
        if n in self.noeuds.keys():
            self.noeud_entree = n
        else:
            self.noeud_entree = -1

    def ajouter_noeud(self, n: int, coords: tuple[int, int]):
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            return False
        if n in self.noeuds:
            return False
        self.noeuds[n] = coords
        return True

    def ajouter_arc(self, n1: int, n2: int) -> bool:
        if n1 not in self.noeuds or n2 not in self.noeuds:
            return False
        if n1 == n2:
            return False

        if n1 > n2:
            tmp = n2
            n2 = n1
            n1 = tmp

        if (n1, n2) in self.arcs:
            return False

        self.arcs.append((n1, n2))
        return True

    def set_strategie(self, strat: StrategieReseau):
        self.strat = strat

    def valider_reseau(self) -> bool:
        if self.noeud_entree not in self.noeuds:
            return False

        # Vérification des arcs
        for n1, n2 in self.arcs:
            if n1 not in self.noeuds or n2 not in self.noeuds:
                return False

            if n1 == n2:
                return False

            coords1 = self.noeuds[n1]
            coords2 = self.noeuds[n2]

            distance = abs(coords1[0] - coords2[0]) + abs(coords1[1] - coords2[1])

            if distance != 1:
                return False

        # Vérification que tous les noeuds sont reliés à l'entrée
        visites = set()
        a_visiter = [self.noeud_entree]

        while a_visiter:
            courant = a_visiter.pop()

            if courant not in visites:
                visites.add(courant)

                for n1, n2 in self.arcs:
                    if n1 == courant and n2 not in visites:
                        a_visiter.append(n2)
                    elif n2 == courant and n1 not in visites:
                        a_visiter.append(n1)

        return len(visites) == len(self.noeuds)

    def valider_distribution(self, t: Terrain) -> bool:
        if not self.valider_reseau():
            return False

        # Le noeud d'entrée doit être placé sur l'entrée du terrain
        if self.noeuds[self.noeud_entree] != t.get_entree():
            return False

        # Chaque client doit posséder un noeud du réseau
        for client in t.get_clients():
            if client not in self.noeuds.values():
                return False

        return True

    def configurer(self, t: Terrain):
        self.noeud_entree, self.noeuds, self.arcs = self.strat.configurer(t)

    def afficher(self) -> None:
        if not self.noeuds:
            print("0 noeuds, 0 arcs")
            return

        hauteur = max(coords[0] for coords in self.noeuds.values())
        largeur = max(coords[1] for coords in self.noeuds.values())

        grille = [[" " for _ in range(2 * largeur + 1)] for _ in range(2 * hauteur + 1)]

        # Affichage des arcs
        for n1, n2 in self.arcs:
            if n1 not in self.noeuds or n2 not in self.noeuds:
                continue

            l1, c1 = self.noeuds[n1]
            l2, c2 = self.noeuds[n2]

            if l1 == l2:
                grille[2 * l1][c1 + c2] = "-"
            elif c1 == c2:
                grille[l1 + l2][2 * c1] = "|"

        # Affichage des noeuds
        for n, coords in self.noeuds.items():
            ligne = 2 * coords[0]
            colonne = 2 * coords[1]

            if n == self.noeud_entree:
                grille[ligne][colonne] = "E"
            else:
                grille[ligne][colonne] = "o"

        for ligne in grille:
            print("".join(ligne).rstrip())

        print(f"{len(self.noeuds)} noeuds, {len(self.arcs)} arcs")

    def afficher_avec_terrain(self, t: Terrain) -> None:
        for ligne, l in enumerate(t.cases):
            for colonne, c in enumerate(l):
                if (ligne, colonne) not in self.noeuds.values():
                    if c == Case.OBSTACLE:
                        print("X", end="")
                    elif c == Case.CLIENT:
                        print("C", end="")
                    elif c == Case.VIDE:
                        print("~", end="")
                    elif c == Case.ENTREE:
                        print("E", end="")
                else:
                    if c == Case.OBSTACLE:
                        print("T", end="")
                    elif c == Case.CLIENT:
                        print("C", end="")
                    elif c == Case.VIDE:
                        print("+", end="")
                    elif c == Case.ENTREE:
                        print("E", end="")
            print()

    def calculer_cout(self, t: Terrain) -> float:
        cout = 0
        for _ in self.arcs:
            cout += 1.5
        for n in self.noeuds.values():
            if t[n[0]][n[1]] == Case.OBSTACLE:
                cout += 2
            else:
                cout += 1
        return cout
