import tkinter as tk
from tkinter import ttk, messagebox

BG_COLOR   = "#fdf2f8"
CARD_BG    = "#ffffff"
PRIMARY    = "#f72585"   # login butonları için
POPUP_COLOR = "#d90467"  # TÜM login popup'ları için



class LoginFrame(tk.Frame):
    def __init__(self, master, app, client, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app
        self.client = client
        self.configure(bg=BG_COLOR)

        # Ortalamak için
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Orta kart (yükseklik 600 px)
        self.card = tk.Frame(
            self,
            bg=CARD_BG,
            highlightbackground="#e5e7eb",
            highlightthickness=1
        )
        self.card.place(relx=0.5, rely=0.5, anchor="center", width=800, height=700)

        # Sol panel (form)
        self.left_panel = tk.Frame(self.card, bg=CARD_BG, padx=40, pady=40)
        self.left_panel.pack(side="left", fill="both", expand=True)

        # Başlık
        ttk.Label(
            self.left_panel,
            text="Hoş Geldiniz",
            style="Header.TLabel"
        ).pack(anchor="w", pady=(0, 4))

        ttk.Label(
            self.left_panel,
            text="NoteNet platformuna giriş yapın.",
            style="SubHeader.TLabel"
        ).pack(anchor="w", pady=(0, 20))

        # Form alanları
        self.server_ip = tk.StringVar(value="127.0.0.1") # Varsayılan olarak localhost dolu gelsin
        self.email = tk.StringVar()
        self.username = tk.StringVar()
        self.password = tk.StringVar()
        self._create_input(self.left_panel, "Sunucu IP Adresi", self.server_ip)

        self._create_input(self.left_panel, "Email Adresi", self.email)
        self._create_input(self.left_panel, "Kullanıcı Adı", self.username)
        self._create_input(self.left_panel, "Şifre", self.password, is_password=True)

        # Butonlar
        btn_frame = tk.Frame(self.left_panel, bg=CARD_BG)
        btn_frame.pack(fill="x", pady=20)

        # Giriş Yap ve Kayıt Ol yan yana, aynı yükseklik ve genişlikte
        login_btn = tk.Button(
            btn_frame,
            text="Giriş Yap",
            bg=PRIMARY,
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=10,
            pady=8,
            command=self.login,
            activebackground="#d90467",
            activeforeground="white",
            cursor="hand2",
        )
        login_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))

        register_btn = tk.Button(
            btn_frame,
            text="Kayıt Ol",
            bg=PRIMARY,   
            fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat",
            padx=10,
            pady=8,
            command=self.register,
            activebackground="#d90467",
            activeforeground="white",
            cursor="hand2",
        )
        register_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))





        # Sağ panel (pembe bilgi alanı)
        self.right_panel = tk.Frame(self.card, bg=PRIMARY)
        self.right_panel.pack(side="right", fill="both", expand=True)

        inner_right = tk.Frame(self.right_panel, bg=PRIMARY)
        inner_right.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            inner_right,
            text="NoteNet",
            font=("Segoe UI", 32, "bold"),
            bg=PRIMARY,
            fg="white",
        ).pack(pady=(0, 6))

        tk.Label(
            inner_right,
            text="Öğrenci Paylaşım Ağı",
            font=("Segoe UI", 14),
            bg=PRIMARY,
            fg="#fce7f3",
        ).pack(pady=(0, 14))

        features = [
            "• P2P Dosya Paylaşımı",
            "• Canlı Sohbet",
            "• Ders Duyuruları",
            "• Hızlı Bağlantı",
        ]
        for feat in features:
            tk.Label(
                inner_right,
                text=feat,
                font=("Segoe UI", 11),
                bg=PRIMARY,
                fg="white",
            ).pack(anchor="w", pady=2)

    def _create_input(self, parent, label_text, var, is_password=False):
        """Label + input ikilisini oluşturan yardımcı fonksiyon"""
        frame = tk.Frame(parent, bg=CARD_BG)
        frame.pack(fill="x", pady=8)

        lbl = tk.Label(
            frame,
            text=label_text,
            bg=CARD_BG,
            fg="#d90467",
            font=("Segoe UI", 10, "bold"),
        )
        # Etiket ile input arasındaki dikey boşluk: üst 0, alt 5
        lbl.pack(anchor="w", pady=(0, 5))

        entry = ttk.Entry(
            frame,
            textvariable=var,
            style="Modern.TEntry",
            font=("Segoe UI", 11)
        )
        if is_password:
            entry.config(show="•")
        entry.pack(fill="x", ipady=4)


    def _show_message(self, title, message, variant="info"):
        # Tüm popup bar rengi sabit pembe
        bar_color = POPUP_COLOR

        root = self.winfo_toplevel()

        win = tk.Toplevel(root)
        win.title(title)
        win.configure(bg=BG_COLOR)
        win.resizable(False, False)

        # Popup boyutu
        w, h = 360, 180
        root.update_idletasks()
        x = root.winfo_x() + (root.winfo_width() // 2) - (w // 2)
        y = root.winfo_y() + (root.winfo_height() // 2) - (h // 2)
        win.geometry(f"{w}x{h}+{x}+{y}")

        # Üst pembe bar
        top_bar = tk.Frame(win, bg=bar_color, height=40)
        top_bar.pack(fill="x")
        tk.Label(
            top_bar, text=title, bg=bar_color, fg="white",
            font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=15, pady=8)

        # Gövde
        body = tk.Frame(win, bg=CARD_BG, padx=20, pady=20)
        body.pack(fill="both", expand=True)

        tk.Label(
            body, text=message, bg=CARD_BG, fg="#4b5563",
            font=("Segoe UI", 10), wraplength=300, justify="left"
        ).pack(anchor="w", pady=(0, 15))

        # Tamam butonu
        ok_btn = tk.Button(
            body, text="Tamam",
            bg=bar_color, fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15, pady=6,
            activebackground="#b1034f",
            activeforeground="white",
            cursor="hand2",
            command=win.destroy
        )
        ok_btn.pack(anchor="e")

    def register(self):
        target_ip = self.server_ip.get().strip()
        if not self.client.sock and target_ip:
             self.client.connect(target_ip)

        email = self.email.get()
        user = self.username.get()
        pw = self.password.get()
        if not email or not user or not pw:
            self._show_message("Uyarı", "Lütfen tüm alanları doldurun.", "warning")
            return
        resp = self.client.send_cmd(f"REGISTER {email} {user} {pw}")
        self._show_message("REGISTER", resp,"info")

    def login(self):
        target_ip = self.server_ip.get().strip()
        email = self.email.get()
        pw    = self.password.get()

        # Alanlar boşsa uyarı popup
        if not target_ip or not email or not pw:
            self._show_message("Uyarı", "Lütfen Sunucu IP, Email ve Şifre girin.", "warning")
            return
        
        if not self.client.sock or self.client.host != target_ip:
            print(f"[GUI] {target_ip} adresine bağlanılıyor...")
            success = self.client.connect(target_ip)
            if not success:
                self._show_message("Hata", f"Sunucuya ({target_ip}) bağlanılamadı!\nTracker açık mı?", "error")
                return

        # Tracker'a LOGIN komutu gönder
        resp  = self.client.send_cmd(f"LOGIN {email} {pw}")

        if resp.startswith("OK LOGIN SUCCESS"):
            # Sunucudan gelen cevap: OK LOGIN SUCCESS <username>
            parts = resp.split()
            if len(parts) >= 4:
                username = parts[3]
            else:
                username = "Kullanıcı"

            self.app.current_email = email
            self.app.current_username = username

            # İstersen başarı popup’ı da gösterebilirsin:
            # self._show_message("Giriş Başarılı", f"Hoş geldin, {username}!", "info")

            self.app.show_main_frame()
        else:
            # Hatalı giriş popup
            self._show_message("Giriş Başarısız", resp, "error")

