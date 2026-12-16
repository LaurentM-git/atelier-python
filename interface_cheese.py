"""Interface fournie. Aucune règle de calcul des fromages ici."""
import tkinter as tk
from PIL import Image, ImageTk
from random import randint, shuffle
from time import perf_counter
from math import hypot

LARGEUR, HAUTEUR, TAILLE = 640, 320, 86


def positions(aleatoire):
    fixes = [(x, y) for y in (85, 235) for x in (100, 320, 540)]
    if not aleatoire:
        return fixes
    # Six disques de rayon 65 : leurs images ne se chevauchent pas.
    resultat = []
    for _ in range(1200):
        x, y = randint(65, LARGEUR-65), randint(65, HAUTEUR-65)
        if all(hypot(x-a, y-b) >= 132 for a, b in resultat):
            resultat.append((x, y))
            if len(resultat) == 6:
                return resultat
    shuffle(fixes)
    return [(x+randint(-8, 8), y+randint(-5, 5)) for x, y in fixes]


class Interface:
    def __init__(self, lancer_des, nombre_fromages, nouveau_score, duree_max, fonction_positions=None, fonction_orientations=None):
        self.tirer = lancer_des
        self.calculer = nombre_fromages
        self.notation = nouveau_score
        self.limite = duree_max
        self.fonction_positions = fonction_positions
        self.fonction_orientations = fonction_orientations
        self.faces = charger_faces()
        self.root = tk.Tk()
        self.root.title('Cheese Master — Atelier Python')
        self.score = 0
        self.manche = 0
        self.generation = 0
        self.niveau = 1
        self.etat = 'pret'
        self.photos = []
        self.root.configure(bg='#f6f5f1')
        tk.Label(self.root, text='CHEESE MASTER', font=('Arial', 21, 'bold')).pack(pady=5)
        self.info = tk.Label(self.root, text=self.texte_info(), font=('Arial', 13))
        self.info.pack()
        self.chrono = tk.Label(self.root, text=f'Temps autorisé : {self.limite:g} s', font=('Arial', 16, 'bold'))
        self.chrono.pack()
        self.canvas = tk.Canvas(self.root, width=LARGEUR, height=HAUTEUR, bg='#f6ecd2', highlightthickness=0)
        self.canvas.pack(padx=8, pady=5)
        options = tk.Frame(self.root); options.pack(pady=3)
        self.boutons_niveau = []
        for n, texte in enumerate(('1 — Fixes', '2 — Positions', '3 — Positions + rotations'), 1):
            b = tk.Button(options, text=texte, command=lambda n=n:self.choisir(n))
            b.pack(side='left', padx=3)
            self.boutons_niveau.append(b)
        commandes = tk.Frame(self.root); commandes.pack(pady=4)
        self.lancer = tk.Button(commandes, text='Lancer les dés', command=self.lance)
        self.lancer.pack(side='left', padx=5)
        tk.Button(commandes, text='Recommencer', command=self.reset).pack(side='left', padx=5)
        tk.Label(self.root, text='Combien reste-t-il de fromages ?', font=('Arial', 13, 'bold')).pack()
        self.boutons = []
        for debut, fin in ((0, 7), (7, 13)):
            ligne = tk.Frame(self.root); ligne.pack(pady=2)
            for n in range(debut, fin):
                b = tk.Button(ligne, text=str(n), width=4, state='disabled', command=lambda n=n:self.repond(n))
                b.pack(side='left', padx=2)
                self.boutons.append(b)
        self.message = tk.Label(self.root, text='Choisis un niveau et lance les dés.', wraplength=620)
        self.message.pack(pady=5)
        self.choisir(1)

    def texte_info(self):
        return f'Score : {self.score}    |    Manche : {self.manche}    |    Niveau : {self.niveau}'

    def choisir(self, n):
        if self.etat != 'pret':
            return
        self.niveau = n
        self.info.config(text=self.texte_info())
        for i,b in enumerate(self.boutons_niveau, 1):
            b.config(state='disabled' if i == n else 'normal')

    def reset(self):
        self.generation += 1
        self.score = self.manche = 0
        self.etat = 'pret'
        self.canvas.delete('all')
        self.photos = []
        self.info.config(text=self.texte_info())
        self.chrono.config(text=f'Temps autorisé : {self.limite:g} s', fg='black')
        self.message.config(text='Nouvelle partie !')
        self.lancer.config(state='normal')
        for b in self.boutons:
            b.config(state='disabled')
        self.choisir(self.niveau)

    def lance(self):
        if self.etat != 'pret':
            return
        tirage = self.tirer()
        if not isinstance(tirage, (list, tuple)) or len(tirage) != 6 or any(type(f) is not int or not 1 <= f <= 6 for f in tirage):
            raise ValueError('lancer_des doit renvoyer six entiers entre 1 et 6.')
        solution = self.calculer(tirage)
        if type(solution) is not int or not 0 <= solution <= 12:
            raise ValueError('nombre_fromages doit renvoyer un entier entre 0 et 12.')
        self.solution = solution
        self.etat = 'affichage'
        self.manche += 1
        self.generation += 1
        generation = self.generation
        self.lancer.config(state='disabled')
        for b in self.boutons_niveau:
            b.config(state='disabled')
        self.photos = dessiner(self.canvas, self.faces, tirage, self.niveau,
                               self.fonction_positions, self.fonction_orientations)
        self.info.config(text=self.texte_info())
        self.chrono.config(text=f'{self.limite:.1f} s', fg='black')
        self.message.config(text='Observe les dés et réponds !')
        self.root.after(50, lambda:self.active(generation))

    def active(self, generation):
        if self.generation != generation or self.etat != 'affichage':
            return
        self.debut = perf_counter()
        self.etat = 'jeu'
        for b in self.boutons:
            b.config(state='normal')
        self.actualise(generation)

    def actualise(self, generation):
        if self.etat != 'jeu' or self.generation != generation:
            return
        duree = perf_counter() - self.debut
        if duree <= self.limite:
            self.chrono.config(text=f'{max(0,self.limite-duree):.1f} s', fg='black')
        else:
            self.chrono.config(text=f'Hors délai : +{duree-self.limite:.1f} s', fg='red')
        self.root.after(100, lambda:self.actualise(generation))

    def repond(self, n):
        if self.etat != 'jeu':
            return
        duree = perf_counter() - self.debut
        ancien = self.score
        self.score = self.notation(self.score, n, self.solution, duree, self.limite)
        delta = self.score - ancien
        self.etat = 'pret'
        for b in self.boutons:
            b.config(state='disabled')
        self.lancer.config(state='normal')
        self.choisir(self.niveau)
        self.chrono.config(text=f'Temps de réponse : {duree:.2f} s', fg='red' if duree>self.limite else 'black')
        verdict = 'Réponse fausse' if n != self.solution else ('Bonne réponse hors délai' if duree > self.limite else 'Bonne réponse dans les temps')
        self.message.config(text=f'{verdict} : {delta:+d} point(s). Solution : {self.solution}.')


