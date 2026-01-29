import random

NCASES = 16
TAILLE_CASE = 40
MAX_NECTAR = 45
NFLEURS = 4  
TIME_OUT = 300
TIME_KO = 5

COUT_OUVRIERE = 5   
COUT_ECLAIREUSE = 5 
COUT_BOURDON = 5   

CAPACITE_MAX = {"ouvriere": 12, "eclaireuse": 3, "bourdon": 1}
FORCE_ABEILLE = {"ouvriere": 1, "eclaireuse": 1, "bourdon": 5}

# --- FONCTIONS UTILITAIRES ---

def est_case_libre(jeu, x, y):
    """Vérifie si une case est vide d'abeilles."""
    for abeille in jeu["abeilles"]:
        if abeille["position"] == (x, y):
            return False
    return True

def est_voisin(pos_a, pos_b):
    """Vérifie si deux positions sont côte à côte (diagonale incluse)."""
    x1, y1 = pos_a
    x2, y2 = pos_b
    distance_x = abs(x1 - x2)
    distance_y = abs(y1 - y2)
    return (distance_x <= 1 and distance_y <= 1) and (pos_a != pos_b)

def obtenir_zone_base(ruche_x, ruche_y):
    """Retourne les limites de la base 4x4."""
    min_x = 0 if ruche_x == 0 else 12
    max_x = 3 if ruche_x == 0 else 15
    min_y = 0 if ruche_y == 0 else 12
    max_y = 3 if ruche_y == 0 else 15
    return min_x, max_x, min_y, max_y

def est_dans_base_ennemie(jeu, nom_proprietaire_abeille, x, y):
    """Vérifie si la case est dans la zone d'exclusion (4x4) d'un ennemi."""
    for nom_adversaire, infos in jeu["joueurs"].items():
        if nom_adversaire == nom_proprietaire_abeille:
            continue
        ruche_x, ruche_y = infos["ruche"]
        min_x, max_x, min_y, max_y = obtenir_zone_base(ruche_x, ruche_y)
        if min_x <= x <= max_x and min_y <= y <= max_y:
            return True
    return False

# --- INITIALISATION ---

def generer_fleurs_symetriques():
    fleurs = {}
    compteur = 0
    while compteur < NFLEURS:
        x, y = random.randint(0, 7), random.randint(0, 7)
        
        if x < 4 and y < 4: continue 
        if (x, y) in fleurs: continue

        quantite = random.randint(15, MAX_NECTAR)
        
        fleurs[(x, y)] = quantite
        fleurs[(x, 15 - y)] = quantite
        fleurs[(15 - x, y)] = quantite
        fleurs[(15 - x, 15 - y)] = quantite
        compteur += 1
    return fleurs

def initialiser_jeu(nb_joueurs_actifs=4): 
    joueurs = {
        "joueur_1": {"stock": 10, "ruche": (0, 0)},     
        "joueur_2": {"stock": 10, "ruche": (0, 15)},    
        "joueur_3": {"stock": 10, "ruche": (15, 0)},    
        "joueur_4": {"stock": 10, "ruche": (15, 15)}    
    }
    fleurs_generees = generer_fleurs_symetriques()
    
    return {
        "joueurs": joueurs,
        "abeilles": [],      
        "fleurs": fleurs_generees,
        "joueur_courant": "joueur_1",
        "tour_global": 0,
        "nectar_total_depart": sum(fleurs_generees.values()),
        "gagnant": None,
        "nb_joueurs_actifs": nb_joueurs_actifs 
    }

# --- COMBAT ET LOGIQUE DE TOUR ---

def obtenir_opposants(jeu, abeille_cible):
    """Retourne la liste des abeilles ennemies adjacentes."""
    opposants = []
    mon_equipe = abeille_cible["proprietaire"]
    
    for autre in jeu["abeilles"]:
        if autre["proprietaire"] == mon_equipe: continue
        if autre.get("compteur_ko", 0) > 0: continue
        
        if est_voisin(abeille_cible["position"], autre["position"]):
            opposants.append(autre)
    return opposants

