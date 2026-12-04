import socket
import threading

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

client.connect(("127.0.0.1", 12345))

def receive():
    while True:
        try:
            message = client.recv(4096)
            print("\nMessage reçu :", message.decode())
        except:
            break

threading.Thread(target=receive, daemon=True).start()

while True:
    message = input("Message : ")
    client.send(message.encode())