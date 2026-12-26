from datetime import datetime


class ValidationMixin:
    """Valide le titre à chaque affectation."""

    @property
    def titre(self):
        return self._titre

    @titre.setter
    def titre(self, valeur):
        if not isinstance(valeur, str) or not valeur.strip():
            raise ValueError("Le titre est obligatoire.")
        self._titre = valeur.strip()


class HistoriqueMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._historique = []

    def enregistrer_version(self, ancienne):
        self._historique.append((datetime.now(), ancienne))

    @property
    def historique(self):
        return tuple(self._historique)

    def afficher_historique(self):
        if not self._historique:
            print("Aucune ancienne version.")
        for numero, (date, texte) in enumerate(self._historique, 1):
            print(f"Version {numero} (remplacée le "
                  f"{date:%d/%m/%Y à %H:%M:%S}) : {texte}")


class JournalisationMixin:
    def journaliser(self, message):
        print(f"[Journal] {datetime.now():%d/%m/%Y %H:%M:%S} - {message}")


class Tâche(ValidationMixin, HistoriqueMixin, JournalisationMixin):
    def __init__(self, titre, description=""):
        super().__init__()
        self.titre = titre  # validé automatiquement
        self.description = description
        self.date_creation = datetime.now()
        self.journaliser(f"Création de la tâche « {self.titre} »")

    def mettre_a_jour(self, description):
        if description == self.description:
            return
        self.enregistrer_version(self.description)
        self.description = description
        self.journaliser(f"Mise à jour de la tâche « {self.titre} »")


if __name__ == "__main__":
    tache = Tâche("Rapport mensuel", "Collecter les données")
    tache.mettre_a_jour("Analyser les données")
    tache.mettre_a_jour("Rédiger la synthèse")
    tache.afficher_historique()
    print("Description actuelle :", tache.description)

    try:
        Tâche("   ")
    except ValueError as e:
        print("Erreur:", e)
