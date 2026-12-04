
from encryption.gestion_cles import GestionCles
from encryption.gestion_chiffrement import GestionChiffrement

# Initialisation
gestion_cles = GestionCles()
gestion_chiffrement = GestionChiffrement()

# Alice génère sa paire de clés
alice = gestion_cles.genererPaireCles()

# Bob génère sa paire de clés
bob = gestion_cles.genererPaireCles()

# Alice récupère la clé publique de Bob
cle_publique_bob = bob.clePublique

# Message original
message = "Bonjour Bob ! Ceci est un message secret."

print("Message original :")
print(message)

# Alice chiffre le message
message_chiffre = gestion_chiffrement.chiffrerMessage(
    message,
    cle_publique_bob
)

print("\nMessage chiffré :")
print(message_chiffre)

# Bob déchiffre le message
message_dechiffre = gestion_chiffrement.dechiffrerMessage(
    message_chiffre,
    bob
)

print("\nMessage déchiffré :")
print(message_dechiffre)

# Vérification de l'intégrité
resultat = gestion_chiffrement.verifierIntegrite(
    message_chiffre,
    bob
)

print("\nIntégrité :", resultat)

# Alice ne doit pas pouvoir déchiffrer
try:
    gestion_chiffrement.dechiffrerMessage(
        message_chiffre,
        alice
    )
except ValueError:
    print("Alice ne peut pas déchiffrer le message destiné à Bob.")
