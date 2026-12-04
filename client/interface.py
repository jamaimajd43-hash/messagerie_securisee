

# client/interface.py

import tkinter as tk
from tkinter import messagebox, simpledialog
import base64

from client.connection import Connection
from client.message_handler import MessageHandler

from encryption.gestion_cles import GestionCles


class ChatInterface:

    def __init__(self, root):

        self.root = root
        self.root.title("Messagerie chiffrée E2E")
        self.root.geometry("650x550")

        # Identification de l'utilisateur
        self.username = simpledialog.askstring(
            "Connexion",
            "Entrez votre nom d'utilisateur :",
            parent=root
        )

        if not self.username or not self.username.strip():
            root.destroy()
            return

        self.username = self.username.strip()

        # Gestion des clés
        self.gestion_cles = GestionCles()

        try:
            self.paire_cles = self.gestion_cles.chargerCles(
                self.username
            )

        except FileNotFoundError:

            self.paire_cles = self.gestion_cles.genererPaireCles()

            self.gestion_cles.sauvegarderCles(
                self.paire_cles,
                self.username
            )

        # Exporter la clé publique
        public_bytes = self.gestion_cles.publierClePublique(
            self.paire_cles
        )

        public_key = base64.b64encode(
            public_bytes
        ).decode("ascii")

        # Interface graphique
        self.create_interface()

        # Connexion
        self.connection = Connection()

        self.handler = MessageHandler(
            self.connection,
            self.paire_cles,
            self.display_message
        )

        connected = self.connection.connect(
            self.username,
            public_key,
            self.handler.handle_event
        )

        if connected:
            self.status_label.config(
                text="Connecté au serveur",
                fg="green"
            )
        else:
            self.status_label.config(
                text="Connexion échouée",
                fg="red"
            )

            messagebox.showerror(
                "Erreur",
                "Impossible de contacter le serveur."
            )

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.disconnect
        )

    def create_interface(self):

        # Titre
        title = tk.Label(
            self.root,
            text="Messagerie sécurisée",
            font=("Arial", 18, "bold")
        )

        title.pack(pady=10)

        # Statut
        self.status_label = tk.Label(
            self.root,
            text="Connexion...",
            fg="orange"
        )

        self.status_label.pack()

        # Destinataire
        recipient_frame = tk.Frame(self.root)
        recipient_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(
            recipient_frame,
            text="Destinataire :"
        ).pack(side="left")

        self.recipient_entry = tk.Entry(
            recipient_frame,
            font=("Arial", 11)
        )

        self.recipient_entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=10
        )

        # Zone des messages
        self.chat_area = tk.Text(
            self.root,
            state="disabled",
            wrap="word",
            font=("Arial", 11)
        )

        self.chat_area.pack(
            padx=10,
            pady=10,
            fill="both",
            expand=True
        )

        # Zone de saisie
        self.message_entry = tk.Entry(
            self.root,
            font=("Arial", 12)
        )

        self.message_entry.pack(
            padx=10,
            pady=5,
            fill="x"
        )

        self.message_entry.bind(
            "<Return>",
            self.send_message
        )

        # Bouton envoyer
        self.send_button = tk.Button(
            self.root,
            text="Envoyer",
            command=self.send_message,
            bg="#2878D0",
            fg="white"
        )

        self.send_button.pack(pady=10)

        # Bouton déconnexion
        self.disconnect_button = tk.Button(
            self.root,
            text="Déconnexion",
            command=self.disconnect
        )

        self.disconnect_button.pack(pady=5)

    def display_message(self, expediteur, message):
        """Afficher les messages dans Tkinter."""

        self.root.after(
            0,
            self.update_chat,
            expediteur,
            message
        )

    def update_chat(self, expediteur, message):

        self.chat_area.config(state="normal")

        self.chat_area.insert(
            tk.END,
            f"{expediteur} : {message}\n\n"
        )

        self.chat_area.config(state="disabled")

        self.chat_area.see(tk.END)

    def send_message(self, event=None):

        message = self.message_entry.get().strip()

        destinataire = self.recipient_entry.get().strip()

        if not message:
            return

        if not destinataire:
            messagebox.showwarning(
                "Attention",
                "Veuillez saisir un destinataire."
            )
            return

        success = self.handler.send_message(
            self.username,
            destinataire,
            message
        )

        if success:
            self.message_entry.delete(0, tk.END)

    def disconnect(self):

        self.connection.disconnect()
        self.root.destroy()


if __name__ == "__main__":

    root = tk.Tk()

    app = ChatInterface(root)

    root.mainloop()
