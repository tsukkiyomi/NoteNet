import socket


TARGET_IP = '127.0.0.1'
TARGET_PORT = 6001
SAVE_AS = 'Client/indirilen_dosya.pdf' 

def download_file():
    downloader = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        print(f"[BAĞLANIYOR] {TARGET_IP}:{TARGET_PORT} peer'ına bağlanılıyor...")
        downloader.connect((TARGET_IP, TARGET_PORT))
        print("[BAŞARILI] Bağlantı sağlandı! İndirme başlıyor...")
        
        # Gelen veriyi dosyaya yaz
        with open(SAVE_AS, 'wb') as f:
            while True:
                data = downloader.recv(4096)
                if not data:
                    break
                f.write(data)
        
        print(f"[BİTTİ] Dosya şuraya kaydedildi: {SAVE_AS}")
        
    except ConnectionRefusedError:
        print("[HATA] Hedef Peer kapalı! (p2p_uploader.py çalışmıyor olabilir)")
    except Exception as e:
        print(f"[HATA] {e}")
    finally:
        downloader.close()

if __name__ == "__main__":
    download_file()