"""
╔══════════════════════════════════════════════════════╗
║         ULTIMATE TIC TAC TOE  —  VERSION SIMPLE      ║
║         Pour étudiants - bien commentée              ║
╚══════════════════════════════════════════════════════╝

RÈGLES RAPIDES :
  - Grille 9x9 = 9 petits morpions (3x3) côte à côte
  - Gagner un petit morpion = poser son symbole dessus (méta-grille)
  - Gagner 3 petits morpions alignés = victoire !
  - Où jouer ? La case choisie dans un petit morpion
    détermine QUEL petit morpion l'adversaire doit jouer ensuite.

COORDONNÉES : colonne (1-9) puis ligne (1-9)
"""

import math   # pour math.inf (infini)
import time   # pour mesurer le temps de l'IA

# ══════════════════════════════════════════════
#  1. REPRÉSENTATION DU JEU
# ══════════════════════════════════════════════

# Valeurs des cases
VIDE = 0
X    = 1   # joueur X
O    = -1  # joueur O

def nouvelle_partie():
    """
    Crée un état de jeu vierge.
    L'état du jeu c'est juste un dictionnaire Python, facile à lire.
    """
    return {
        # La grille 9x9 : board[ligne][colonne], indices 0 à 8
        "board": [[VIDE] * 9 for _ in range(9)],

        # Qui a gagné chaque petit morpion ?
        # meta[ligne_bloc][col_bloc], valeurs : VIDE, X, O, ou "nul"
        "meta": [[VIDE] * 3 for _ in range(3)],

        # Dans quel petit morpion le prochain joueur DOIT jouer
        # None = liberté totale (si le bloc cible est déjà terminé)
        "bloc_cible": None,

        # À qui de jouer ? X commence
        "joueur": X,
    }


# ══════════════════════════════════════════════
#  2. FONCTIONS UTILITAIRES
# ══════════════════════════════════════════════

def case_vers_bloc(ligne, col):
    """
    Convertit une case globale (ligne, col) en :
      - (bl, bc) : position du petit morpion dans la méta-grille
      - (rl, rc) : position locale dans ce petit morpion
    Exemple : case (4, 5) → bloc (1, 1), position locale (1, 2)
    """
    bl, bc = ligne // 3, col // 3   # division entière
    rl, rc = ligne % 3,  col % 3    # reste de la division
    return bl, bc, rl, rc


def extraire_morpion(board, bl, bc):
    """
    Extrait le petit morpion (bl, bc) sous forme de grille 3x3.
    bl, bc = 0, 1 ou 2
    """
    r0, c0 = bl * 3, bc * 3
    return [[board[r0 + r][c0 + c] for c in range(3)] for r in range(3)]


def verifier_gagnant_3x3(grille):
    """
    Vérifie si quelqu'un a gagné sur une grille 3x3.
    Retourne : X, O, "nul" (grille pleine), ou VIDE (pas fini)
    """
    # Toutes les combinaisons gagnantes : 3 lignes, 3 colonnes, 2 diagonales
    combis = [
        [grille[0][0], grille[0][1], grille[0][2]],  # ligne 0
        [grille[1][0], grille[1][1], grille[1][2]],  # ligne 1
        [grille[2][0], grille[2][1], grille[2][2]],  # ligne 2
        [grille[0][0], grille[1][0], grille[2][0]],  # colonne 0
        [grille[0][1], grille[1][1], grille[2][1]],  # colonne 1
        [grille[0][2], grille[1][2], grille[2][2]],  # colonne 2
        [grille[0][0], grille[1][1], grille[2][2]],  # diagonale \
        [grille[0][2], grille[1][1], grille[2][0]],  # diagonale /
    ]

    for ligne in combis:
        if ligne[0] != VIDE and ligne[0] == ligne[1] == ligne[2]:
            return ligne[0]  # X ou O

    # Grille pleine = nul
    if all(grille[r][c] != VIDE for r in range(3) for c in range(3)):
        return "nul"

    return VIDE  # pas encore terminé


