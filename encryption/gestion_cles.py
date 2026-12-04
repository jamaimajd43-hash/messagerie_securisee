
import os
import hashlib

from cryptography.hazmat.primitives.asymmetric import x25519
from cryptography.hazmat.primitives import serialization

from encryption.paire_cles import PaireCles


class GestionCles:

    def genererPaireCles(self):
        """Générer une paire de clés X25519"""

        cle_privee = x25519.X25519PrivateKey.generate()
        cle_publique = cle_privee.public_key()

        return PaireCles(cle_publique, cle_privee)

    def publierClePublique(self, paire):
        """Exporter la clé publique en bytes"""

        return paire.clePublique.public_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PublicFormat.Raw
        )

    def calculerEmpreinte(self, cle_publique):
        """Calculer l'empreinte SHA-256"""

        empreinte = hashlib.sha256(cle_publique).hexdigest()

        return empreinte

    def verifierChangementCle(self, ancienne_cle, nouvelle_cle):
        """Détecter un changement de clé publique"""

        ancienne = self.calculerEmpreinte(ancienne_cle)
        nouvelle = self.calculerEmpreinte(nouvelle_cle)

        return ancienne == nouvelle

    def sauvegarderCles(self, paire, nom):
        """Sauvegarder les clés localement"""

        dossier = "keys"
        os.makedirs(dossier, exist_ok=True)

        chemin_prive = os.path.join(dossier, nom + "_private.key")
        chemin_public = os.path.join(dossier, nom + "_public.key")

        private_bytes = paire.clePrivee.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption()
        )

        public_bytes = self.publierClePublique(paire)

        # Sauvegarde de la clé privée
        with open(chemin_prive, "wb") as f:
            f.write(private_bytes)

        # Sauvegarde de la clé publique
        with open(chemin_public, "wb") as f:
            f.write(public_bytes)

        # Protéger la clé privée sur les systèmes compatibles
        try:
            os.chmod(chemin_prive, 0o600)
        except OSError:
            pass

        return chemin_public, chemin_prive

    def chargerCles(self, nom):
        """Charger une paire de clés existante"""

        dossier = "keys"

        chemin_prive = os.path.join(
            dossier, nom + "_private.key"
        )

        chemin_public = os.path.join(
            dossier, nom + "_public.key"
        )

        with open(chemin_prive, "rb") as f:
            private_bytes = f.read()

        with open(chemin_public, "rb") as f:
            public_bytes = f.read()

        cle_privee = x25519.X25519PrivateKey.from_private_bytes(
            private_bytes
        )

        cle_publique = x25519.X25519PublicKey.from_public_bytes(
            public_bytes
        )

        return PaireCles(cle_publique, cle_privee)
