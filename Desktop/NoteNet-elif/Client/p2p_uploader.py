import socket
import os


MY_P2P_PORT = 6001
FILE_TO_SEND = 'Client/vize_notlari.pdf' # Gönderilecek dosya

def start_p2p_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind(('0.0.0.0', MY_P2P_PORT))
    server.listen()
    
    print(f"[P2P UPLOADER] Dosya paylaşımı başladı! Port: {MY_P2P_PORT}")
    print("[BEKLENİYOR] Birinin dosya indirmesi bekleniyor...")

    while True:
        client_socket, addr = server.accept()
        print(f"[BAĞLANDI] {addr} dosya indirmek istiyor!")

        # 1. Dosya var mı kontrol et
        if os.path.exists(FILE_TO_SEND):
            # Dosyayı aç ve parça parça gönder
            with open(FILE_TO_SEND, 'rb') as f:
                while True:
                    data = f.read(4096) # 4KB'lık parçalar halinde oku
                    if not data:
                        break
                    client_socket.send(data)
            print("[TAMAMLANDI] Dosya başarıyla gönderildi.")
        else:
            print("[HATA] Dosya bulunamadı!")
            client_socket.send(b"ERROR: FILE_NOT_FOUND")

        client_socket.close()

if __name__ == "__main__":
    start_p2p_server()