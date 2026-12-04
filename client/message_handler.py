

# client/message_handler.py

import base64

from cryptography.hazmat.primitives.asymmetric import x25519

from encryption.gestion_chiffrement import GestionChiffrement


class MessageHandler:

    def __init__(self, connection, paire_cles, callback):

        self.connection = connection
        self.paire_cles = paire_cles
        self.callback = callback

        self.chiffrement = GestionChiffrement()

        # Annuaire des clés publiques
        self.public_keys = {}

    def handle_event(self, data):
        """Traiter les événements reçus du serveur."""

        event_type = data.get("type")

        if event_type == "directory":

            self.public_keys = data["keys"]

            self.callback(
                "SYSTEM",
                "Annuaire des utilisateurs mis à jour."
            )

        elif event_type == "message":

            expediteur = data["from"]
            packet = data["packet"]

            try:
                message = self.chiffrement.dechiffrerMessage(
                    packet,
                    self.paire_cles
                )

                self.callback(expediteur, message)

            except ValueError:
                self.callback(
                    expediteur,
                    "[Message invalide ou impossible à déchiffrer]"
                )

        elif event_type == "error":

            self.callback("SYSTEM", data["message"])

        elif event_type == "disconnected":

            self.callback(
                "SYSTEM",
                "Connexion au serveur perdue."
            )

    def send_message(self, expediteur, destinataire, message):
        """Chiffrer et envoyer un message."""

        if destinataire not in self.public_keys:
            self.callback(
                "SYSTEM",
                "Clé publique du destinataire indisponible."
            )
            return False

        try:
            # Décoder la clé publique de Bob
            public_bytes = base64.b64decode(
                self.public_keys[destinataire],
                validate=True
            )

            cle_publique = x25519.X25519PublicKey.from_public_bytes(
                public_bytes
            )

            # Chiffrement du message
            packet = self.chiffrement.chiffrerMessage(
                message,
                cle_publique
            )

            # Envoi du message chiffré
            success = self.connection.send_message(
                destinataire,
                packet
            )

            if success:
                self.callback("Moi", message)

            return success

        except (ValueError, TypeError) as e:

            self.callback("SYSTEM", "Erreur de chiffrement.")
            print(e)

            return False
