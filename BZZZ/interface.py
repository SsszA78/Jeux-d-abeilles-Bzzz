import tkinter as tk
from tkinter import simpledialog
import modele 

ABEILLE_SELECTIONNEE = None 
ACTION_ACHAT_EN_COURS = None 
BIBLIOTHEQUE_IMAGES = {} 

COULEURS_JOUEURS = {
    "joueur_1": "red", 
    "joueur_2": "blue", 
    "joueur_3": "green", 
    "joueur_4": "#D4AC0D"
}

def charger_images():
    """Tente de charger les images des abeilles et des fleurs."""
    global BIBLIOTHEQUE_IMAGES
    BIBLIOTHEQUE_IMAGES = {}
    try:
        # .subsample(X, Y) permet de réduire la taille de l'image si elle est trop grande.
        
        img_ouvriere = tk.PhotoImage(file="ouvriere.png").subsample(8, 8)
        BIBLIOTHEQUE_IMAGES["ouvriere"] = img_ouvriere
        
        img_eclaireuse = tk.PhotoImage(file="eclaireuse.png").subsample(4, 4)
        BIBLIOTHEQUE_IMAGES["eclaireuse"] = img_eclaireuse
        
        img_bourdon = tk.PhotoImage(file="bourdon.png").subsample(4, 4)
        BIBLIOTHEQUE_IMAGES["bourdon"] = img_bourdon
        
        img_fleur = tk.PhotoImage(file="fleur.png").subsample(40, 40) 
        BIBLIOTHEQUE_IMAGES["fleur"] = img_fleur
        
    except tk.TclError as erreur:
        # Si une image manque, ça ne plantera pas, mais on aura des carrés de couleur
        print(f"Attention : Impossible de charger certaines images ({erreur})")

# --- DESSIN DU PLATEAU DE JEU ---

def dessiner_terrain_et_cases(canvas):
    """Dessine la grille, l'herbe et les zones de départ COLORÉES."""
    T = modele.TAILLE_CASE
    for ligne in range(modele.NCASES):
        for colonne in range(modele.NCASES):
            pixel_x, pixel_y = colonne * T, ligne * T
            
            couleur_fond = "green" 
            bordure = None
            
            # On se demande si c'est un coin de la ruche
            if colonne == 0 and ligne == 0:
                couleur_fond = COULEURS_JOUEURS["joueur_1"] # RUCHE ROUGE
                bordure = "black"
            elif colonne == 0 and ligne == 15:
                 couleur_fond = COULEURS_JOUEURS["joueur_2"] # RUCHE BLEU
                 bordure = "black"
            elif colonne == 15 and ligne == 0:
                 couleur_fond = COULEURS_JOUEURS["joueur_3"] # RUCHE VERT 
                 bordure = "black"
            elif colonne == 15 and ligne == 15:
                 couleur_fond = COULEURS_JOUEURS["joueur_4"] # RUCHE OR 
                 bordure = "black"
                 
            # On se demande si c'est une base d'une ruche
            elif (colonne < 4 or colonne > 11) and (ligne < 4 or ligne > 11):
                couleur_fond = "khaki"
                bordure = "gray"
            
            if bordure: 
                canvas.create_rectangle(pixel_x, pixel_y, pixel_x+T, pixel_y+T, 
                                      fill=couleur_fond, outline=bordure)
            elif "herbe" in BIBLIOTHEQUE_IMAGES: 
                canvas.create_image(pixel_x + T//2, pixel_y + T//2, 
                                  image=BIBLIOTHEQUE_IMAGES["herbe"])
            else:
                canvas.create_rectangle(pixel_x, pixel_y, pixel_x+T, pixel_y+T, 
                                      fill="green")
                
