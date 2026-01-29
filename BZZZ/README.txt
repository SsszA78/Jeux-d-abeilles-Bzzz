========================================================================
PROJET SAE 1.01 : JEU DE STRATÉGIE "BZZZ"
Auteurs : El Mourabiti Suleyman, Bilal Zekhnini, Moufdi Lenouar 
========================================================================

--- 1. DESCRIPTION DU PROJET ---
Ce projet est une implémentation complète du jeu de stratégie au tour par tour "BZZZ".
Quatre colonies d'abeilles s'affrontent sur une grille de 16x16 cases pour récolter le
maximum de nectar.

--- 2. FICHIERS DU PROJET ---
Assurez-vous d'avoir tous ces fichiers dans le même dossier :

[Code Source]
* interface.py : Le programme principal (Gère l'affichage, les clics et le menu).
* modele.py    : Le moteur du jeu (Gère les règles, les maths, les combats et les données).
* test.py      : Script de tests unitaires (Vérifie les règles critiques automatiquement).

[Ressources Graphiques]
* ouvriere.png, eclaireuse.png, bourdon.png : Images des unités.
* fleur.png : Image des fleurs.
* herbe.png : Image du fond 

--- 3. COMMENT LANCER LE JEU ---
Prérequis : Avoir Python 3 installé 

1. Ouvrez un terminal (invite de commande) dans le dossier du projet.
2. Exécutez la commande suivante :
   python interface.py

3. Une fenêtre de configuration s'ouvre :
   Entrez le nombre de joueurs actifs (1, 2, 3 ou 4).

--- 4. COMMANDES ET INTERFACE ---
Le jeu se joue entièrement à la souris.

* Clic Gauche sur une Ruche : 
  Si c'est votre tour et que la ruche est vide, ouvre le menu d'achat à droite.

* Clic Gauche sur le Menu d'Achat : 
  Sélectionne le type d'abeille à produire (Ouvrière, Éclaireuse, Bourdon). Coût unique : 5 Nectar.

* Clic Gauche sur une de vos Abeilles : 
  Sélectionne l'abeille (encadrée en blanc).

* Clic Gauche sur une case vide (avec abeille sélectionnée) : 
  Déplace l'abeille (Portée : 1 case). 
  Rappel : Seule l'Éclaireuse peut se déplacer en diagonale.

* Clic Gauche sur une Fleur (avec abeille sélectionnée) : 
  Butine la fleur. Le nectar est ajouté au stock de l'abeille (capacité selon le type).

* Clic Droit : 
  Annule la sélection ou l'action en cours.

* Bouton "FIN TOUR" (Orange) : 
  Valide la fin du tour, lance les combats éventuels et passe au joueur suivant.

--- 5. FONCTIONNALITÉS IMPLÉMENTÉES ---

[Respect des Règles Officielles]
- Gestion stricte des déplacements (Zone d'exclusion ennemie, interdiction diagonale sauf éclaireuse).
- Gestion des capacités de nectar (12 pour ouvrière, 3 éclaireuse, 1 bourdon).
- Dépôt automatique du nectar une fois rentré à la base.

[Ergonomie]
- Pop-up de démarrage pour choisir le nombre de joueurs.
- Affichage clair des scores et du tour actuel.
- Indicateurs visuels : Croix rouge (KO), Chiffre bleu (Nectar transporté).

--- 6. TESTS UNITAIRES ---
Des tests automatisés valident la logique du modèle (coûts, interdiction diagonale, statistiques de combat).
Pour les lancer :
   python test.py

Le résultat "OK" dans la console confirme que le moteur respecte les règles.

--- 7. CONDITIONS DE VICTOIRE ---
Le jeu s'arrête si :
1. Temps écoulé (300 tours).
2. Victoire Blitzkrieg (Un joueur possède > 50% du nectar total initial).
3. Épuisement (Plus aucun nectar sur la carte ni sur les abeilles).

L'écran de fin affiche le vainqueur ou "MATCH NUL" en cas d'égalité parfaite.