def tenter_esquive(abeille, somme_fe_ennemis):
    """Calcule si une abeille réussit son esquive (Maths)."""
    force_perso = FORCE_ABEILLE[abeille["type"]]
    denominateur = force_perso + somme_fe_ennemis
    
    proba_esquive = 1.0
    if denominateur > 0:
        proba_esquive = force_perso / denominateur
        
    return random.random() > proba_esquive 

def resoudre_escarmouches(jeu):
    """Gère la phase de combat (Calcul FE -> Esquive -> Application KO)."""
    # Calcul des Force Effective
    donnees_combat = {}
    actives = [b for b in jeu["abeilles"] if b.get("compteur_ko", 0) == 0]

    for abeille in actives:
        opposants = obtenir_opposants(jeu, abeille)
        fe = FORCE_ABEILLE[abeille["type"]] / len(opposants) if opposants else 0
        donnees_combat[id(abeille)] = {"fe": fe, "opposants": opposants}

    # Test des esquives
    abeilles_ko = []
    for abeille in actives:
        data = donnees_combat[id(abeille)]
        if not data["opposants"]: continue

        somme_fe = sum(donnees_combat[id(ennemi)]["fe"] for ennemi in data["opposants"])
        
        # Si l'esquive est ratée, on l'ajoute à la liste
        if tenter_esquive(abeille, somme_fe):
            abeilles_ko.append(abeille)

    # Conséquences
    for abeille in abeilles_ko:
        print(f">> CRITIQUE : {abeille['type']} de {abeille['proprietaire']} est KO !")
        abeille["nectar"] = 0
        abeille["compteur_ko"] = TIME_KO

def verifier_conditions_victoire(jeu):
    """Vérifie TimeOut, Blitzkrieg et Epuisement. Retourne True si partie finie."""
    # Victoire Blitzkrieg
    seuil = jeu["nectar_total_depart"] / 2
    for nom, data in jeu["joueurs"].items():
        if data["stock"] > seuil:
            jeu["gagnant"] = nom
            return True

    # Time Out ou Epuisement Ressources
    ressources_epuisees = (sum(jeu["fleurs"].values()) == 0 and 
                           sum(b["nectar"] for b in jeu["abeilles"]) == 0)
    
    if jeu["tour_global"] >= TIME_OUT or ressources_epuisees:
        # Calcul du meilleur score
        scores = {nom: d["stock"] for nom, d in jeu["joueurs"].items()}
        max_score = max(scores.values())
        vainqueurs = [nom for nom, s in scores.items() if s == max_score]
        
        jeu["gagnant"] = vainqueurs[0] if len(vainqueurs) == 1 else "EGALITE"
        return True
        
    return False

def passer_tour(jeu):
    """Gère la fin du tour."""
    # Combat et Soins
    resoudre_escarmouches(jeu)
    for abeille in jeu["abeilles"]:
        if abeille.get("compteur_ko", 0) > 0: abeille["compteur_ko"] -= 1
        abeille["a_agi_ce_tour"] = False 

    jeu["tour_global"] += 1

    # Vérification Victoire 
    if verifier_conditions_victoire(jeu):
        return False

    # Passage au joueur suivant
    ordre = ["joueur_1", "joueur_2", "joueur_3", "joueur_4"]
    idx = (ordre.index(jeu["joueur_courant"]) + 1) % jeu.get("nb_joueurs_actifs", 4)
    jeu["joueur_courant"] = ordre[idx]
    
    print(f">> Tour {jeu['joueur_courant']} (Global: {jeu['tour_global']})")
    return True

# --- 5. ACTIONS DU JOUEUR ---