def dessiner_une_abeille(canvas, abeille):
    """Dessine une seule abeille avec son statut (Nectar ou KO)."""
    T = modele.TAILLE_CASE
    colonne, ligne = abeille["position"]
    centre_x, centre_y = colonne*T + T//2, ligne*T + T//2
    
    # Sa crée un rond sur les abeilles
    couleur = COULEURS_JOUEURS.get(abeille["proprietaire"], "black")
    canvas.create_oval(centre_x-18, centre_y-18, centre_x+18, centre_y+18, outline=couleur, width=3)
    
    if abeille["type"] in BIBLIOTHEQUE_IMAGES:
        canvas.create_image(centre_x, centre_y, image=BIBLIOTHEQUE_IMAGES[abeille["type"]])
        
    # Sa met une croix rouge si l'abeille est ko et un texte bleu sur l'abeille pour le nectar
    if abeille.get("compteur_ko", 0) > 0:
        canvas.create_line(centre_x-15, centre_y-15, centre_x+15, centre_y+15, fill="red", width=3)
        canvas.create_line(centre_x+15, centre_y-15, centre_x-15, centre_y+15, fill="red", width=3)
    elif abeille["nectar"] > 0:
        canvas.create_text(centre_x, centre_y-15, text=str(abeille["nectar"]), fill="blue", font=("Arial", 10, "bold"))
        
    # Sa met un carré de selection blanc si on appuie sur l'abeille
    if abeille == ABEILLE_SELECTIONNEE:
        canvas.create_rectangle(colonne*T+2, ligne*T+2, colonne*T+T-2, ligne*T+T-2, outline="white", width=2, dash=(2,2))

# --- DESSIN DE L'INTERFACE  ---

def dessiner_bouton_achat(canvas, x, y, nom_unite, cout):
    """Dessine un bouton carré pour acheter une unité."""
    # Bordure rouge si le bouton est sélectionné
    couleur_bordure = "red" if ACTION_ACHAT_EN_COURS == nom_unite else "gray"
    
    canvas.create_rectangle(x-40, y-40, x+40, y+40, outline=couleur_bordure, width=3)
    if nom_unite in BIBLIOTHEQUE_IMAGES: 
        canvas.create_image(x, y-10, image=BIBLIOTHEQUE_IMAGES[nom_unite])
        
    canvas.create_text(x, y+25, text=nom_unite.capitalize(), font=("Arial", 9, "bold"))
    canvas.create_text(x, y+50, text=f"Coût: {cout}")

def dessiner_menu_lateral(canvas, jeu):
    """Affiche les scores, les boutons et les INFOS SUPP (Abeilles + Tour Global)."""
    Largeur_Plateau = modele.NCASES * modele.TAILLE_CASE
    Centre_Menu = Largeur_Plateau + 75
    
    canvas.create_rectangle(Largeur_Plateau, 0, Largeur_Plateau+150, 640, fill="lightgray")
    
    canvas.create_text(Centre_Menu, 20, text=f"TOUR: {jeu['joueur_courant']}", font=("Arial", 12, "bold"))
    
    # Compteur de l'effectif d'un joueur
    nb_ouv = 0
    nb_ecl = 0
    nb_bou = 0
    for b in jeu["abeilles"]:
        if b["proprietaire"] == jeu["joueur_courant"]:
            if b["type"] == "ouvriere": nb_ouv += 1
            elif b["type"] == "eclaireuse": nb_ecl += 1
            elif b["type"] == "bourdon": nb_bou += 1
            
    texte_resume = f"Troupes:\nOuvrières: {nb_ouv}\nEclaireuses: {nb_ecl}\nBourdons: {nb_bou}"
    canvas.create_text(Centre_Menu, 60, text=texte_resume, font=("Arial", 9), fill="#333333", justify="center")

    y_score_start = 110
    
    for i in range(1, 5):
        nom_j = f"joueur_{i}"
        stock = jeu["joueurs"][nom_j]["stock"]
        couleur = COULEURS_JOUEURS[nom_j]
        
        # Crée un petit point de couleur pour savoir quand un joueur doit jouer
        if nom_j == jeu["joueur_courant"]:
            canvas.create_oval(Centre_Menu-40, y_score_start + i*25 - 5, Centre_Menu-30, y_score_start + i*25 + 5, fill=couleur)
            
        canvas.create_text(Centre_Menu, y_score_start + i*25, text=f"J{i}: {stock}", fill=couleur, font=("Arial", 10, "bold"))

    # Bouton d'achat des abeilles 
    dessiner_bouton_achat(canvas, Centre_Menu, 270, "ouvriere", modele.COUT_OUVRIERE)
    dessiner_bouton_achat(canvas, Centre_Menu, 370, "eclaireuse", modele.COUT_ECLAIREUSE)
    dessiner_bouton_achat(canvas, Centre_Menu, 470, "bourdon", modele.COUT_BOURDON)

    # Bouton fin de tour
    canvas.create_rectangle(Largeur_Plateau+15, 540, Largeur_Plateau+135, 580, fill="orange", outline="black", width=2)
    canvas.create_text(Centre_Menu, 560, text="FIN TOUR", font=("Arial", 10, "bold"))

    # Info sur le nombre de tour 
    canvas.create_text(Centre_Menu, 610, 
                       text=f"Tour Global: {jeu['tour_global']} / {modele.TIME_OUT}", 
                       font=("Arial", 9, "bold"), fill="navy")
    
