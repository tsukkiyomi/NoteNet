import socket

# Varsayılanlar
DEFAULT_HOST = "127.0.0.1"
PORT = 6000   

class NetworkClient:
    def __init__(self):
        self.sock = None
        self.host = DEFAULT_HOST
        self.port = PORT

    # ARTIK IP ADRESİ ALABİLİYOR
    def connect(self, target_ip=None):
        """Sunucuya bağlanır. Eğer IP verilirse onu kullanır."""
        if target_ip:
            self.host = target_ip
        
        # Eğer zaten bağlıysa önce kapat, sonra yeni adrese bağlan
        if self.sock:
            self.close()

        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(5) # 5 saniye içinde bağlanamazsa hata versin
            self.sock.connect((self.host, self.port))
            print(f"[NETWORK] {self.host}:{self.port} adresine bağlanıldı.")
            return True
        except Exception as e:
            print(f"[HATA] Bağlantı başarısız: {e}")
            self.sock = None
            return False

    def send_cmd(self, cmd: str) -> str:
        if not self.sock:
            return "ERR BAĞLANTIYOK"

        try:
            self.sock.sendall((cmd + "\n").encode())
            data = self.sock.recv(4096).decode()
            return data
        except Exception as e:
            print(f"[HATA] Veri gönderilemedi: {e}")
            self.close()
            return "ERR BAĞLANTI_KOPTU"

    def close(self):
        if self.sock:
            try: self.sock.close()
            except: pass
            self.sock = None