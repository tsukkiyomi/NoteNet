import tkinter as tk
from tkinter import ttk
import threading
import socket
import os
import glob  # Dosya arama için
from network_client import NetworkClient
from login_frame import LoginFrame
from main_frame import MainFrame

# --- RENK PALETİ VE KONFİGÜRASYON ---
COLORS = {
    "bg": "#fdf2f8",           # Çok açık pembe arka plan
    "primary": "#f72585",      # Canlı Fuşya/Pembe
    "primary_hover": "#d90467",
    "secondary": "#d90467",    # Sidebar rengi
    "accent": "#4cc9f0",       # Açık Mavi (Vurgular)
    "text_dark": "#1f2937",    # Koyu Gri Yazı
    "text_light": "#ffffff",   # Beyaz Yazı
    "card_bg": "#ffffff",      # Kart Arka Planı
    "success": "#10b981",      # Yeşil
    "input_bg": "#f3f4f6"      # Input alanları için gri
}

def get_local_ip():
    """Makinenin yerel ağdaki IP adresini bulur (Örn: 192.168.1.x)"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Bu IP'ye bağlanmaya çalışmaz, sadece rotayı hesaplar
        s.connect(('10.255.255.255', 1))
        IP = s.getsockname()[0]
    except Exception:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

class App(tk.Tk):
    def __init__(self):
        super().__init__()

        # PENCERE BAŞLIĞINA IP ADRESİNİ YAZALIM
        my_ip = get_local_ip()
        self.title(f"NOTE NET Dashboard - IP Adresim: {my_ip}")
        self.geometry("1100x750")
        self.configure(bg=COLORS["bg"])

        # --- MODERN TEMA AYARLARI ---
        self.setup_styles()

        self.current_email = None
        self.current_username = None

        # P2P Port Ayarı
        self.p2p_port = 6001

        # P2P Listener Başlat
        self.is_running = True
        
        # --- HATA VEREN KISIM BURASIYDI, AŞAĞIDA FONKSİYONU TANIMLADIK ---
        self.listener_thread = threading.Thread(
            target=self.start_p2p_listener,
            daemon=True
        )
        self.listener_thread.start()

        self.client = NetworkClient()
        # Otomatik connect'i kaldırdık, login ekranında yapılacak.

        # Container Frame (Sayfa geçişleri için)
        self.container = tk.Frame(self, bg=COLORS["bg"])
        self.container.pack(fill="both", expand=True)

        self.login_frame = LoginFrame(self.container, self, self.client)
        self.main_frame = MainFrame(self.container, self, self.client)

        # İlk açılışta login ekranı gözüksün
        self.login_frame.pack(fill="both", expand=True)

    def setup_styles(self):
        """Tüm ttk bileşenleri için modern stil tanımları"""
        style = ttk.Style()
        style.theme_use("clam")

        # GENEL LABEL STİLLERİ
        style.configure(
            "TLabel",
            background=COLORS["bg"],
            foreground=COLORS["text_dark"],
            font=("Segoe UI", 12)
        )
        style.configure(
            "Header.TLabel",
            font=("Segoe UI", 24, "bold"),
            background=COLORS["card_bg"],
            foreground=COLORS["primary"]
        )
        style.configure(
            "SubHeader.TLabel",
            font=("Segoe UI", 12),
            background=COLORS["card_bg"],
            foreground="gray"
        )

        # FRAME STİLLERİ
        style.configure("TFrame", background=COLORS["bg"])
        style.configure("Card.TFrame", background=COLORS["card_bg"])
        style.configure("Sidebar.TFrame", background=COLORS["secondary"])

        # ENTRY (INPUT) STİLİ
        style.configure(
            "Modern.TEntry",
            fieldbackground=COLORS["input_bg"],
            borderwidth=0,
            padding=10
        )

        # PRIMARY BUTTON
        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 12, "bold"),
            background=COLORS["primary"],
            foreground=COLORS["text_light"],
            borderwidth=0,
            focuscolor=COLORS["primary"],
            padding=10
        )
        style.map(
            "Primary.TButton",
            background=[("active", COLORS["primary_hover"])]
        )

        # SIDEBAR BUTTON (MENÜ)
        style.configure(
            "Sidebar.TButton",
            font=("Segoe UI", 15, "bold"),
            background=COLORS["secondary"],
            foreground=COLORS["text_light"],
            anchor="w",
            borderwidth=0,
            padding=14,
            focusthickness=0,
            highlightthickness=0
        )
        style.map(
            "Sidebar.TButton",
            background=[("active", COLORS["primary"])],
            foreground=[("active", "white")],
            focuscolor=[("pressed", "none"), ("active", "none")],
            highlightcolor=[("pressed", "none"), ("active", "none")],
            highlightthickness=[("pressed", 0), ("active", 0)]
        )

        # POPUP BUTON
        style.configure(
            "Popup.TButton",
            font=("Segoe UI", 12, "bold"),
            background=COLORS["primary_hover"],
            foreground="white",
            borderwidth=0,
            padding=10
        )
        style.map(
            "Popup.TButton",
            background=[("active", COLORS["primary"])]
        )

    def show_main_frame(self):
        """Login'den sonra dashboard'a geçiş"""
        self.login_frame.pack_forget()
        self.main_frame.update_user_info()
        self.main_frame.pack(fill="both", expand=True)

    def show_login_frame(self):
        """Çıkış Yap tıklandığında login ekranına dön"""
        self.main_frame.pack_forget()
        self.current_email = None
        self.current_username = None
        self.login_frame.pack(fill="both", expand=True)

    # --- İŞTE EKSİK OLAN VE HATAYA SEBEP OLAN FONKSİYON ---
    def start_p2p_listener(self):
        """P2P dosya gönderim mantığı (Güncellenmiş - Dinamik Dosya Seçimi)"""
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
                
                # --- YENİ EKLENEN KISIM BAŞLIYOR ---
                # Gönderilecek dosyayı dinamik olarak seçiyoruz.
                # Mantık: Client klasörüne en son eklenen PDF dosyasını bul.
                
                search_path = os.path.join("Client", "Yuklenenler", "*.pdf")
                files = glob.glob(search_path)
                
                if files:
                    # En son değiştirilme tarihine göre sırala ve en yenisini al
                    latest_file = max(files, key=os.path.getctime)
                    file_to_send = latest_file
                else:
                    # Hiç dosya yoksa varsayılanı kullan (Hata vermesin)
                    file_to_send = 'Client/vize_notlari.pdf'
                
                print(f"[P2P] İstemciye şu dosya gönderiliyor: {file_to_send}")
                # --- YENİ EKLENEN KISIM BİTTİ ---

                if os.path.exists(file_to_send):
                    with open(file_to_send, 'rb') as f:
                        while True:
                            data = f.read(4096)
                            if not data:
                                break
                            conn.send(data)
                
                conn.close()
            except socket.timeout:
                continue
            except Exception as e:
                print(f"P2P Hatası: {e}")
                break


if __name__ == "__main__":
    app = App()
    app.mainloop()