import tkinter as tk
from tkinter import messagebox, scrolledtext
import time
import socket # Soket işlemleri için lazım

class MainFrame(tk.Frame):
    def __init__(self, master, app, client, **kwargs):
        super().__init__(master, **kwargs)
        self.app = app
        self.client = client

        # Üst Buton Paneli
        top = tk.Frame(self)
        top.pack(pady=10)

        # Butonları yan yana dizelim
        btn_opts = {'side': tk.LEFT, 'padx': 5, 'pady': 5}
        tk.Button(top, text="Dersleri Listele", command=self.list_courses).pack(**btn_opts)
        tk.Button(top, text="Derse Katıl", command=self.join_course).pack(**btn_opts)
        tk.Button(top, text="Dosya Ara", command=self.list_files).pack(**btn_opts)
        tk.Button(top, text="Dosya Duyur", command=self.announce_file).pack(**btn_opts)
        tk.Button(top, text="İNDİR (Download)", command=self.download, bg="green").pack(**btn_opts)
        tk.Button(top, text="Sohbet", command=self.chat_window).pack(**btn_opts)
        tk.Button(top, text="PING", command=self.ping).pack(**btn_opts)

        # Çıktı Ekranı (Loglar buraya düşecek)
        self.output = scrolledtext.ScrolledText(self, width=90, height=30, state='disabled')
        self.output.pack(padx=10, pady=10)

    def write(self, text):
        self.output.config(state='normal')
        self.output.insert(tk.END, text + "\n")
        self.output.see(tk.END)
        self.output.config(state='disabled')

    def list_courses(self):
        resp = self.client.send_cmd("LIST_COURSES")
        self.write(f"\n--- DERSLER ---\n{resp}")

    def join_course(self):
        win = tk.Toplevel(self)
        win.title("Derse Katıl")
        tk.Label(win, text="Ders Kodu (Örn: NETWORK101):").pack(pady=5)
        code = tk.Entry(win)
        code.pack(pady=5)
        
        def ok():
            resp = self.client.send_cmd(f"JOIN_COURSE {code.get()}")
            self.write(f"> {resp}")
            win.destroy()
        tk.Button(win, text="Katıl", command=ok).pack(pady=5)

    def list_files(self):
        win = tk.Toplevel(self)
        win.title("Dosya Ara")
        tk.Label(win, text="Ders Kodu:").pack()
        code = tk.Entry(win)
        code.pack()
        def ok():
            resp = self.client.send_cmd(f"LIST_FILES {code.get()}")
            self.write(f"\n--- DOSYALAR ---\n{resp}")
            win.destroy()
        tk.Button(win, text="Listele", command=ok).pack()

    def announce_file(self):
        win = tk.Toplevel(self)
        win.title("Dosya Duyur")
        
        tk.Label(win, text="Ders Kodu:").pack()
        code = tk.Entry(win)
        code.pack()

        tk.Label(win, text="Dosya Adı (Örn: vize.pdf):").pack()
        fname = tk.Entry(win)
        fname.pack()
        fname.insert(0, "vize_notlari.pdf") # Varsayılan

        tk.Label(win, text="Dosya Boyutu (Byte):").pack()
        fsize = tk.Entry(win)
        fsize.pack()
        fsize.insert(0, "500000")

        def ok():
            # App.py içindeki p2p_port'u kullanıyoruz
            port = self.app.p2p_port
            resp = self.client.send_cmd(
                f"ANNOUNCE_FILE {code.get()} {fname.get()} {fsize.get()} {port}"
            )
            self.write(f"> {resp}")
            win.destroy()
        tk.Button(win, text="Duyur", command=ok).pack(pady=10)

    def download(self):
        win = tk.Toplevel(self)
        win.title("Dosya İndir")
        tk.Label(win, text="Dosya ID (F...):").pack(pady=5)
        fid = tk.Entry(win)
        fid.pack(pady=5)

        def ok():
            file_id = fid.get()
            # 1. Tracker'a sor: Kimde bu dosya?
            resp = self.client.send_cmd(f"GET_PEERS {file_id}")
            self.write(f"> Peer Bilgisi İsteniyor: {resp}")
            
            if "OK PEERS" in resp:
                # Cevabı parçala ve IP/Port bul
                try:
                    lines = resp.split('\n')
                    if len(lines) > 1:
                        peer_info = lines[1].split() # Örn: ['F123', '127.0.0.1', '6001']
                        if len(peer_info) >= 3:
                            target_ip = peer_info[1]
                            target_port = int(peer_info[2])
                            
                            self.write(f"🚀 {target_ip}:{target_port} adresinden indiriliyor...")
                            
                            # P2P BAĞLANTISI BAŞLIYOR
                            d_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                            d_sock.connect((target_ip, target_port))
                            
                            # Dosyayı kaydet
                            save_path = f"Client/indirilen_{file_id}.pdf"
                            with open(save_path, "wb") as f:
                                while True:
                                    data = d_sock.recv(4096)
                                    if not data: break
                                    f.write(data)
                            
                            d_sock.close()
                            self.write(f"✅ İNDİRME BAŞARILI: {save_path}")
                            messagebox.showinfo("Başarılı", f"Dosya indi: {save_path}")
                except Exception as e:
                    self.write(f"❌ HATA: {e}")
                    messagebox.showerror("Hata", str(e))
            
            win.destroy()

        tk.Button(win, text="İndirmeyi Başlat", command=ok, bg="green", fg="white").pack(pady=10)

    def chat_window(self):
        win = tk.Toplevel(self)
        win.title("Sohbet Odası")

        tk.Label(win, text="Ders Kodu:").pack()
        course = tk.Entry(win)
        course.pack()

        messages = scrolledtext.ScrolledText(win, width=50, height=20)
        messages.pack(padx=5, pady=5)

        bottom_frame = tk.Frame(win)
        bottom_frame.pack(pady=5)
        
        msg_entry = tk.Entry(bottom_frame, width=40)
        msg_entry.pack(side=tk.LEFT, padx=5)

        def refresh():
            resp = self.client.send_cmd(f"GET_MESSAGES {course.get()}")
            messages.delete(1.0, tk.END)
            # Gelen mesaj formatını temizle
            clean_text = resp.replace("OK MESSAGES", "").replace("END", "").strip()
            # Baştaki sayıyı silmek için basit bir yöntem (veya olduğu gibi bas)
            messages.insert(tk.END, clean_text)

        def send_msg():
            txt = msg_entry.get()
            if txt:
                msg = f"SEND_MESSAGE {course.get()} {self.app.current_username} {txt}"
                self.client.send_cmd(msg)
                msg_entry.delete(0, tk.END)
                refresh()

        tk.Button(bottom_frame, text="Yenile", command=refresh).pack(side=tk.LEFT)
        tk.Button(bottom_frame, text="Gönder", command=send_msg).pack(side=tk.LEFT)

    def ping(self):
        t1 = time.time()
        resp = self.client.send_cmd("PING")
        t2 = time.time()
        rtt = round((t2-t1)*1000, 2)
        self.write(f"📶 {resp} - Gecikme: {rtt} ms")