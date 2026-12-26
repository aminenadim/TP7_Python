import csv
import io
import json
import xml.etree.ElementTree as ET
from datetime import datetime


class Serializable:
    def to_dict(self):
        # Les attributs préfixés par _ sont internes : non exportés
        return {k: v for k, v in vars(self).items() if not k.startswith("_")}

    def to_json(self):
        return json.dumps(self.to_dict(), ensure_ascii=False)

    @classmethod
    def from_json(cls, json_str):
        return cls(**json.loads(json_str))


class ExportableCSV:
    def to_csv(self):
        donnees = self.to_dict()
        tampon = io.StringIO()
        ecrivain = csv.DictWriter(tampon, fieldnames=list(donnees),
                                  delimiter=";", lineterminator="\n")
        ecrivain.writeheader()
        ecrivain.writerow(donnees)
        return tampon.getvalue()


class ExportableXML:
    def to_xml(self):
        racine = ET.Element(type(self).__name__.lower())
        for cle, valeur in self.to_dict().items():
            ET.SubElement(racine, cle).text = str(valeur)
        return ET.tostring(racine, encoding="unicode")


class Horodatable:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._cree_le = datetime.now()
        self._modifie_le = self._cree_le

    def horodater(self):
        self._modifie_le = datetime.now()


class Historisable:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._historique = []

    @property
    def historique(self):
        return tuple(self._historique)

    def enregistrer_etat(self):
        self._historique.append((datetime.now(), self.to_dict()))


class Journalisable:
    def journaliser(self, message):
        print(f"[Journal] {datetime.now()}: {message}")


class ObjetMetier(Serializable, ExportableCSV, ExportableXML,
                  Horodatable, Historisable, Journalisable):
    """Regroupe les mixins communs aux classes métiers."""

    def appliquer(self, **changements):
        inconnus = set(changements) - set(self.to_dict())
        if inconnus:
            raise AttributeError(f"Champs inconnus : {inconnus}")
        self.journaliser(
            f"Modification de l'objet {type(self).__name__} {self.id}"
        )
        self.enregistrer_etat()  # état AVANT modification
        for nom, valeur in changements.items():
            setattr(self, nom, valeur)
        self.horodater()


class Contrat(ObjetMetier):
    def __init__(self, id, description):
        super().__init__()
        self.id = id
        self.description = description

    def modifier(self, nouvelle_desc):
        self.appliquer(description=nouvelle_desc)


class Commande(ObjetMetier):
    def __init__(self, id, montant):
        super().__init__()
        self.id = id
        self.montant = montant


class Client(ObjetMetier):
    def __init__(self, id, nom):
        super().__init__()
        self.id = id
        self.nom = nom


if __name__ == "__main__":
    c = Contrat(1, "Initial")
    c.modifier("Révisé")
    print(c.to_json())
    print("Ancien état :", c.historique[0][1])
    print(c.to_csv(), end="")
    print(c.to_xml())

    commande = Commande(2, 150.0)
    commande.appliquer(montant=175.0)
    print(commande.to_json())
    print(Client.from_json('{"id": 3, "nom": "Sara"}').to_xml())
