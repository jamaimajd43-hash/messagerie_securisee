
from datetime import datetime


class Message:

    def __init__(
        self,
        id,
        expediteur,
        destinataire,
        contenu_chiffre,
        nonce
    ):
        self.id = id
        self.expediteur = expediteur
        self.destinataire = destinataire
        self.contenu_chiffre = contenu_chiffre
        self.nonce = nonce
        self.dateEnvoi = datetime.now()
        self.statut = "envoye"

    def afficherInformations(self):
        return {
            "id": self.id,
            "expediteur": self.expediteur,
            "destinataire": self.destinataire,
            "date": self.dateEnvoi.isoformat(),
            "statut": self.statut
        }