def verifier_fin_partie(meta):
    """
    Vérifie si la partie globale est terminée.
    Même logique mais sur la méta-grille 3x3.
    On ignore les "nul" pour les alignements.
    """
    # Convertir "nul" en VIDE pour chercher les alignements
    g = [[meta[r][c] if meta[r][c] in (X, O) else VIDE for c in range(3)] for r in range(3)]
    res = verifier_gagnant_3x3(g)

    if res in (X, O):
        return res

    # Tous les blocs terminés = nul global
    if all(meta[r][c] != VIDE for r in range(3) for c in range(3)):
        return "nul"

    return VIDE  # partie en cours


# ══════════════════════════════════════════════
#  3. COUPS LÉGAUX & APPLICATION D'UN COUP
# ══════════════════════════════════════════════

def coups_legaux(etat):
    """
    Retourne la liste de tous les coups autorisés : [(ligne, col), ...]
    Règle : on doit jouer dans le bloc_cible (si défini et non terminé),
            sinon dans n'importe quel bloc non terminé.
    """
    meta  = etat["meta"]
    board = etat["board"]

    # Quels blocs peut-on viser ?
    if etat["bloc_cible"] is not None:
        bl, bc = etat["bloc_cible"]
        if meta[bl][bc] == VIDE:
            blocs_jouables = [(bl, bc)]
        else:
            # Bloc cible déjà terminé → liberté totale
            blocs_jouables = [(r, c) for r in range(3) for c in range(3) if meta[r][c] == VIDE]
    else:
        blocs_jouables = [(r, c) for r in range(3) for c in range(3) if meta[r][c] == VIDE]

    # Toutes les cases vides dans ces blocs
    coups = []
    for (bl, bc) in blocs_jouables:
        r0, c0 = bl * 3, bc * 3
        for r in range(3):
            for c in range(3):
                if board[r0 + r][c0 + c] == VIDE:
                    coups.append((r0 + r, c0 + c))
    return coups


def appliquer_coup(etat, ligne, col):
    """
    Joue le coup (ligne, col) et retourne le NOUVEL état.
    On ne modifie JAMAIS l'état original (important pour Minimax !).
    """
    # Copie profonde pour ne pas toucher l'original
    nouvel_etat = {
        "board":       [row[:] for row in etat["board"]],
        "meta":        [row[:] for row in etat["meta"]],
        "bloc_cible":  etat["bloc_cible"],
        "joueur":      etat["joueur"],
    }

    # Poser le pion
    nouvel_etat["board"][ligne][col] = etat["joueur"]

    # Mettre à jour le statut du petit morpion concerné
    bl, bc, rl, rc = case_vers_bloc(ligne, col)
    morpion = extraire_morpion(nouvel_etat["board"], bl, bc)
    resultat = verifier_gagnant_3x3(morpion)
    if resultat != VIDE:
        nouvel_etat["meta"][bl][bc] = resultat

    # Le prochain bloc cible = position locale (rl, rc)
    if nouvel_etat["meta"][rl][rc] == VIDE:
        nouvel_etat["bloc_cible"] = (rl, rc)
    else:
        nouvel_etat["bloc_cible"] = None  # liberté totale

    # Changer de joueur
    nouvel_etat["joueur"] = O if etat["joueur"] == X else X

    return nouvel_etat


# ══════════════════════════════════════════════
#  4. HEURISTIQUE (évaluation d'une position)
# ══════════════════════════════════════════════
#
# Le Minimax a besoin de "noter" une position quand on s'arrête
# avant la fin de partie. Plus le score est élevé, mieux c'est pour X.
# Plus il est négatif, mieux c'est pour O.