def acheter_sur_ruche(jeu, x, y, type_abeille, cout):
    """Permet d'acheter une abeille si on clique sur sa ruche."""
    # On indentifie à qui appartient la ruche
    proprietaire_ruche = None
    for nom, infos in jeu["joueurs"].items():
        if infos["ruche"] == (x, y):
            proprietaire_ruche = nom
            
    if proprietaire_ruche != jeu["joueur_courant"]: 
        return False
        
    # Verification du stock
    if jeu["joueurs"][proprietaire_ruche]["stock"] < cout: 
        print(">> Pas assez de nectar !")
        return False
    
    # Verification de la place
    if not est_case_libre(jeu, x, y): 
        print(">> La ruche est occupée !")
        return False

    # Achat validé
    jeu["joueurs"][proprietaire_ruche]["stock"] -= cout
    
    nouvelle_abeille = {
        "type": type_abeille, 
        "position": (x, y), 
        "proprietaire": proprietaire_ruche, 
        "nectar": 0, 
        "compteur_ko": 0,
        "a_agi_ce_tour": False  
    }
    jeu["abeilles"].append(nouvelle_abeille)
    print(f">> Achat effectué : {type_abeille} pour {cout} nectar.")
    return True

def deplacer_abeille(jeu, abeille, cible_x, cible_y):
    if abeille["proprietaire"] != jeu["joueur_courant"]: return False
    if abeille.get("compteur_ko", 0) > 0: return False
    
    # Une action par tour par abeille
    if abeille.get("a_agi_ce_tour", False) == True:
        print(">> Cette abeille a déjà bougé ou butiné !")
        return False

    if not est_case_libre(jeu, cible_x, cible_y): return False
    depart_x, depart_y = abeille["position"]
    dist_x = abs(cible_x - depart_x)
    dist_y = abs(cible_y - depart_y)
    if dist_x > 1 or dist_y > 1: return False
    if dist_x == 0 and dist_y == 0: return False
    est_diagonale = (dist_x == 1 and dist_y == 1)
    if est_diagonale and abeille["type"] != "eclaireuse": return False
    if est_dans_base_ennemie(jeu, abeille["proprietaire"], cible_x, cible_y): return False

    # VALIDATION
    abeille["position"] = (cible_x, cible_y)
    abeille["a_agi_ce_tour"] = True  
    return True

def butiner_fleur(jeu, abeille, fleur_x, fleur_y):
    if abeille["proprietaire"] != jeu["joueur_courant"]: return False
    if (fleur_x, fleur_y) not in jeu["fleurs"]: return False
    if abeille.get("compteur_ko", 0) > 0: return False
    
    # Si elle a bougé, elle ne peut pas butiner
    if abeille.get("a_agi_ce_tour", False) == True:
        print(">> Impossible : elle a déjà bougé ce tour-ci !")
        return False
    
    abeille_x, abeille_y = abeille["position"]
    if abs(fleur_x - abeille_x) > 1 or abs(fleur_y - abeille_y) > 1: return False
    
    quantite_dispo = jeu["fleurs"][(fleur_x, fleur_y)]
    gain_theorique = 1
    if quantite_dispo >= (2/3 * MAX_NECTAR): gain_theorique = 3
    elif quantite_dispo >= (1/3 * MAX_NECTAR): gain_theorique = 2
    
    capacite_max = CAPACITE_MAX.get(abeille["type"], 0)
    place_libre = capacite_max - abeille["nectar"]
    recolte_reelle = min(gain_theorique, quantite_dispo)

    jeu["fleurs"][(fleur_x, fleur_y)] -= recolte_reelle
    if jeu["fleurs"][(fleur_x, fleur_y)] <= 0:
        del jeu["fleurs"][(fleur_x, fleur_y)]
        
    gain_effectif = min(recolte_reelle, place_libre)
    abeille["nectar"] += gain_effectif
    
    abeille["a_agi_ce_tour"] = True 
    return True

def verifier_depot(jeu, abeille):
    """Décharge le nectar si l'abeille est rentrée à la maison."""
    if abeille["nectar"] == 0: return

    ruche_x, ruche_y = jeu["joueurs"][abeille["proprietaire"]]["ruche"]
    min_x, max_x, min_y, max_y = obtenir_zone_base(ruche_x, ruche_y)
    
    abeille_x, abeille_y = abeille["position"]
    
    if min_x <= abeille_x <= max_x and min_y <= abeille_y <= max_y:
        jeu["joueurs"][abeille["proprietaire"]]["stock"] += abeille["nectar"]
        print(f">> Dépôt ! {abeille['proprietaire']} gagne {abeille['nectar']} nectar.")
        abeille["nectar"] = 0