# --- GESTION DES CLICS ---

def traiter_clic_menu(y_souris, jeu):
    """Gère les clics dans la barre latérale (Achat ou Fin de tour)."""
    global ACTION_ACHAT_EN_COURS, ABEILLE_SELECTIONNEE
    
    if 540 < y_souris < 580:
        modele.passer_tour(jeu)
        ACTION_ACHAT_EN_COURS = None
        ABEILLE_SELECTIONNEE = None
        return

    choix = None
    
    if 230 < y_souris < 310: 
        choix = "ouvriere"      
    elif 330 < y_souris < 410: 
        choix = "eclaireuse"       
    elif 430 < y_souris < 510: 
        choix = "bourdon"
    
    if choix:
        # Si on clique sur le même bouton, on annule, sinon on sélectionne
        if ACTION_ACHAT_EN_COURS == choix:
            ACTION_ACHAT_EN_COURS = None
        else:
            ACTION_ACHAT_EN_COURS = choix
        ABEILLE_SELECTIONNEE = None 

def traiter_clic_plateau(case_x, case_y, jeu):
    """Gère les clics sur la grille (Sélection, Mouvement, Achat) SANS passer le tour."""
    global ABEILLE_SELECTIONNEE, ACTION_ACHAT_EN_COURS
    
    # On essaie d'acheter une abeille
    if ACTION_ACHAT_EN_COURS:
        couts = {
            "ouvriere": modele.COUT_OUVRIERE, 
            "eclaireuse": modele.COUT_ECLAIREUSE, 
            "bourdon": modele.COUT_BOURDON
        }
        
        # Si l'achat fonctionne, on désactive juste le mode achat
        if modele.acheter_sur_ruche(jeu, case_x, case_y, ACTION_ACHAT_EN_COURS, couts[ACTION_ACHAT_EN_COURS]):
            ACTION_ACHAT_EN_COURS = None
        return

    # JEU (Sélection / Mouvement / Butinage)
    # On regarde d'abord s'il y a une abeille sous la souris
    abeille_sous_souris = None
    for b in jeu["abeilles"]:
        if b["position"] == (case_x, case_y):
            abeille_sous_souris = b
            break

    # Si on a déjà une abeille sélectionnée, on essaie d'agir avec elle
    action_faite = False
    if ABEILLE_SELECTIONNEE:
        
        # Butinage 
        if (case_x, case_y) in jeu["fleurs"]:
            if modele.butiner_fleur(jeu, ABEILLE_SELECTIONNEE, case_x, case_y):
                modele.verifier_depot(jeu, ABEILLE_SELECTIONNEE)
                action_faite = True
        
        # Mouvement 
        elif abeille_sous_souris is None:
            if modele.deplacer_abeille(jeu, ABEILLE_SELECTIONNEE, case_x, case_y):
                modele.verifier_depot(jeu, ABEILLE_SELECTIONNEE)
                action_faite = True

        # Si une action a été faite ou si on clique ailleurs, on désélectionne
        if action_faite or ((case_x, case_y) != ABEILLE_SELECTIONNEE["position"]):
            ABEILLE_SELECTIONNEE = None

    # Si on n'a rien fait, on essaie de sélectionner une nouvelle abeille
    if not action_faite and abeille_sous_souris and abeille_sous_souris["proprietaire"] == jeu["joueur_courant"]:
        ABEILLE_SELECTIONNEE = abeille_sous_souris