def score_alignement(trio):
    """
    Évalue un trio de cases [val1, val2, val3].
    Retourne un score positif si bon pour X, négatif si bon pour O.
    """
    nb_x = trio.count(X)
    nb_o = trio.count(O)

    if nb_x > 0 and nb_o > 0:
        return 0   # les deux joueurs y sont : alignement impossible

    if nb_x == 3: return 100
    if nb_o == 3: return -100
    if nb_x == 2: return 10
    if nb_o == 2: return -10
    if nb_x == 1: return 1
    if nb_o == 1: return -1
    return 0


def evaluer_grille_3x3(grille):
    """
    Calcule un score heuristique pour un petit morpion.
    On additionne les scores de tous les alignements possibles.
    """
    combis = [
        [grille[0][0], grille[0][1], grille[0][2]],
        [grille[1][0], grille[1][1], grille[1][2]],
        [grille[2][0], grille[2][1], grille[2][2]],
        [grille[0][0], grille[1][0], grille[2][0]],
        [grille[0][1], grille[1][1], grille[2][1]],
        [grille[0][2], grille[1][2], grille[2][2]],
        [grille[0][0], grille[1][1], grille[2][2]],
        [grille[0][2], grille[1][1], grille[2][0]],
    ]
    score = sum(score_alignement(c) for c in combis)
    # Bonus pour le centre du morpion (case stratégique)
    score += grille[1][1] * 3
    return score


# Poids de chaque bloc dans la méta-grille
# (coins et centre valent plus que les bords)
POIDS = [
    [3, 2, 3],
    [2, 4, 2],
    [3, 2, 3],
]

def evaluer(etat):
    """
    Score global de la position pour le Minimax.
    Appelée quand on atteint la profondeur limite.
    """
    meta = etat["meta"]

    # Fin de partie déjà ?
    fin = verifier_fin_partie(meta)
    if fin == X:   return  100000
    if fin == O:   return -100000
    if fin == "nul": return 0

    score = 0

    # 1) Score sur la méta-grille (qui va gagner des blocs ?)
    meta_g = [[meta[r][c] if meta[r][c] in (X, O) else VIDE for c in range(3)] for r in range(3)]
    meta_combis = [
        [meta_g[0][0], meta_g[0][1], meta_g[0][2]],
        [meta_g[1][0], meta_g[1][1], meta_g[1][2]],
        [meta_g[2][0], meta_g[2][1], meta_g[2][2]],
        [meta_g[0][0], meta_g[1][0], meta_g[2][0]],
        [meta_g[0][1], meta_g[1][1], meta_g[2][1]],
        [meta_g[0][2], meta_g[1][2], meta_g[2][2]],
        [meta_g[0][0], meta_g[1][1], meta_g[2][2]],
        [meta_g[0][2], meta_g[1][1], meta_g[2][0]],
    ]
    for c in meta_combis:
        score += score_alignement(c) * 50

    # 2) Score de chaque petit morpion non terminé
    for bl in range(3):
        for bc in range(3):
            if meta[bl][bc] == VIDE:
                g = extraire_morpion(etat["board"], bl, bc)
                score += evaluer_grille_3x3(g) * POIDS[bl][bc]
            elif meta[bl][bc] == X:
                score += 500 * POIDS[bl][bc]
            elif meta[bl][bc] == O:
                score -= 500 * POIDS[bl][bc]

    return score


# ══════════════════════════════════════════════
#  5. MINIMAX AVEC ÉLAGAGE ALPHA-BÊTA
# ══════════════════════════════════════════════
#
# MINIMAX en résumé :
#   - X veut MAXIMISER le score
#   - O veut MINIMISER le score
#   - On explore l'arbre des coups jusqu'à profondeur=0
#
# ALPHA-BÊTA : optimisation qui coupe les branches inutiles
#   - alpha = meilleur score garanti pour X jusqu'ici
#   - beta  = meilleur score garanti pour O jusqu'ici
#   - Si beta <= alpha : on arrête (l'adversaire ne choisira jamais cette branche)

_chrono = 0  # variable globale pour mesurer le temps

