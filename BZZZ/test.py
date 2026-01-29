import unittest
import modele

class TestBZZZ(unittest.TestCase):

    def setUp(self):
        """Cette fonction s'exécute avant CHAQUE test pour remettre le jeu à zéro."""
        self.jeu = modele.initialiser_jeu()

    # --- TESTS DE BASE ---

    def test_initialisation(self):
        """Vérifie que le jeu commence bien avec 4 joueurs et du stock."""
        self.assertEqual(self.jeu["joueur_courant"], "joueur_1")
        self.assertEqual(self.jeu["joueurs"]["joueur_1"]["stock"], 10) 
        self.assertEqual(len(self.jeu["fleurs"]), 16)

    def test_cout_bourdon_correct(self):
        """Vérifie la règle : Le Bourdon doit coûter 5."""
        self.assertEqual(modele.COUT_BOURDON, 5, "ERREUR CONSTANTE: Le bourdon doit coûter 5")
        succes = modele.acheter_sur_ruche(self.jeu, 0, 0, "bourdon", 5)
        self.assertTrue(succes, "L'achat à 5 crédits devrait passer")
        self.assertEqual(self.jeu["joueurs"]["joueur_1"]["stock"], 5)

    def test_deplacement_ouvriere_diagonale(self):
        """Vérifie que l'ouvrière NE PEUT PAS aller en diagonale."""
        abeille = {"type": "ouvriere", "position": (0, 0), "proprietaire": "joueur_1", "nectar":0, "compteur_ko":0, "a_agi_ce_tour": False}
        self.jeu["abeilles"].append(abeille)
        succes = modele.deplacer_abeille(self.jeu, abeille, 1, 1)
        self.assertFalse(succes, "L'ouvrière ne doit pas aller en diagonale")

    def test_deplacement_eclaireuse_diagonale(self):
        """Vérifie que l'éclaireuse PEUT aller en diagonale."""
        abeille = {"type": "eclaireuse", "position": (0, 0), "proprietaire": "joueur_1", "nectar":0, "compteur_ko":0, "a_agi_ce_tour": False}
        self.jeu["abeilles"].append(abeille)
        succes = modele.deplacer_abeille(self.jeu, abeille, 1, 1)
        self.assertTrue(succes, "L'éclaireuse devrait pouvoir aller en diagonale")

    # --- LIMITATION D'ACTIONS ---

    def test_double_mouvement_interdit(self):
        """Vérifie qu'une abeille ne peut pas bouger 2 fois dans le même tour."""
        self.jeu["abeilles"] = [] 
        abeille = {
            "type": "ouvriere", "position": (0, 0), 
            "proprietaire": "joueur_1", "nectar": 0, "compteur_ko": 0,
            "a_agi_ce_tour": False 
        }
        self.jeu["abeilles"].append(abeille)
        
        succes_1 = modele.deplacer_abeille(self.jeu, abeille, 0, 1)
        self.assertTrue(succes_1, "Le 1er mouvement devrait fonctionner")
        
        succes_2 = modele.deplacer_abeille(self.jeu, abeille, 0, 2)
        self.assertFalse(succes_2, "Le 2ème mouvement doit être bloqué")

    def test_mouvement_puis_butinage_interdit(self):
        """Vérifie qu'on ne peut pas butiner SI on a déjà bougé."""
        self.jeu["abeilles"] = []
        self.jeu["fleurs"][(0, 1)] = 20 
        
        abeille = {
            "type": "ouvriere", "position": (0, 0), 
            "proprietaire": "joueur_1", "nectar": 0, "compteur_ko": 0,
            "a_agi_ce_tour": False
        }
        self.jeu["abeilles"].append(abeille)

        modele.deplacer_abeille(self.jeu, abeille, 0, 1) 
        
        succes_butinage = modele.butiner_fleur(self.jeu, abeille, 0, 1)
        
        self.assertFalse(succes_butinage, "Elle ne devrait pas pouvoir butiner après un mouvement")
        self.assertEqual(abeille["nectar"], 0)

    def test_reset_au_nouveau_tour(self):
        """Vérifie que le passage de tour redonne de l'énergie aux abeilles."""
        self.jeu["abeilles"] = []
        
        abeille = {
            "type": "ouvriere", 
            "position": (0, 0), 
            "proprietaire": "joueur_1", 
            "nectar": 0,       
            "compteur_ko": 0,    
            "a_agi_ce_tour": True
        }
        self.jeu["abeilles"].append(abeille)
        
        self.assertFalse(modele.deplacer_abeille(self.jeu, abeille, 0, 1))
        
        for _ in range(4):
            modele.passer_tour(self.jeu)
        
        self.assertEqual(self.jeu["joueur_courant"], "joueur_1")
        self.assertFalse(abeille["a_agi_ce_tour"], "Le marqueur doit être reset à False")
        self.assertTrue(modele.deplacer_abeille(self.jeu, abeille, 0, 1), "Elle doit pouvoir rejouer")

    # --- COMBAT ---

    def test_combat_simulation_exemple_pdf(self):
        """
        Test statistique : (Ouvrière vs Bourdon).
        Force Ouvrière=1, Bourdon=5.
        Proba Esquive = 1 / (1+5) = 1/6 (~16.66%).
        Attendu : ~16.6% de survie pour l'ouvrière.
        """
        a1 = {"type": "ouvriere", "position": (5, 5), "proprietaire": "joueur_1", "nectar": 0, "compteur_ko": 0, "a_agi_ce_tour": False}
        b1 = {"type": "bourdon", "position": (5, 6), "proprietaire": "joueur_2", "nectar": 0, "compteur_ko": 0, "a_agi_ce_tour": False}
        
        self.jeu["abeilles"] = [a1, b1]
        self.jeu["joueur_courant"] = "joueur_1" 
        
        esquives_reussies = 0
        NB_SIMULATIONS = 5000 

        for _ in range(NB_SIMULATIONS):
            a1["compteur_ko"] = 0
            b1["compteur_ko"] = 0
            modele.resoudre_escarmouches(self.jeu)
            if a1["compteur_ko"] == 0:
                esquives_reussies += 1
        
        ratio = esquives_reussies / NB_SIMULATIONS
        print(f"\n[INFO TEST] Ratio survie ouvrière vs bourdon : {ratio:.4f} (Attendu ~0.166)")
        self.assertTrue(0.14 < ratio < 0.19, "Probabilité de combat incorrecte")

if __name__ == '__main__':
    unittest.main()