import socket
import time

HOST = '127.0.0.1'
PORT = 6000

def start_client():
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client.connect((HOST, PORT))
        print("[BAĞLANDI] Sunucuya girildi.")
        
        # 1. TEST: Dosyaları Listele
        print("\n--- TEST 1: NETWORK101 Dosyalarını Listele ---")
        msg = "LIST_FILES NETWORK101"
        client.send(msg.encode('utf-8'))
        response = client.recv(4096).decode('utf-8')
        print(response)
        
        # 2. TEST: Peer Bul (Dosya ID'sini elle gireceğiz, az önceki çıktından bak!)
        # NOT: Aşağıdaki F... ID'sini, az önce terminalde gördüğün ID ile değiştir.
        # Eğer bilmiyorsan, önce yukarıdaki liste komutu çalışsın, ID'yi gör, sonra buraya yaz.
        
        file_id_to_find = "F6768" # <--- BURAYI AZ ÖNCEKİ ID İLE GÜNCELLEMEK GEREKEBİLİR
        
        print(f"\n--- TEST 2: {file_id_to_find} Dosyası Kimde? ---")
        msg = f"GET_PEERS {file_id_to_find}"
        client.send(msg.encode('utf-8'))
        response = client.recv(4096).decode('utf-8')
        print(response)

    except Exception as e:
        print(f"[HATA] {e}")
    finally:
        client.close()

if __name__ == "__main__":
    start_client()