def minimax(etat, profondeur, alpha, beta, c_est_x_qui_joue):
    """
    Retourne le score Minimax de l'état donné.

    Paramètres :
      etat             : état du jeu
      profondeur       : niveaux restants à explorer (0 = on évalue directement)
      alpha            : meilleur score pour X (commence à -∞)
      beta             : meilleur score pour O (commence à +∞)
      c_est_x_qui_joue : True si c'est X qui maximise
    """
    global _chrono
    # Sécurité temps : si on dépasse 4,5 secondes on s'arrête
    if time.time() - _chrono > 4.5:
        return evaluer(etat)

    # Cas de base : fin de partie ou profondeur atteinte
    fin = verifier_fin_partie(etat["meta"])
    if fin == X:     return  100000 + profondeur  # victoire rapide = mieux
    if fin == O:     return -100000 - profondeur
    if fin == "nul": return 0

    coups = coups_legaux(etat)
    if not coups or profondeur == 0:
        return evaluer(etat)

    # ── X maximise ──
    if c_est_x_qui_joue:
        meilleur = -math.inf
        for coup in coups:
            fils  = appliquer_coup(etat, *coup)
            score = minimax(fils, profondeur - 1, alpha, beta, False)
            meilleur = max(meilleur, score)
            alpha    = max(alpha, meilleur)
            if beta <= alpha:
                break  # ✂️ élagage bêta
        return meilleur

    # ── O minimise ──
    else:
        meilleur = math.inf
        for coup in coups:
            fils  = appliquer_coup(etat, *coup)
            score = minimax(fils, profondeur - 1, alpha, beta, True)
            meilleur = min(meilleur, score)
            beta     = min(beta, meilleur)
            if beta <= alpha:
                break  # ✂️ élagage alpha
        return meilleur


def choisir_coup_ia(etat, profondeur=4):
    """
    Cherche le meilleur coup pour le joueur actif.
    Retourne (ligne, col).
    """
    global _chrono
    _chrono = time.time()

    coups           = coups_legaux(etat)
    c_est_x         = (etat["joueur"] == X)
    meilleur_coup   = None
    meilleur_score  = -math.inf if c_est_x else math.inf

    for coup in coups:
        fils  = appliquer_coup(etat, *coup)
        score = minimax(fils, profondeur - 1, -math.inf, math.inf, not c_est_x)

        if c_est_x and score > meilleur_score:
            meilleur_score = score
            meilleur_coup  = coup
        elif not c_est_x and score < meilleur_score:
            meilleur_score = score
            meilleur_coup  = coup

    duree = time.time() - _chrono
    lig, col = meilleur_coup
    print(f"  ► IA joue : colonne {col+1}, ligne {lig+1}  "
          f"(score={meilleur_score}, temps={duree:.2f}s)")
    return meilleur_coup


# ══════════════════════════════════════════════
#  6. AFFICHAGE DE LA GRILLE
# ══════════════════════════════════════════════

SYM = {X: "X", O: "O", VIDE: ".", "nul": "#"}
def afficher_aide(etat):
    print("\nCOMMENT JOUER :")
    print("  Tu dois entrer d'abord la COLONNE, puis la LIGNE.")
    print("  Exemple : colonne 5 puis ligne 4 = case au centre de la grille.")
    print("  X = joueur 1, O = joueur 2, . = case vide")
    print("  # = petit morpion terminé en match nul")

    cible = etat["bloc_cible"]
    if cible is None:
        print("\nTu peux jouer dans n'importe quel petit morpion non terminé.")
    else:
        bl, bc = cible
        print(f"\nTu dois jouer dans le petit morpion : ligne bloc {bl+1}, colonne bloc {bc+1}")

    coups = coups_legaux(etat)
    exemples = [(c+1, l+1) for l, c in coups[:8]]
    print("Exemples de coups possibles (colonne, ligne) :", exemples)

