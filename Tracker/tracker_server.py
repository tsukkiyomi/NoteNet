import socket
import threading
import os
import random
import time

HOST = '127.0.0.1'
PORT = 6000
USERS_FILE = 'Tracker/users.txt'
COURSES_FILE = 'Tracker/courses.txt'
FILES_FILE = 'Tracker/files.txt'
FILE_OWNERS_FILE = 'Tracker/file_owners.txt'
MESSAGES_FILE = 'Tracker/messages.txt'
USER_COURSES_FILE = 'Tracker/user_courses.txt' 

def handle_client(client_socket, client_address):
    print(f"[YENİ BAĞLANTI] {client_address} bağlandı.")
    
    logged_in_email = None
    
    connected = True
    while connected:
        try:
            message = client_socket.recv(1024).decode('utf-8')
            if not message:
                break
            
            parts = message.split()
            command = parts[0]

            # ---------------------- REGISTER ----------------------
            if command == "REGISTER":
                if len(parts) == 4:
                    response = register_user(parts[1], parts[2], parts[3])
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- LOGIN -------------------------
            elif command == "LOGIN":
                if len(parts) == 3:
                    resp = login_user(parts[1], parts[2])
                    if "SUCCESS" in resp:
                        logged_in_email = parts[1]   # kullanıcı oturum açtı
                    response = resp
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- TÜM DERSLER -------------------
            elif command == "LIST_COURSES":
                response = get_courses()

            # ---------------------- KAYITLI DERSLER -------------- 
            elif command == "LIST_MY_COURSES":
                if not logged_in_email:
                    response = "ERR 401 LOGIN_REQUIRED"
                else:
                    response = get_user_courses(logged_in_email)

            # ---------------------- JOIN COURSE -------------------
            elif command == "JOIN_COURSE":
                if not logged_in_email:
                    response = "ERR 401 LOGIN_REQUIRED"
                elif len(parts) == 2:
                    response = join_course(logged_in_email, parts[1])
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- DOSYA DUYUR -------------------
            elif command == "ANNOUNCE_FILE":
                if not logged_in_email:
                    response = "ERR 401 LOGIN_REQUIRED"
                elif len(parts) == 5:
                    if is_joined(logged_in_email, parts[1]):
                        response = announce_file(parts[1], parts[2], parts[3], client_address[0], parts[4])
                    else:
                        response = "ERR 403 NOT_JOINED (Once derse kaydol)"
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- LIST FILES --------------------
            elif command == "LIST_FILES":
                if not logged_in_email:
                    response = "ERR 401 LOGIN_REQUIRED"
                elif len(parts) == 2:
                    if is_joined(logged_in_email, parts[1]):
                        response = get_files(parts[1])
                    else:
                        response = "ERR 403 NOT_JOINED (Once derse kaydol)"
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- GET PEERS ---------------------
            elif command == "GET_PEERS":
                if len(parts) == 2:
                    response = get_peers(parts[1])
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- PING --------------------------
            elif command == "PING":
                response = "PONG"

            # ---------------------- SEND MESSAGE ------------------
            elif command == "SEND_MESSAGE":
                if not logged_in_email:
                    response = "ERR 401 LOGIN_REQUIRED"
                elif len(parts) >= 4:
                    if is_joined(logged_in_email, parts[1]):
                        course = parts[1]
                        sender = parts[2]
                        msg_text = " ".join(parts[3:])
                        response = save_message(course, sender, msg_text)
                    else:
                        response = "ERR 403 NOT_JOINED"
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- GET MESSAGES ------------------
            elif command == "GET_MESSAGES":
                if not logged_in_email:
                    response = "ERR 401 LOGIN_REQUIRED"
                elif len(parts) == 2:
                    if is_joined(logged_in_email, parts[1]):
                        response = get_messages(parts[1])
                    else:
                        response = "ERR 403 NOT_JOINED"
                else:
                    response = "ERR 400 BAD_REQUEST"

            # ---------------------- UNKNOWN COMMAND ---------------
            else:
                response = "ERR 400 UNKNOWN_COMMAND"

            client_socket.send(response.encode('utf-8'))
        
        except Exception as e:
            print(f"[HATA] {e}")
            break

    client_socket.close()
    print(f"[BAĞLANTI KOPTU] {client_address} ayrıldı.")

# ============================================================
# ------------------ YARDIMCI FONKSİYONLAR ------------------
# ============================================================

def register_user(email, username, password):
    if not os.path.exists(USERS_FILE):
        open(USERS_FILE, "w").close()

    with open(USERS_FILE, "r") as f:
        for line in f:
            if line.split()[0] == email:
                return "ERR 409 EMAIL_EXISTS"

    with open(USERS_FILE, "a") as f:
        f.write(f"{email} {username} {password}\n")

    return "OK REGISTER USER_CREATED"


