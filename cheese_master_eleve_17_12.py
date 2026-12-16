"""Atelier Cheese Master — compléter progressivement les fonctions.
Les appels de test et d'affichage sont donnés dans la fiche.
"""
from random import randint
import interface_cheese

# Partie 3 : représentation des dés, dans l'ordre des faces 1 à 6.
de1 = ["chat", "un fromage", "chat", "deux fromages", "trois fromages", "une souris"]
de2 = ["tavervier", "un fromage", "une souris", "fromage", "tavernier", "tavernier"]  # À compléter
de3 = ["deux fromages", "trois fromages", "un fromage", "chat", "un fromage", "un fromage"]
de4 = ["roi", "deux fromages", "roi", "deux fromages", "chat", "roi"]
de5 = ["une souris", "deux souris", "une souris", "chat", "deux fromages", "un fromage"]
de6 = ["chien", "chien" ,"une souris", "un chien", "un fromage","un fromage"]
DES = [de1, de2, de3, de4, de5, de6]


def valeur_face(de, face):
    return DES[de-1][face-1]


# Partie 4 : lancer les dés.
def lancer_des():
    tirage = [0, 0, 0, 0, 0, 0]
    for i in range(6):
        tirage[i]=randint(1,6)
    return tirage


# Partie 5 : compteurs.
def compter_fromages(tirage):
    fromages = 0
    for i in range(6):
        face = valeur_face(i + 1, tirage[i])
        # À compléter
    return fromages


def compter_souris(tirage):
    ...


def compter_chats(tirage):
    ...


def compter_chiens(tirage):
    ...


def compter_rois(tirage):
    ...


def compter_taverniers(tirage):
    ...


# Partie 6 : appliquer les règles.
def nombre_fromages(tirage):
    fromages = compter_fromages(tirage)
    souris = compter_souris(tirage)
    chats = compter_chats(tirage)
    chiens = compter_chiens(tirage)
    rois = compter_rois(tirage)
    taverniers = compter_taverniers(tirage)
    # À compléter
    return fromages


# Partie 7 : score.
def nouveau_score(score, reponse, solution, duree, limite):
    ...


# Zone de tests : remplacer cet appel au fil des étapes.
interface_cheese.afficher_des([1, 1, 1, 1, 1, 1])
