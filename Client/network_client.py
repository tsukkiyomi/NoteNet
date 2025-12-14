import socket
import time

class NetworkClient:
    def __init__(self):
        self.sock = None
        
        # ======================================================
        # GLOBAL BAĞLANTI AYARLARI (NGROK)
        # ======================================================
        print("\n" + "="*50)
        print("🌍 GLOBAL BAĞLANTI SİHİRBAZI (NGROK)")
        print("="*50)
        print("Lütfen ngrok terminalinde gördüğün adresi gir.")
        print("Örnek Host: 7.tcp.eu.ngrok.io (tcp:// olmadan)")
        print("Örnek Port: 18111")
        print("-" * 50)

        # Kullanıcıdan bilgileri al
        input_host = input("👉 Ngrok Host Adresi: ").strip()
        input_port = input("👉 Ngrok Port Numarası: ").strip()
        
        # Eğer boş bırakılırsa varsayılan değerler
        if not input_host:
            self.host = "127.0.0.1"
            print("⚠️ Adres girilmedi, yerel sunucu (localhost) denenecek.")
        else:
            self.host = input_host # DÜZELTME: self.ngrok_host yerine self.host yaptık

        if not input_port:
            self.port = 6000
        else:
            self.port = int(input_port) # DÜZELTME: self.ngrok_port yerine self.port yaptık
            
        print(f"\n[AYARLANDI] Hedef Sunucu: {self.host}:{self.port}")
        print("="*50 + "\n")

    def connect(self, ignored_ip=None, ignored_port=None):
        """
        GUI'den gelen IP'yi önemsemez, yukarıda ayarladığımız
        self.host ve self.port'u kullanır.
        """
        try:
            # Eski bağlantı varsa kapat
            if self.sock:
                try:
                    self.sock.close()
                except:
                    pass

            # Yeni soket aç
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(10)

            print(f"[BAĞLANIYOR...] {self.host}:{self.port} adresine gidiliyor...")
            
            # Bağlan
            self.sock.connect((self.host, self.port))
            
            print(f"[BAŞARILI] ✅ Sunucuya Bağlantı Sağlandı!")
            return "CONNECTED"

        except Exception as e:
            print(f"[HATA] ❌ Sunucuya Bağlanılamadı: {e}")
            return "FAILED"

    # DÜZELTME: Fonksiyon ismini 'send_command' yerine 'send_cmd' yaptık.
    # Çünkü login_frame.py dosyası bu ismi arıyor.
    def send_cmd(self, command):
        try:
            if not self.sock:
                print("[UYARI] Soket bağlı değil, tekrar bağlanılıyor...")
                res = self.connect()
                if res != "CONNECTED":
                    return "ERR NO_CONNECTION"

            # Komutu gönder
            self.sock.sendall(command.encode('utf-8'))

            # Cevabı bekle
            response = self.sock.recv(4096).decode('utf-8')
            return response
            
        except socket.error as e:
            print(f"[BAĞLANTI KOPTU] {e}")
            self.sock = None
            return "ERR CONNECTION_LOST"
        except Exception as e:
            print(f"[BEKLENMEDİK HATA] {e}")
            return "ERR UNKNOWN"

    def close(self):
        if self.sock:
            self.sock.close()