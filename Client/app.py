import tkinter as tk
import threading
import socket
import os
from network_client import NetworkClient
from login_frame import LoginFrame
from main_frame import MainFrame

class App(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("NOTE NET GUI Client")
        self.geometry("900x700")

        self.current_email = None
        self.current_username = None

        # P2P Portunu sorabiliriz veya rastgele atayabiliriz. 
        # Şimdilik sabit veya input ile alabilirsin. 
        # Test ederken çakışmasın diye burayı elle değiştirebilirsin (6001, 6002 vs.)
        self.p2p_port = 6001 

        # P2P Listener'ı (Sunucu Modu) Başlat
        self.is_running = True
        self.listener_thread = threading.Thread(target=self.start_p2p_listener, daemon=True)
        self.listener_thread.start()

        self.client = NetworkClient()
        try:
            self.client.connect()
        except:
            print("Sunucuya bağlanılamadı! Tracker açık mı?")

        self.login_frame = LoginFrame(self, self, self.client)
        self.main_frame = MainFrame(self, self, self.client)

        self.login_frame.pack(fill="both", expand=True)

    def show_main_frame(self):
        self.login_frame.pack_forget()
        self.main_frame.pack(fill="both", expand=True)

    def start_p2p_listener(self):
        """Senin eski kodundaki dinleme mantığı"""
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            listener.bind(('0.0.0.0', self.p2p_port))
            listener.listen()
            print(f"[GUI] P2P Listener {self.p2p_port} portunda çalışıyor.")
        except OSError:
            print(f"HATA: {self.p2p_port} portu dolu! Başka port seçin.")
            return

        while self.is_running:
            try:
                listener.settimeout(1.0)
                conn, addr = listener.accept()
                
                # DEMO AMAÇLI: İstenen dosyayı gönder
                # Gerçekte dosya adı karşıdan istenir ama senin demonda sabitti.
                file_to_send = 'Client/vize_notlari.pdf'
                
                if os.path.exists(file_to_send):
                    with open(file_to_send, 'rb') as f:
                        while True:
                            data = f.read(4096)
                            if not data: break
                            conn.send(data)
                conn.close()
            except socket.timeout:
                continue
            except:
                break

if __name__ == "__main__":
    app = App()
    app.mainloop()