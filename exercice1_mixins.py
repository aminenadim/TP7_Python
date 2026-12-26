import json
from abc import ABC, abstractmethod
from datetime import datetime


class Horodatable:
    def horodatage(self):
        print(f"[LOG] Action à {datetime.now()}")


class Validable(ABC):
    @abstractmethod
    def champs_obligatoires(self):
        """Noms des attributs qui ne doivent pas être vides."""

    def valider(self):
        for champ in self.champs_obligatoires():
            if not getattr(self, champ, None):
                raise ValueError(f"{champ.capitalize()} manquant")
        print("Validation OK")


class Serializable(ABC):
    @abstractmethod
    def to_dict(self):
        """Données à sérialiser."""

    def to_json(self):
        return json.dumps(self.to_dict(), ensure_ascii=False)


class Historisable:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._historique = []

    def enregistrer_action(self, action):
        self._historique.append((datetime.now(), action))

    @property
    def historique(self):
        return tuple(self._historique)


class Document(Horodatable, Validable, Serializable, Historisable):
    def __init__(self, titre, contenu):
        super().__init__()
        self.titre = titre
        self.contenu = contenu

    def champs_obligatoires(self):
        return ("titre",)

    def to_dict(self):
        return {"titre": self.titre, "contenu": self.contenu}

    def sauvegarder(self):
        self.horodatage()
        self.valider()
        self.enregistrer_action("sauvegarde")
        print(f"Document '{self.titre}' sauvegardé.")


if __name__ == "__main__":
    doc = Document("Rapport", "Contenu important")
    doc.sauvegarder()

    print(doc.to_json())
    for date, action in doc.historique:
        print(f"{date:%d/%m/%Y %H:%M:%S} : {action}")

    try:
        Document("", "Sans titre").sauvegarder()
    except ValueError as e:
        print("Erreur:", e)

    print("MRO :", [c.__name__ for c in Document.__mro__])
