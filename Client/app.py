import tkinter as tk
from tkinter import ttk, messagebox
import threading
import socket
import os
import glob 
import time 

from network_client import NetworkClient
from login_frame import LoginFrame
from main_frame import MainFrame

# --- RENK PALETİ VE KONFİGÜRASYON (MODERN İNDİGO TEMA) ---
COLORS = {
    "bg": "#F8FAFC",      # Çok Açık Gri/Beyaz (Ana arka plan)
    "primary": "#4338CA",     # Koyu İndigo Mavi (Ana Butonlar, Aktif Vurgu)
    "primary_hover": "#3730A3", # Daha koyu İndigo
    "secondary": "#1E293B",   # Koyu Gri/Mavi (Sidebar rengi)
    "accent": "#06B6D4",      # Siyan/Turkuaz (Önemli vurgular)
    "text_dark": "#0F172A",   # Koyu Siyah/Mavi Yazı
    "text_light": "#ffffff",  # Beyaz Yazı
    "card_bg": "#ffffff",     # Kart Arka Planı
    "success": "#10B981",     # Yeşil (Başarı)
    "error": "#EF4444",       # Kırmızı (Hata)
    "input_bg": "#F1F5F9"     # Input alanları için açık gri
}

def get_local_ip():
    """Makinenin yerel ağdaki IP adresini bulur (Örn: 192.168.1.x)"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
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

        my_ip = get_local_ip()
        self.title(f"NOTE NET Dashboard - IP Adresim: {my_ip}")
        self.geometry("1100x750")
        self.configure(bg=COLORS["bg"])

        # --- MODERN TEMA AYARLARI ---
        self.setup_styles()
        
        self.COLORS = COLORS 

        self.current_email = None
        self.current_username = None

        self.p2p_port = 6001
        self.p2p_listener_socket = None 

        # P2P Listener Başlat
        self.is_running = True
        
        self.listener_thread = threading.Thread(
            target=self.start_p2p_listener,
            daemon=True
        )
        self.listener_thread.start()

        self.client = NetworkClient()

        self.container = tk.Frame(self, bg=COLORS["bg"])
        self.container.pack(fill="both", expand=True)

        self.login_frame = LoginFrame(self.container, self, self.client)
        self.main_frame = MainFrame(self.container, self, self.client)

        self.login_frame.pack(fill="both", expand=True)
        
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def setup_styles(self):
        """Tüm ttk bileşenleri için modern stil tanımları"""
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure(
            "TLabel",
            background=COLORS["bg"],
            foreground=COLORS["text_dark"],
            font=("Segoe UI", 10) 
        )
        style.configure("TFrame", background=COLORS["bg"])
        style.configure("Card.TFrame", background=COLORS["card_bg"])
        
        style.configure(
            "Header.TLabel",
            font=("Segoe UI", 20, "bold"), 
            background=COLORS["card_bg"],
            foreground=COLORS["primary"]
        )
        style.configure(
            "SubHeader.TLabel",
            font=("Segoe UI", 11), 
            background=COLORS["card_bg"],
            foreground="#64748B"
        )

        style.configure(
            "Modern.TEntry",
            fieldbackground=COLORS["input_bg"],
            foreground=COLORS["text_dark"],
            borderwidth=0,
            relief="flat",
            padding=[8, 8],
            font=("Segoe UI", 11) 
        )

        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 11, "bold"),
            background=COLORS["primary"],
            foreground=COLORS["text_light"],
            borderwidth=0,
            focuscolor=COLORS["primary"],
            padding=[16, 10]
        )
        style.map(
            "Primary.TButton",
            background=[("active", COLORS["primary_hover"])]
        )

        style.configure(
            "Sidebar.TButton",
            font=("Segoe UI", 11, "bold"), 
            background=COLORS["secondary"],
            foreground=COLORS["text_light"],
            anchor="w",
            borderwidth=0,
            padding=[14, 10],
            focusthickness=0,
            highlightthickness=0
        )
        style.map(
            "Sidebar.TButton",
            background=[("active", COLORS["primary_hover"])],
            foreground=[("active", "white")]
        )
        
        style.configure(
            "SidebarActive.TButton",
            font=("Segoe UI", 11, "bold"),
            background=COLORS["primary"], 
            foreground=COLORS["text_light"],
            anchor="w",
            borderwidth=0,
            padding=[14, 10]
        )
        style.map(
            "SidebarActive.TButton",
            background=[("active", COLORS["primary_hover"])]
        )

        style.configure(
            "Popup.TButton",
            font=("Segoe UI", 11, "bold"),
            background=COLORS["primary_hover"],
            foreground="white",
            borderwidth=0,
            padding=[10, 8]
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
        self.main_frame.list_courses() 

    def show_login_frame(self):
        """Çıkış Yap tıklandığında login ekranına dön"""
        self.main_frame.pack_forget()
        self.current_email = None
        self.current_username = None
        self.login_frame.pack(fill="both", expand=True)

    # --- P2P Listener Fonksiyonu ---
    def start_p2p_listener(self):
        """P2P dosya gönderim mantığı"""
        listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.p2p_listener_socket = listener 
        
        try:
            listener.bind(('0.0.0.0', self.p2p_port))
            listener.listen()
            print(f"[GUI] P2P Listener {self.p2p_port} portunda çalışıyor.")
        except OSError as e:
            print(f"HATA: {self.p2p_port} portu dolu veya izin yok! {e}")
            self.after(100, lambda: messagebox.showerror("P2P Hata", f"P2P portu {self.p2p_port} kullanılıyor. Uygulamayı yeniden başlatın ve farklı bir port girin."))
            return

        while self.is_running:
            try:
                listener.settimeout(1.0)
                conn, addr = listener.accept()
                
                # --- Gönderilecek Dosyayı Bulma Mantığı ---
                search_path = os.path.join("Client", "Yuklenenler", "*.pdf")
                files = glob.glob(search_path)
                
                file_to_send = None

                if files:
                    latest_file = max(files, key=os.path.getctime)
                    file_to_send = latest_file
                else:
                    if os.path.exists('Client/vize_notlari.pdf'):
                        file_to_send = 'Client/vize_notlari.pdf'
                
                # --- Dosya Gönderme ---
                if file_to_send and os.path.exists(file_to_send):
                    print(f"[P2P] İstemciye şu dosya gönderiliyor: {file_to_send} (Alıcı: {addr[0]})")
                    with open(file_to_send, 'rb') as f:
                        while True:
                            data = f.read(4096)
                            if not data:
                                break
                            conn.send(data)
                    print(f"[P2P] Dosya gönderimi tamamlandı: {file_to_send}")
                else:
                    print(f"[P2P] Dosya bulunamadı veya gönderilecek dosya seçilemedi.")

                conn.close()
                
            except socket.timeout:
                continue
            except Exception as e:
                if self.is_running:
                    print(f"P2P Genel Hata: {e}")
                break
        
        try:
            listener.close()
        except Exception:
            pass


    def on_closing(self):
        """Uygulama kapatıldığında thread'lerin engelini kaldırır ve soketleri kapatır"""
        if messagebox.askokcancel("Çıkış", "Uygulamadan çıkmak istediğinizden emin misiniz?"):
            self.is_running = False 

            if self.p2p_listener_socket:
                try:
                    self.p2p_listener_socket.close() 
                    print("[GUI] P2P Listener soketi kapatılmaya zorlandı.")
                except Exception:
                    pass
            
            # Not: Client'ın is_connected özelliğini kontrol etmeden önce varlığını kontrol et (AttributeError'ı önlemek için)
            if self.client and hasattr(self.client, 'is_connected') and self.client.is_connected:
                self.client.close()
                
            self.destroy() 

if __name__ == "__main__":
    app = App()
    app.mainloop()