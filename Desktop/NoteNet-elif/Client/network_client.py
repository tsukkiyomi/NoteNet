

import socket

HOST = "127.0.0.1"
PORT = 6000   

class NetworkClient:
    def __init__(self, host=HOST, port=PORT):
        self.host = host
        self.port = port
        self.sock = None

    def connect(self):
        if self.sock:
            return
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.connect((self.host, self.port))

    def send_cmd(self, cmd: str) -> str:
        if not self.sock:
            raise RuntimeError("Socket bağlı değil")

        self.sock.sendall((cmd + "\n").encode())
        data = self.sock.recv(4096).decode()
        return data

    def close(self):
        if self.sock:
            try: self.sock.close()
            except: pass
            self.sock = None
