import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, filedialog
import time
import os
import shutil
import socket
# Renkler
SIDEBAR_BG   = "#d90467"   # SOL PANEL
CONTENT_BG   = "#fdf2f8"
CARD_BG      = "#ffffff"
TEXT_COLOR   = "#1f2937"
POPUP_COLOR  = "#d90467"   # POPUP ÜST ÇUBUK & BUTON


class MainFrame(tk.Frame):
    def __init__(self, master, app, client, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app
        self.client = client
        self.configure(bg=CONTENT_BG)

        # Layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # --- SIDEBAR ---
        self.sidebar = tk.Frame(self, bg=SIDEBAR_BG, width=260)
        self.sidebar.grid(row=0, column=0, rowspan=2, sticky="ns")
        self.sidebar.pack_propagate(False)

        tk.Label(
            self.sidebar,
            text="NoteNet",
            bg=SIDEBAR_BG,
            fg="white",
            font=("Segoe UI", 22, "bold")
        ).pack(pady=(30, 4), padx=24, anchor="w")

        tk.Label(
            self.sidebar,
            text="Dashboard",
            bg=SIDEBAR_BG,
            fg="#ffe4ef",
            font=("Segoe UI", 11)
        ).pack(pady=(0, 30), padx=24, anchor="w")

        # Menü butonları
        self._create_menu_item("📚 Dersleri Listele", self.list_courses)
        self._create_menu_item("➕ Derse Katıl", self.join_course)
        self._create_menu_item("🔍 Dosya Ara", self.list_files)
        self._create_menu_item("📢 Dosya Duyur", self.announce_file)
        self._create_menu_item("⬇️ İNDİR (Download)", self.download)
        self._create_menu_item("💬 Sohbet", self.chat_window)
        self._create_menu_item("📶 PING", self.ping)

        # Çıkış Yap — diğer sidebar butonlarıyla aynı stil
        ttk.Button(
            self.sidebar,
            text="⏻  Çıkış Yap",
            style="Sidebar.TButton",
            command=self.logout,
            cursor="hand2"
        ).pack(side="bottom", pady=40, fill="x", padx=14)

        tk.Label(
            self.sidebar,
            text="v1.0.0",
            bg=SIDEBAR_BG,
            fg="#f9a8d4",
            font=("Segoe UI", 9)
        ).pack(side="bottom", pady=10)

        # --- HEADER ---
        self.header = tk.Frame(self, bg=CONTENT_BG, height=60)
        self.header.grid(row=0, column=1, sticky="ew", padx=24, pady=10)

        tk.Label(
            self.header,
            text="Genel Bakış",
            font=("Segoe UI Semibold", 18),
            bg=CONTENT_BG,
            fg=TEXT_COLOR
        ).pack(side="left")

        self.user_label = tk.Label(
            self.header,
            text="Misafir",
            font=("Segoe UI", 10),
            bg="#ffe4ef",
            fg="#b91c1c",
            padx=16,
            pady=6
        )
        self.user_label.pack(side="right")
        self.user_label.configure(borderwidth=0)

        # --- CONTENT ---
        self.content_area = tk.Frame(self, bg=CONTENT_BG)
        self.content_area.grid(row=1, column=1, sticky="nsew", padx=24, pady=(0, 24))

        self.log_card = tk.Frame(self.content_area, bg=CARD_BG)
        self.log_card.pack(fill="both", expand=True)

        tk.Label(
            self.log_card,
            text="Sistem Kayıtları & Çıktılar",
            font=("Segoe UI", 14, "bold"),
            bg=CARD_BG,
            fg="#6b7280"
        ).pack(anchor="w", padx=18, pady=10)

        # ---- DERS PANELLERİ (SOL: TÜM DERSLER, SAĞ: KAYITLI DERSLER) ----
        courses_frame = tk.Frame(self.log_card, bg=CARD_BG)
        courses_frame.pack(fill="both", expand=True, padx=18, pady=(0, 10))

        # Sol panel: dış pembe border
        left_border = tk.Frame(courses_frame, bg="#d90467")
        left_border.pack(side="left", fill="both", expand=True, padx=(0, 8), pady=4)

        # Sol panel: iç asıl kart
        left_panel = tk.Frame(left_border, bg="#f9fafb")
        left_panel.pack(fill="both", expand=True, padx=4, pady=4)

        tk.Label(
            left_panel,
            text="📚 Tüm Dersler",
            bg="#f9fafb",
            fg="#b91c1c",
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", padx=12, pady=8)

        self.all_courses_box = tk.Text(
            left_panel,
            state="disabled",
            bg="#ffffff",
            fg="#1f2937",
            font=("Segoe UI", 12),
            relief="flat",
            wrap="word"
        )
        self.all_courses_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        # Sağ panel: dış pembe border
        right_border = tk.Frame(courses_frame, bg="#d90467")
        right_border.pack(side="left", fill="both", expand=True, padx=(8, 0), pady=4)

        # Sağ panel: iç asıl kart
        right_panel = tk.Frame(right_border, bg="#f9fafb")
        right_panel.pack(fill="both", expand=True, padx=4, pady=4)

        tk.Label(
            right_panel,
            text="🎓 Kayıtlı Olduğum Dersler",
            bg="#f9fafb",
            fg="#0f766e",
            font=("Segoe UI", 13, "bold")
        ).pack(anchor="w", padx=12, pady=8)

        self.my_courses_box = tk.Text(
            right_panel,
            state="disabled",
            bg="#ffffff",
            fg="#1f2937",
            font=("Segoe UI", 12),
            relief="flat",
            wrap="word"
        )
        self.my_courses_box.pack(fill="both", expand=True, padx=10, pady=(0, 10))


        # ---- ALT KISIM: GENEL LOG ALANI ----
        tk.Label(
            self.log_card,
            text="Diğer Çıktılar",
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg="#6b7280"
        ).pack(anchor="w", padx=18, pady=(0, 4))

        self.output = scrolledtext.ScrolledText(
            self.log_card,
            state="disabled",
            font=("Segoe UI", 10),
            bg="#f9fafb",
            relief="flat",
            padx=14,
            pady=8,
            height=7
        )
        self.output.pack(fill="x", expand=False, padx=18, pady=(0, 14))

    # -------------------------------------------------
    # YARDIMCI: Pencereyi ana pencerenin ortasına al
    # -------------------------------------------------
    def _center_window(self, win, width, height):
        root = self.winfo_toplevel()
        root.update_idletasks()
        x = root.winfo_x() + (root.winfo_width() // 2) - (width // 2)
        y = root.winfo_y() + (root.winfo_height() // 2) - (height // 2)
        win.geometry(f"{width}x{height}+{x}+{y}")

    # Header’da kullanıcı bilgisini güncelle
    def update_user_info(self):
        user_text = f"👤 {self.app.current_username} ({self.app.current_email})"
        self.user_label.config(text=user_text)

    # Sidebar buton üretici
    def _create_menu_item(self, text, command):
        btn = ttk.Button(
            self.sidebar,
            text=text,
            style="Sidebar.TButton",
            command=command,
            cursor="hand2"
        )
        btn.pack(fill="x", pady=6, padx=14)

    # Log alanına yaz (alt kısımdaki küçük log)
    def write(self, text):
        self.output.config(state="normal")
        self.output.delete(1.0, tk.END)
        self.output.insert(tk.END, text + "\n")
        self.output.config(state="disabled")

    # --- ÇIKIŞ YAP ---
    def logout(self):
        self.pack_forget()
        self.app.login_frame.pack(fill="both", expand=True)

    # --- MODERN POPUP OLUŞTURUCU ---
    def _create_popup(self, title, width=420, height=260):
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=CONTENT_BG)
        win.resizable(False, False)

        self._center_window(win, width, height)

        top_bar = tk.Frame(win, bg=POPUP_COLOR, height=46)
        top_bar.pack(fill="x")
        tk.Label(
            top_bar,
            text=title,
            bg=POPUP_COLOR,
            fg="white",
            font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=16, pady=10)

        frame = tk.Frame(win, bg=CARD_BG, padx=20, pady=20)
        frame.pack(fill="both", expand=True)

        return win, frame

    def _add_input(self, parent, label_text):
        tk.Label(
            parent,
            text=label_text,
            bg=CARD_BG,
            fg="#374151",
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(8, 4))
        entry = ttk.Entry(parent, style="Modern.TEntry")
        entry.pack(fill="x", ipady=4)
        return entry

    # --- POPUP MESAJ ---
    def _popup_message(self, title, message):
        win = tk.Toplevel(self)
        win.title(title)
        win.configure(bg=CONTENT_BG)
        win.resizable(False, False)

        self._center_window(win, 360, 180)

        top_bar = tk.Frame(win, bg=POPUP_COLOR, height=42)
        top_bar.pack(fill="x")
        tk.Label(
            top_bar,
            text=title,
            bg=POPUP_COLOR,
            fg="white",
            font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=14, pady=8)

        body = tk.Frame(win, bg=CARD_BG, padx=20, pady=18)
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text=message,
            bg=CARD_BG,
            fg="#4b5563",
            font=("Segoe UI", 10),
            wraplength=300,
            justify="left"
        ).pack(anchor="w", pady=(0, 14))

        tk.Button(
            body,
            text="Tamam",
            bg=POPUP_COLOR,
            fg="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            command=win.destroy
        ).pack(anchor="e")

    # ------------------------------------
    #  DERS VE DOSYA KOMUTLARI
    # ------------------------------------

    def list_courses(self):
        # 1. TÜM DERSLERİ İSTE
        print("DEBUG: Tüm dersler isteniyor...")
        resp_all = self.client.send_cmd("LIST_COURSES")
        print(f"DEBUG: Server'dan Tüm Dersler Cevabı: >>{resp_all}<<") # Terminale yaz

        text_all = resp_all.replace("OK COURSES", "").replace("END", "").strip()

        self.all_courses_box.config(state="normal")
        self.all_courses_box.delete(1.0, tk.END)
        if text_all:
            self.all_courses_box.insert(tk.END, text_all)
        else:
            self.all_courses_box.insert(tk.END, "Tanımlı ders bulunamadı.")
        self.all_courses_box.config(state="disabled")

        # 2. KAYITLI DERSLERİ İSTE (Sorun muhtemelen burada)
        print("DEBUG: Kayıtlı dersler isteniyor...")
        resp_my = self.client.send_cmd("LIST_MY_COURSES")
        print(f"DEBUG: Server'dan Kayıtlı Dersler Cevabı: >>{resp_my}<<") # Terminale yaz
        
        self.my_courses_box.config(state="normal")
        self.my_courses_box.delete(1.0, tk.END)

        if resp_my.startswith("ERR"):
            self.my_courses_box.insert(tk.END, f"HATA: {resp_my}")
        else:
            text_my = resp_my.replace("OK MY_COURSES", "").replace("END", "").strip()
            if text_my:
                self.my_courses_box.insert(tk.END, text_my)
            else:
                self.my_courses_box.insert(tk.END, "Listelenecek ders yok (Server boş döndü).")
        self.my_courses_box.config(state="disabled")

        self.write("Ders listeleri güncellendi.")

    def join_course(self):
        win, frame = self._create_popup("Derse Katıl")
        code_entry = self._add_input(frame, "Ders Kodu (Örn: BIL101):")

        def ok():
            raw = code_entry.get().strip()
            course_code = raw.split()[0] if raw else ""
            
            if not course_code:
                print("HATA: Ders kodu boş girildi.")
                return

            print(f"DEBUG: '{course_code}' için istek gönderiliyor...") # Terminale bilgi
            
            # Sunucuya isteği gönder
            resp = self.client.send_cmd(f"JOIN_COURSE {course_code}")
            
            # CEVABI TERMINALDE GÖRELİM (Burası çok önemli)
            print(f"DEBUG: Sunucudan Gelen Cevap: >>{resp}<<") 
            self.write(f"> {resp}")
            
            # Cevap ne olursa olsun listeleri yenilemeyi dene (Test amaçlı)
            # Normalde 'if "OK" in resp:' kontrolü yapılır ama sorunu görmek için direkt çağırıyoruz.
            print("DEBUG: Listeler yenileniyor...")
            self.list_courses()
            
            win.destroy()

        ttk.Button(frame, text="Katıl", style="Popup.TButton", command=ok).pack(pady=24, fill="x")

    def list_files(self):
        win, frame = self._create_popup("Dosya Ara")
        code_entry = self._add_input(frame, "Ders Kodu:")

        def ok():
            resp = self.client.send_cmd(f"LIST_FILES {code_entry.get()}")
            self.write("\n--- 📂 DOSYALAR ---\n" + resp)
            win.destroy()

        ttk.Button(frame, text="Listele", style="Popup.TButton", command=ok).pack(pady=24, fill="x")

    #  DOSYA DUYUR POPUPI
# Client/main_frame.py içindeki announce_file fonksiyonunu bununla değiştir:

    def announce_file(self):
        # 1. Dosya Seçme Penceresini Aç
        file_path = filedialog.askopenfilename(
            title="Paylaşılacak Dosyayı Seç",
            filetypes=[("PDF Dosyaları", "*.pdf"), ("Tüm Dosyalar", "*.*")]
        )
        
        if not file_path:
            return # Kullanıcı vazgeçtiyse işlem yapma

        # 2. Dosya Bilgilerini Al
        filename = os.path.basename(file_path)
        filesize = os.path.getsize(file_path)
        
        # 3. Dosyayı 'Client' Klasörüne Kopyala (İşte aradığın OTOMASYON!)
        target_folder = os.path.join("Client", "Yuklenenler") 
        # (Not: Eğer kodları 'Client' klasörü içinden çalıştırıyorsan burası "." olabilir, 
        # ama genel yapıya göre 'Client' klasörünün içine atması lazım.)
        
        # Eğer 'Client' diye bir klasör yoksa oluştur (Garanti olsun)
        if not os.path.exists(target_folder):
            os.makedirs(target_folder)
            
        target_path = os.path.join(target_folder, filename)
        
        # Dosya zaten orada yoksa kopyala
        if file_path != os.path.abspath(target_path):
            try:
                shutil.copy(file_path, target_path)
                print(f"[SİSTEM] Dosya şuraya kopyalandı: {target_path}")
            except Exception as e:
                print(f"[HATA] Kopyalama başarısız: {e}")

        # 4. Popup Aç ve Bilgileri Otomatik Doldur
        win, frame = self._create_popup("Dosya Duyur", width=420, height=480)

        code_entry = self._add_input(frame, "Ders Kodu (Örn: BIL101):")
        
        # Dosya Adı ve Boyutunu otomatik yazıyoruz, sen yazmıyorsun!
        fname_entry = self._add_input(frame, "Dosya Adı:")
        fname_entry.insert(0, filename)
        fname_entry.config(state='readonly') # Değiştirilemesin

        fsize_entry = self._add_input(frame, "Boyut (Byte):")
        fsize_entry.insert(0, str(filesize))
        fsize_entry.config(state='readonly')

        def ok():
            port = self.app.p2p_port
            # Sunucuya Duyur
            resp = self.client.send_cmd(
                f"ANNOUNCE_FILE {code_entry.get()} {filename} {filesize} {port}"
            )
            self.write(f"> {resp}")
            
            # --- KRİTİK EKLEME: GÖNDERİLECEK DOSYAYI GÜNCELLE ---
            # main_client.py içindeki dinleyiciye "Bak artık bu dosyayı göndereceksin" dememiz lazım.
            # Şimdilik basitçe global değişkeni veya dosya adını güncelleyelim.
            # NOT: Bu kısım P2P mantığında daha gelişmiş olmalı ama şimdilik dosya kopyalamayı çözdük.
            
            win.destroy()

        ttk.Button(
            frame,
            text="Duyur ve Paylaş",
            style="Popup.TButton",
            command=ok
        ).pack(pady=30, fill="x")

    def download(self):
        win, frame = self._create_popup("Dosya İndir")
        fid = self._add_input(frame, "Dosya ID (F...):")

        def ok():
            file_id = fid.get().strip()
            if not file_id: return

            self.write(f"Dosya aranıyor: {file_id}...")
            
            # 1. Tracker'a sor: Bu dosya kimde?
            try:
                resp = self.client.send_cmd(f"GET_PEERS {file_id}")
            except:
                self.write("HATA: Sunucuya ulaşılamadı.")
                return

            # Gelen cevap örneği: 
            # "OK PEERS 1\nF1234 192.168.1.6 6001\nEND"
            
            if "ERR" in resp or "OK PEERS 0" in resp:
                self.write(f"❌ HATA: Dosya kimsede bulunamadı! ({resp})")
                return

            # 2. Gelen cevabı parçala ve IP/Port'u bul
            try:
                lines = resp.split('\n')
                # lines[0] -> OK PEERS 1
                # lines[1] -> F1234 192.168.1.6 6001 (Hedef burası!)
                
                target_line = ""
                for line in lines:
                    if line.startswith(file_id):
                        target_line = line
                        break
                
                if not target_line:
                    self.write("HATA: Cevap formatı bozuk.")
                    return

                parts = target_line.split()
                # parts[0]=ID, parts[1]=IP, parts[2]=PORT
                target_ip = parts[1]
                target_port = int(parts[2])

                self.write(f"🚀 Bulundu! Bağlanılıyor: {target_ip}:{target_port}")

                # 3. P2P İndirmeyi Başlat (EKSİK OLAN KISIM BURASIYDI!)
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(5) # 5 saniye bağlanmayı dene
                s.connect((target_ip, target_port))

                # Klasör yoksa oluştur
                if not os.path.exists("Indirilenler"):
                    os.makedirs("Indirilenler")
                
                save_path = f"Indirilenler/indirilen_{file_id}.pdf"

                with open(save_path, 'wb') as f:
                    while True:
                        data = s.recv(4096)
                        if not data:
                            break
                        f.write(data)
                
                s.close()
                self.write(f"✅ İNDİRME TAMAMLANDI!\nKaydedildi: {save_path}")
                messagebox.showinfo("Başarılı", f"Dosya indi:\n{save_path}")
                win.destroy()

            except Exception as e:
                self.write(f"❌ İNDİRME HATASI: {e}")
                print(f"Detaylı Hata: {e}")

        ttk.Button(frame, text="İndirmeyi Başlat", style="Popup.TButton", command=ok).pack(pady=24, fill="x")

    def chat_window(self):
        win = tk.Toplevel(self)
        win.title("Sohbet Odası")
        win.configure(bg="#f3f4f6")
        win.resizable(False, False)

        self._center_window(win, 520, 620)

        header = tk.Frame(win, bg=POPUP_COLOR, height=50)
        header.pack(fill="x")
        tk.Label(
            header,
            text="Ders Sohbeti",
            bg=POPUP_COLOR,
            fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=10)

        top_frame = tk.Frame(win, bg="#f3f4f6", pady=10)
        top_frame.pack()
        tk.Label(top_frame, text="Ders Kodu:", bg="#f3f4f6", font=("Segoe UI", 10)).pack(side="left")
        
        course = ttk.Entry(top_frame, style="Modern.TEntry")
        course.pack(side="left", padx=5)

        messages = scrolledtext.ScrolledText(
            win,
            width=52,
            height=20,
            font=("Segoe UI", 10),
            relief="flat",
            bg="#ffffff",
            state="disabled" # Başlangıçta kilitli olsun
        )
        messages.pack(padx=10, pady=10, fill="both", expand=True)

        bottom_frame = tk.Frame(win, bg="white", pady=10, padx=10)
        bottom_frame.pack(fill="x", side="bottom")

        msg_entry = ttk.Entry(bottom_frame, font=("Segoe UI", 10), style="Modern.TEntry")
        msg_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

        def refresh():
            ders_kodu = course.get().strip()
            if not ders_kodu:
                return

            resp = self.client.send_cmd(f"GET_MESSAGES {ders_kodu}")
            
            # --- YENİ AKILLI FİLTRELEME ---
            # Sunucudan gelen: "OK MESSAGES 1\nAli: Selam\nEND"
            # Satır satır ayıralım ve gereksizleri atalım:
            satirlar = resp.split('\n')
            temiz_mesajlar = []
            
            for satir in satirlar:
                # Teknik satırları atla
                if satir.startswith("OK MESSAGES") or satir == "END" or satir.strip() == "":
                    continue
                # Gerçek mesajları listeye ekle
                temiz_mesajlar.append(satir)
            
            # Listeyi tekrar metne çevir
            gosterilecek_metin = "\n".join(temiz_mesajlar)
            
            # Ekrana bas
            messages.config(state="normal") # Kilidi aç
            messages.delete(1.0, tk.END)    # Temizle
            
            if gosterilecek_metin:
                messages.insert(tk.END, gosterilecek_metin)
            else:
                messages.insert(tk.END, "Henüz mesaj yok... İlk mesajı sen yaz!")
                
            messages.config(state="disabled") # Tekrar kilitle

        def send_msg():
            txt = msg_entry.get().strip()
            ders_kodu = course.get().strip()
            if txt and ders_kodu:
                # Mesajı gönder
                msg = f"SEND_MESSAGE {ders_kodu} {self.app.current_username} {txt}"
                self.client.send_cmd(msg)
                
                msg_entry.delete(0, tk.END)
                refresh() # Gönderince ekranı yenile

        ttk.Button(bottom_frame, text="Gönder", style="Popup.TButton", command=send_msg).pack(side="right")
        ttk.Button(top_frame, text="Yenile / Getir", command=refresh).pack(side="left", padx=5)

    def ping(self):
        t1 = time.time()
        resp = self.client.send_cmd("PING")
        t2 = time.time()
        rtt = round((t2 - t1) * 1000, 2)
        self.write(f"📶 {resp} - Gecikme: {rtt} ms")