def login_user(email, password):
    if not os.path.exists(USERS_FILE):
        return "ERR 404 NO_USERS_FOUND"

    with open(USERS_FILE, "r") as f:
        for line in f:
            parts = line.split()
            if len(parts) == 3 and parts[0] == email:
                if parts[2] == password:
                    return f"OK LOGIN SUCCESS {parts[1]}"
                else:
                    return "ERR 401 INVALID_CREDENTIALS"

    return "ERR 404 USER_NOT_FOUND"


def join_course(email, course_code):
    if not os.path.exists(USER_COURSES_FILE):
        open(USER_COURSES_FILE, "w").close()

    with open(USER_COURSES_FILE, "r") as f:
        for line in f:
            if line.strip() == f"{email} {course_code}":
                return "OK ALREADY_JOINED"

    with open(USER_COURSES_FILE, "a") as f:
        f.write(f"{email} {course_code}\n")

    return f"OK JOINED {course_code}"


def is_joined(email, course_code):
    if not os.path.exists(USER_COURSES_FILE):
        return False

    with open(USER_COURSES_FILE, "r") as f:
        for line in f:
            if line.strip() == f"{email} {course_code}":
                return True
    return False


def get_courses():
    if not os.path.exists(COURSES_FILE):
        return "ERR 500 NO_COURSES_DEFINED"

    with open(COURSES_FILE, "r") as f:
        courses = f.readlines()

    return "OK COURSES " + str(len(courses)) + "\n" + "".join(courses) + "END"


def get_user_courses(email):
    """Kullanıcının kayıtlı olduğu dersleri döndürür."""
    if not os.path.exists(USER_COURSES_FILE):
        return "OK MY_COURSES 0\nEND"

    if not os.path.exists(COURSES_FILE):
        return "ERR 500 NO_COURSES_DEFINED"

    # Tüm dersleri yükle
    course_dict = {}
    with open(COURSES_FILE, "r") as f:
        for line in f:
            parts = line.split()
            code = parts[0]
            course_dict[code] = line

    # Kullanıcının derslerini bul
    user_list = []
    with open(USER_COURSES_FILE, "r") as f:
        for line in f:
            mail, code = line.strip().split()
            if mail == email and code in course_dict:
                user_list.append(course_dict[code])

    return "OK MY_COURSES " + str(len(user_list)) + "\n" + "".join(user_list) + "END"


def announce_file(course_code, file_name, file_size, owner_ip, p2p_port):
    if not os.path.exists(FILES_FILE):
        open(FILES_FILE, "w").close()

    if not os.path.exists(FILE_OWNERS_FILE):
        open(FILE_OWNERS_FILE, "w").close()

    file_id = f"F{random.randint(1000, 9999)}"

    with open(FILES_FILE, "a") as f:
        f.write(f"{file_id} {course_code} {file_name} {file_size}\n")

    with open(FILE_OWNERS_FILE, "a") as f:
        f.write(f"{file_id} {owner_ip} {p2p_port}\n")

    return f"OK ANNOUNCE_FILE REGISTERED {file_id}"


def get_files(course_code):
    if not os.path.exists(FILES_FILE):
        return "OK FILES 0\nEND"

    result = []
    with open(FILES_FILE, "r") as f:
        for line in f:
            parts = line.split()
            if parts[1] == course_code:
                result.append(line)

    return "OK FILES " + str(len(result)) + "\n" + "".join(result) + "END"


def get_peers(file_id):
    if not os.path.exists(FILE_OWNERS_FILE):
        return "ERR 404 FILE_NOT_FOUND"

    result = []
    with open(FILE_OWNERS_FILE, "r") as f:
        for line in f:
            parts = line.split()
            if parts[0] == file_id:
                result.append(line)

    if len(result) == 0:
        return "ERR 404 FILE_NOT_FOUND"

    return "OK PEERS " + str(len(result)) + "\n" + "".join(result) + "END"


def save_message(course, sender, text):
    if not os.path.exists(MESSAGES_FILE):
        open(MESSAGES_FILE, "w").close()

    timestamp = time.strftime("%H:%M")

    with open(MESSAGES_FILE, "a") as f:
        f.write(f"{course} {sender} ({timestamp}): {text}\n")

    return "OK MESSAGE_SENT"


def get_messages(course):
    if not os.path.exists(MESSAGES_FILE):
        return "OK MESSAGES 0\nEND"

    result = []
    with open(MESSAGES_FILE, "r") as f:
        for line in f:
            if line.startswith(course):
                cleaned = line.replace(course + " ", "", 1)
                result.append(cleaned)

    return "OK MESSAGES " + str(len(result)) + "\n" + "".join(result) + "END"


# ============================================================
# ---------------------- SERVER START ------------------------
# ============================================================

def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[BAŞLATILDI] Tracker Sunucusu {HOST}:{PORT} üzerinde dinliyor...")

    while True:
        client_socket, client_address = server.accept()
        thread = threading.Thread(target=handle_client, args=(client_socket, client_address))
        thread.start()


if __name__ == "__main__":
    start_server()