def jouer(lancer_des, nombre_fromages, nouveau_score, duree_max=5,
          fonction_positions=None, fonction_orientations=None):
    if duree_max <= 0:
        raise ValueError('La durée maximale doit être strictement positive.')
    application = Interface(lancer_des, nombre_fromages, nouveau_score, duree_max,
                            fonction_positions, fonction_orientations)
    application.root.mainloop()
    return application


# Outils de visualisation pour les étapes intermédiaires de l'atelier.
def charger_faces():
    atlas = Image.open('faces_test.png').convert('RGBA')
    if atlas.size != (768, 768):
        raise ValueError('La planche doit mesurer 768 x 768 pixels.')
    return [[atlas.crop((d*128,f*128,(d+1)*128,(f+1)*128)).resize(
        (TAILLE, TAILLE), Image.Resampling.LANCZOS) for f in range(6)] for d in range(6)]


def verifier_tirage(tirage):
    if not isinstance(tirage, (list, tuple)) or len(tirage) != 6 or any(type(f) is not int or not 1 <= f <= 6 for f in tirage):
        raise ValueError('Le tirage doit contenir six entiers entre 1 et 6.')


def dessiner(canvas, faces, tirage, niveau, fonction_positions=None, fonction_orientations=None):
    verifier_tirage(tirage)
    if niveau not in (1, 2, 3):
        raise ValueError('Le niveau doit être 1, 2 ou 3.')
    centres = fonction_positions() if niveau >= 2 and fonction_positions is not None else positions(niveau >= 2)
    angles = fonction_orientations() if niveau == 3 and fonction_orientations is not None else [randint(0,359) for _ in range(6)] if niveau == 3 else [0]*6
    if len(centres) != 6 or len(angles) != 6:
        raise ValueError('Il faut six positions et six angles.')
    canvas.delete('all')
    photos = []
    for d, (x, y) in enumerate(centres):
        im = faces[d][tirage[d]-1]
        if angles[d] != 0:
            im = im.rotate(angles[d], expand=True, resample=Image.Resampling.BICUBIC)
        photo = ImageTk.PhotoImage(im)
        photos.append(photo)
        canvas.create_image(x, y, image=photo)
    return photos


class Visualisation:
    def __init__(self, tirer, calculer=None, niveau=1, fixe=False,
                 fonction_positions=None, fonction_orientations=None):
        self.tirer, self.calculer = tirer, calculer
        self.fonction_positions = fonction_positions
        self.fonction_orientations = fonction_orientations
        self.niveau = niveau
        self.faces = charger_faces()
        self.photos = []
        self.root = tk.Tk()
        self.root.title('Cheese Master - Visualisation')
        tk.Label(self.root, text='CHEESE MASTER - Entraînement', font=('Arial', 18, 'bold')).pack(pady=5)
        self.canvas = tk.Canvas(self.root, width=LARGEUR, height=HAUTEUR, bg='#f6ecd2', highlightthickness=0)
        self.canvas.pack(padx=8, pady=5)
        self.message = tk.Label(self.root, text='', wraplength=620)
        self.message.pack(pady=5)
        tk.Button(self.root, text='Afficher à nouveau' if fixe else 'Lancer les dés', command=self.afficher).pack(pady=5)
        self.afficher()

    def afficher(self):
        tirage = self.tirer()
        verifier_tirage(tirage)
        self.photos = dessiner(self.canvas, self.faces, tirage, self.niveau,
                               self.fonction_positions, self.fonction_orientations)
        texte = 'Tirage : ' + str(tirage)
        if self.calculer is not None:
            resultat = self.calculer(tirage)
            texte += '    |    Fromages selon votre programme : ' + str(resultat)
        self.message.config(text=texte)


def afficher_des(tirage, niveau=1):
    application = Visualisation(lambda: tirage, niveau=niveau, fixe=True)
    application.root.mainloop()
    return application


def tester_lancer(lancer_des, niveau=1, fonction_positions=None, fonction_orientations=None):
    application = Visualisation(lancer_des, niveau=niveau,
                                fonction_positions=fonction_positions,
                                fonction_orientations=fonction_orientations)
    application.root.mainloop()
    return application


def tester_comptage(lancer_des, nombre_fromages, niveau=1):
    application = Visualisation(lancer_des, nombre_fromages, niveau=niveau)
    application.root.mainloop()
    return application
