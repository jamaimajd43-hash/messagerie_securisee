

# client/connection.py

import socket
import json
import threading


class Connection:

    def __init__(self, host="127.0.0.1", port=12345):

        self.host = host
        self.port = port

        self.client_socket = None
        self.connected = False

        self.callback = None
        self.send_lock = threading.Lock()

    def connect(self, username, public_key, callback):

        try:
            self.client_socket = socket.socket(
                socket.AF_INET,
                socket.SOCK_STREAM
            )

            self.client_socket.connect(
                (self.host, self.port)
            )

            self.connected = True
            self.callback = callback

            # Inscription sur le serveur
            self.send_json({
                "type": "register",
                "username": username,
                "public_key": public_key
            })

            threading.Thread(
                target=self.receive_messages,
                daemon=True
            ).start()

            return True

        except OSError as e:

            print("Erreur de connexion :", e)
            return False

    def send_json(self, data):

        if not self.connected:
            return False

        try:
            message = (
                json.dumps(data).encode("utf-8") + b"\n"
            )

            with self.send_lock:
                self.client_socket.sendall(message)

            return True

        except OSError:
            return False

    def send_message(self, destination, packet):

        return self.send_json({
            "type": "message",
            "to": destination,
            "packet": packet
        })

    def receive_messages(self):

        buffer = b""

        try:
            while self.connected:

                chunk = self.client_socket.recv(4096)

                if not chunk:
                    break

                buffer += chunk

                while b"\n" in buffer:

                    line, buffer = buffer.split(b"\n", 1)

                    if not line:
                        continue

                    data = json.loads(line.decode("utf-8"))

                    if self.callback:
                        self.callback(data)

        except (OSError, json.JSONDecodeError) as e:
            print("Erreur réception :", e)

        finally:
            self.disconnect()

            if self.callback:
                self.callback({
                    "type": "disconnected"
                })

    def disconnect(self):

        if self.connected:
            self.connected = False

            try:
                self.client_socket.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass

            self.client_socket.close()
