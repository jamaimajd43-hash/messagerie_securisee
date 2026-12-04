
# server/server.py

import socket
import threading
import json

clients = {}
clients_lock = threading.Lock()


def send_json(client, data):
    """Envoyer un objet JSON avec délimitation par ligne."""
    raw = json.dumps(data).encode("utf-8") + b"\n"
    client.sendall(raw)


def broadcast_directory():
    """Envoyer l'annuaire des clés publiques aux clients."""

    with clients_lock:
        directory = {
            username: info["public_key"]
            for username, info in clients.items()
        }

        recipients = list(clients.values())

    for info in recipients:
        try:
            send_json(info["socket"], {
                "type": "directory",
                "keys": directory
            })
        except OSError:
            pass


def handle_client(client, address):
    username = None
    buffer = b""

    try:
        while True:
            chunk = client.recv(4096)

            if not chunk:
                break

            buffer += chunk

            while b"\n" in buffer:
                line, buffer = buffer.split(b"\n", 1)

                if not line:
                    continue

                data = json.loads(line.decode("utf-8"))

                # Inscription d'un utilisateur
                if data["type"] == "register":

                    new_username = data["username"]
                    public_key = data["public_key"]

                    if not new_username or len(new_username) > 64:
                        raise ValueError("Identifiant invalide")

                    if len(public_key) != 44:
                        raise ValueError("Clé publique invalide")

                    with clients_lock:
                        if new_username in clients:
                            send_json(client, {
                                "type": "error",
                                "message": "Utilisateur déjà connecté"
                            })
                            return

                        username = new_username

                        clients[username] = {
                            "socket": client,
                            "public_key": public_key
                        }

                    print(username, "est connecté")

                    broadcast_directory()

                # Transmission d'un message
                elif data["type"] == "message":

                    if username is None:
                        continue

                    destination = data["to"]
                    packet = data["packet"]

                    with clients_lock:
                        recipient = clients.get(destination)

                    if recipient:
                        send_json(recipient["socket"], {
                            "type": "message",
                            "from": username,
                            "packet": packet
                        })
                    else:
                        send_json(client, {
                            "type": "error",
                            "message": "Destinataire non connecté"
                        })

    except (OSError, ValueError, KeyError, json.JSONDecodeError) as e:
        print("Erreur :", e)

    finally:

        if username:
            with clients_lock:
                if (
                    username in clients
                    and clients[username]["socket"] is client
                ):
                    del clients[username]

            broadcast_directory()
            print(username, "est déconnecté")

        client.close()


def start_server():

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind(("0.0.0.0", 12345))
    server.listen()

    print("Serveur de messagerie démarré...")

    while True:

        client, address = server.accept()

        thread = threading.Thread(
            target=handle_client,
            args=(client, address),
            daemon=True
        )

        thread.start()


if __name__ == "__main__":
    start_server()
