
import os
import json
import base64

from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import serialization


class GestionChiffrement:

    def genererCleSession(self, secret, salt):
        """Dériver une clé AES-256 à partir du secret partagé"""

        hkdf = HKDF(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            info=b"messagerie-e2e-v1"
        )

        return hkdf.derive(secret)

    def chiffrerMessage(self, message, cle_publique_destinataire):
        """Chiffrer un message pour un destinataire"""

        # Générer une clé éphémère pour ce message
        cle_ephemere = x25519.X25519PrivateKey.generate()

        # Établir le secret partagé
        secret = cle_ephemere.exchange(
            cle_publique_destinataire
        )

        # Générer un sel
        salt = os.urandom(16)

        # Dériver la clé AES
        cle_session = self.genererCleSession(secret, salt)

        # Générer le nonce AES-GCM
        nonce = os.urandom(12)

        # Chiffrer le message
        aes = AESGCM(cle_session)

        contenu_chiffre = aes.encrypt(
            nonce,
            message.encode("utf-8"),
            None
        )

        # Exporter la clé publique éphémère
        cle_publique_ephemere = cle_ephemere.public_key().public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

        # Préparer le message transportable
        paquet = {
            "version": 1,
            "cle_ephemere": base64.b64encode(
                cle_publique_ephemere
            ).decode("ascii"),

            "salt": base64.b64encode(salt).decode("ascii"),

            "nonce": base64.b64encode(nonce).decode("ascii"),

            "contenu_chiffre": base64.b64encode(
                contenu_chiffre
            ).decode("ascii")
        }

        return json.dumps(paquet)

    def dechiffrerMessage(self, paquet, paire_cles):
        """Déchiffrer un message reçu"""

        try:
            data = json.loads(paquet)

            if data["version"] != 1:
                raise ValueError("Version inconnue")

            # Récupérer les données
            cle_ephemere = base64.b64decode(
                data["cle_ephemere"],
                validate=True
            )

            salt = base64.b64decode(
                data["salt"],
                validate=True
            )

            nonce = base64.b64decode(
                data["nonce"],
                validate=True
            )

            contenu_chiffre = base64.b64decode(
                data["contenu_chiffre"],
                validate=True
            )

            # Reconstruire la clé publique éphémère
            cle_publique_ephemere = (
                x25519.X25519PublicKey.from_public_bytes(
                    cle_ephemere
                )
            )

            # Calculer le même secret partagé
            secret = paire_cles.clePrivee.exchange(
                cle_publique_ephemere
            )

            # Dériver la même clé AES
            cle_session = self.genererCleSession(
                secret,
                salt
            )

            # Déchiffrer et vérifier l'authenticité du contenu
            aes = AESGCM(cle_session)

            message = aes.decrypt(
                nonce,
                contenu_chiffre,
                None
            )

            return message.decode("utf-8")

        except Exception as e:
            raise ValueError(
                "Échec du déchiffrement ou vérification d'intégrité."
            ) from e

    def verifierIntegrite(self, paquet, paire_cles):
        """Vérifier l'intégrité en tentant le déchiffrement"""

        try:
            self.dechiffrerMessage(paquet, paire_cles)
            return True

        except ValueError:
            return False