def gestion_clic_principal(evenement, canvas, jeu):
    """Fonction principale appelée par Tkinter lors d'un clic."""
    global ACTION_ACHAT_EN_COURS, ABEILLE_SELECTIONNEE
    
    # Clic Droit : Annuler tout
    if evenement.num == 3:
        ACTION_ACHAT_EN_COURS, ABEILLE_SELECTIONNEE = None, None
        rafraichir_ecran(canvas, jeu)
        return

    T = modele.TAILLE_CASE
    Largeur_Plateau = modele.NCASES * T

    # On clique dans le menu ou le plateau
    if evenement.x > Largeur_Plateau:
        traiter_clic_menu(evenement.y, jeu)
    else:
        case_x = evenement.x // T
        case_y = evenement.y // T
        traiter_clic_plateau(case_x, case_y, jeu)
        
    rafraichir_ecran(canvas, jeu)

# --- MOTEUR GRAPHIQUE ---

def rafraichir_ecran(canvas, jeu):
    """Fonction principale d'affichage."""
    canvas.delete("all")
    
    # Écran de fin
    if jeu.get("gagnant"):
        dessiner_ecran_fin(canvas, jeu)
        return

    # Jeu Normal
    dessiner_terrain_et_cases(canvas)
    
    # Fleurs
    T = modele.TAILLE_CASE
    for (cx, cy), qte in jeu["fleurs"].items():
        x, y = cx*T + T//2, cy*T + T//2
        if "fleur" in BIBLIOTHEQUE_IMAGES:
            canvas.create_image(x, y, image=BIBLIOTHEQUE_IMAGES["fleur"])
        else:
            canvas.create_oval(x-10, y-10, x+10, y+10, fill="magenta", outline="white")

    # Abeilles
    for abeille in jeu["abeilles"]:
        dessiner_une_abeille(canvas, abeille)
        
    # Menu
    dessiner_menu_lateral(canvas, jeu)

def dessiner_ecran_fin(canvas, jeu):
    """Dessine l'écran de victoire ou d'égalité."""
    W, H = int(canvas['width']), int(canvas['height'])
    canvas.create_rectangle(0, 0, W, H, fill="#222222")
    
    if jeu["gagnant"] == "EGALITE":
        msg, color = "MATCH NUL !", "white"
    else:
        msg = f"VICTOIRE !\n{jeu['gagnant'].upper()}"
        color = COULEURS_JOUEURS.get(jeu["gagnant"], "white")

    canvas.create_text(W//2, H//2, text=msg, fill=color, font=("Arial", 40, "bold"), justify="center")
    canvas.create_text(W//2, H//2 + 100, text="(Fermez pour quitter)", fill="gray", font=("Arial", 12))

def lancer_le_programme():
    fenetre = tk.Tk()
    fenetre.withdraw() 
    
    # Sa ouvre le pop up pour choisir le nombre de joueur
    nb_joueurs = simpledialog.askinteger(
        "Configuration BZZZ", 
        "Nombre de joueurs actifs (1 à 4) :",
        parent=fenetre,
        minvalue=1, 
        maxvalue=4,
        initialvalue=4
    )
    
    # Si l'utilisateur clique sur annuler, on ferme tout
    if nb_joueurs is None:
        fenetre.destroy()
        return

    # On réaffiche la fenêtre principale et on lance le jeu
    fenetre.deiconify()
    fenetre.title(f"Projet BZZZ - Mode {nb_joueurs} Joueurs")
    
    # On initialise le jeu avec le nombre choisi
    jeu = modele.initialiser_jeu(nb_joueurs_actifs=nb_joueurs)
    
    Largeur = modele.NCASES * 40 + 150
    Hauteur = modele.NCASES * 40
    
    canvas = tk.Canvas(fenetre, width=Largeur, height=Hauteur, bg="white")
    canvas.pack()
    
    charger_images()
    rafraichir_ecran(canvas, jeu)
    
    canvas.bind("<Button-1>", lambda event: gestion_clic_principal(event, canvas, jeu))
    canvas.bind("<Button-3>", lambda event: gestion_clic_principal(event, canvas, jeu))
    
    fenetre.mainloop()

if __name__ == "__main__":
    lancer_le_programme()