def afficher_grille(etat):
    board = etat["board"]
    meta  = etat["meta"]

    print("\n      COLONNES")
    print("       1 2 3   4 5 6   7 8 9")
    print("    +-------+-------+-------+")

    for r in range(9):
        if r in [3, 6]:
            print("    +-------+-------+-------+")

        print(f"L{r+1}  |", end="")
        for c in range(9):
            print(f" {SYM[board[r][c]]}", end="")
            if c in [2, 5, 8]:
                print(" |", end="")
        print()

    print("    +-------+-------+-------+")

    print("\nMÉTA-GRILLE : petits morpions gagnés")
    print("  +---+---+---+")
    for r in range(3):
        print("  |", end="")
        for c in range(3):
            print(f" {SYM.get(meta[r][c], '?')} |", end="")
        print()
        print("  +---+---+---+")

    afficher_aide(etat)


# ══════════════════════════════════════════════
#  7. BOUCLE PRINCIPALE
# ══════════════════════════════════════════════
def lire_coup(etat):
    valides = set(coups_legaux(etat))

    while True:
        try:
            print("\nÀ toi de jouer.")
            col = int(input("Colonne choisie entre 1 et 9 : ")) - 1
            lig = int(input("Ligne choisie entre 1 et 9 : ")) - 1

            if not (0 <= col <= 8 and 0 <= lig <= 8):
                print("Erreur : la colonne et la ligne doivent être entre 1 et 9.")
                continue

            if (lig, col) in valides:
                print(f"Tu as joué : colonne {col+1}, ligne {lig+1}")
                return lig, col

            print("Coup interdit : cette case est occupée ou tu n'es pas dans le bon petit morpion.")
            afficher_aide(etat)

        except ValueError:
            print("Erreur : tu dois entrer un nombre, par exemple 5.")



def jouer():
    print("╔══════════════════════════════════════╗")
    print("║        ULTIMATE TIC TAC TOE          ║")
    print("╚══════════════════════════════════════╝")

    print("\nChoisis un mode :")
    print("  1 : Tu joues X et tu commences")
    print("  2 : L'IA joue X et commence, tu joues O")
    print("  3 : IA contre IA")

    mode = input("Ton choix : ").strip()

    try:
        prof = int(input("Niveau IA / profondeur Minimax [conseillé : 3 ou 4] : ").strip())
    except ValueError:
        prof = 4

    if mode == "1":
        humains = {X}
        print("\nTu joues avec X. Tu commences.")
    elif mode == "2":
        humains = {O}
        print("\nTu joues avec O. L'IA commence.")
    else:
        humains = set()
        print("\nMode IA contre IA.")

    etat = nouvelle_partie()
    afficher_grille(etat)

    while True:
        fin = verifier_fin_partie(etat["meta"])

        if fin != VIDE:
            if fin in (X, O):
                print(f"\nVictoire de {SYM[fin]} !")
            else:
                nb_x = sum(etat["meta"][r][c] == X for r in range(3) for c in range(3))
                nb_o = sum(etat["meta"][r][c] == O for r in range(3) for c in range(3))
                print("\nMatch nul.")
                print(f"Blocs gagnés : X = {nb_x}, O = {nb_o}")
                if nb_x > nb_o:
                    print("X gagne au départage.")
                elif nb_o > nb_x:
                    print("O gagne au départage.")
                else:
                    print("Égalité parfaite.")
            break

        joueur = etat["joueur"]
        print(f"\n===== TOUR DE {SYM[joueur]} =====")

        if joueur in humains:
            lig, col = lire_coup(etat)
        else:
            print("L'IA réfléchit...")
            lig, col = choisir_coup_ia(etat, prof)

        etat = appliquer_coup(etat, lig, col)
        print(f"Coup joué : colonne {col+1}, ligne {lig+1}")
        afficher_grille(etat)

    print("\nFin de partie.")


# Lancement
if __name__ == "__main__":
    jouer()