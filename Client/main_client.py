import socket
import threading
import os
import time


TRACKER_IP = '127.0.0.1'
TRACKER_PORT = 6000
MY_IP = '127.0.0.1' 


client_socket = None
my_p2p_port = 0
email = ""
username = "Misafir"
is_running = True

def p2p_listener_thread(port):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        listener.bind(('0.0.0.0', port))
    except OSError:
        print(f"❌ HATA: {port} portu dolu! Farklı bir port deneyin.")
        return
    listener.listen()
    while is_running:
        try:
            listener.settimeout(1.0)
            conn, addr = listener.accept()
            file_to_send = 'Client/vize_notlari.pdf'
            if os.path.exists(file_to_send):
                with open(file_to_send, 'rb') as f:
                    while True:
                        data = f.read(4096)
                        if not data: break
                        conn.send(data)
            conn.close()
        except:
            continue

def connect_to_tracker():
    global client_socket
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((TRACKER_IP, TRACKER_PORT))
        return True
    except:
        print("❌ Tracker sunucusuna bağlanılamadı!")
        return False

def send_command(command):
    try:
        client_socket.send(command.encode('utf-8'))
        response = client_socket.recv(4096).decode('utf-8')
        return response
    except:
        return "ERR BAĞLANTI KOPTU"

def menu():
    print("\n" + "="*30)
    print(f"🎓 NOTE NET - {username} ({email})")
    print("="*30)
    print("1. Giriş Yap (Login)")
    print("2. Kayıt Ol (Register)")
    print("3. Dersleri Listele")
    print("4. Derse Kaydol (Join Course)")
    print("5. Dosya Duyur")
    print("6. Dosya Ara")
    print("7. Dosya İndir")
    print("8. Gecikme Ölç (PING)")
    print("9. DERS SOHBETİ (Chat)")
    print("0. Çıkış")
    return input("Seçiminiz: ")

if __name__ == "__main__":
    print("--- Note Net Başlatılıyor ---")
    try:
        my_p2p_port = int(input("P2P Portu (Örn: 6001): "))
    except:
        exit()
    
    t = threading.Thread(target=p2p_listener_thread, args=(my_p2p_port,))
    t.start()
    print(f"✅ P2P Sunucusu {my_p2p_port} portunda hazır.")
    
    if connect_to_tracker():
        while True:
            choice = menu()
            
            if choice == '1': # LOGIN
                e = input("Email: ")
                p = input("Şifre: ")
                resp = send_command(f"LOGIN {e} {p}")
                print(f"\nSunucu: {resp}")
                if "SUCCESS" in resp:
                    email = e
                    parts = resp.split()
                    if len(parts) >= 4:
                        username = parts[3]

            elif choice == '2': # REGISTER
                e = input("Email: ")
                u = input("Kullanıcı Adı: ")
                p = input("Şifre: ")
                cmd = f"REGISTER {e} {u} {p}"
                print(f"\nSunucu: {send_command(cmd)}")

            elif choice == '3':
                print(f"\n{send_command('LIST_COURSES')}")

            elif choice == '4': # JOIN COURSE
                if email == "":
                    print("⚠️  Önce Giriş Yapmalısın!")
                else:
                    course = input("Kaydolunacak Ders Kodu (Örn: NETWORK101): ")
                    print(f"\nSunucu: {send_command(f'JOIN_COURSE {course}')}")

            elif choice == '5': # ANNOUNCE
                course = input("Ders Kodu: ")
                fname = "vize_notlari.pdf"
                fsize = "500000"
                msg = f"ANNOUNCE_FILE {course} {fname} {fsize} {my_p2p_port}"
                resp = send_command(msg)
                print(f"\nSunucu: {resp}")
                if "NOT_JOINED" in resp:
                    print("⚠️  UYARI: Önce derse kaydolmalısın (Seçenek 4).")

            elif choice == '6': # LIST FILES
                course = input("Ders Kodu: ")
                resp = send_command(f"LIST_FILES {course}")
                print(f"\n{resp}")
                if "NOT_JOINED" in resp:
                     print("⚠️  UYARI: Önce derse kaydolmalısın (Seçenek 4).")

            elif choice == '7': # DOWNLOAD
                fid = input("Dosya ID: ")
                resp = send_command(f"GET_PEERS {fid}")
                print(f"Peer: {resp}")
                if "OK PEERS" in resp:
                    lines = resp.split('\n')
                    if len(lines) > 1:
                        p_info = lines[1].split()
                        if len(p_info) >= 3:
                            tip = p_info[1]
                            tport = int(p_info[2])
                            try:
                                print(f"🚀 İndiriliyor...")
                                d_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                                d_sock.connect((tip, tport))
                                download_folder = "Indirilenler"
                                
                                # 2. Klasör yoksa oluştur (Otomatik)
                                if not os.path.exists(download_folder):
                                    os.makedirs(download_folder)
                                    print(f"[BİLGİ] '{download_folder}' klasörü oluşturuldu.")

                                # 3. Dosya yolunu ayarla (Indirilenler/dosya_adi.pdf)
                                file_path = os.path.join(download_folder, f"indirilen_{fid}.pdf")
                                with open(f"Client/indirilen_{fid}.pdf", "wb") as f:
                                    while True:
                                        data = d_sock.recv(4096)
                                        if not data: break
                                        f.write(data)
                                print("✅ İndirme Tamam.")
                                d_sock.close()
                            except: print("❌ Hata")

            elif choice == '8': # PING
                t1 = time.time()
                resp = send_command("PING")
                t2 = time.time()
                print(f"Gecikme: {(t2-t1)*1000:.2f} ms")

            elif choice == '9': # CHAT ROOM 
                if email == "":
                    print("⚠️  Önce Giriş Yapmalısın!")
                    continue
                target_course = input("Hangi Ders? (Örn: NETWORK101): ")
                
                # SOHBET DÖNGÜSÜ BAŞLIYOR
                while True:
                    print(f"\n--- {target_course} SOHBET ODASI ---")
                    print("1. Mesajları Oku")
                    print("2. Mesaj Yaz")
                    print("0. Geri Dön (Ana Menü)") # Çıkış seçeneği
                    sub_choice = input("İşlem: ")
                    
                    if sub_choice == '1':
                        print("\n📩 Yükleniyor...")
                        resp = send_command(f"GET_MESSAGES {target_course}")
                        print(resp)
                        if "NOT_JOINED" in resp:
                            print("⚠️  Bu dersin mesajlarını okumak için derse kaydolmalısın.")
                            break # Derse kayıtlı değilse döngüden atıp ana menüye yolla
                        
                    elif sub_choice == '2':
                        txt = input("Mesajın: ")
                        cmd = f"SEND_MESSAGE {target_course} {username} {txt}"
                        resp = send_command(cmd)
                        print(f"\n📤 {resp}")
                        if "NOT_JOINED" in resp:
                            print("⚠️  Mesaj atmak için derse kaydolmalısın.")
                            break
                    
                    elif sub_choice == '0':
                        break # Döngüden çık, Ana Menüye dön
                    
            elif choice == '0':
                is_running = False
                client_socket.close()
                break