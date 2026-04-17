import socket
import threading
from datetime import datetime


HOST = "127.0.0.1"
PORT = 5000

clients = []
clients_lock = threading.Lock()
running = True


def now() -> str:
    return datetime.now().strftime("%H:%M:%S")


def broadcast(message: str) -> None:
    dead = []
    with clients_lock:
        for client in clients:
            try:
                client.sendall((message + "\n").encode("utf-8"))
            except OSError:
                dead.append(client)
        for client in dead:
            if client in clients:
                clients.remove(client)


def handle_client(conn: socket.socket, addr) -> None:
    name = f"{addr[0]}:{addr[1]}"
    broadcast(f"[SERVER {now()}] Подключился клиент {name}")
    try:
        conn.sendall(f"Вы подключены как {name}. Напишите /exit для выхода.\n".encode("utf-8"))
        with conn.makefile("r", encoding="utf-8") as reader:
            for line in reader:
                text = line.strip()
                if not text:
                    continue
                if text.lower() == "/exit":
                    break
                broadcast(f"[{name} {now()}] {text}")
    except OSError:
        pass
    finally:
        with clients_lock:
            if conn in clients:
                clients.remove(conn)
        try:
            conn.close()
        except OSError:
            pass
        broadcast(f"[SERVER {now()}] Отключился клиент {name}")


def console_sender(server_socket: socket.socket) -> None:
    global running
    print("Команды сервера:")
    print("/all <текст>  - отправить всем клиентам")
    print("/clients      - показать число клиентов")
    print("/quit         - остановить сервер")

    while running:
        try:
            command = input().strip()
        except EOFError:
            command = "/quit"

        if command.lower() == "/quit":
            running = False
            broadcast(f"[SERVER {now()}] Сервер завершает работу.")
            try:
                server_socket.close()
            except OSError:
                pass
            return

        if command.lower() == "/clients":
            with clients_lock:
                print(f"Подключенных клиентов: {len(clients)}")
            continue

        if command.startswith("/all "):
            text = command[5:].strip()
            if text:
                broadcast(f"[SERVER {now()}] {text}")
            continue

        print("Неизвестная команда. Используйте /all, /clients или /quit.")


def main() -> None:
    global running
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()

    print(f"Сервер запущен: {HOST}:{PORT}")

    threading.Thread(target=console_sender, args=(server,), daemon=True).start()

    while running:
        try:
            conn, addr = server.accept()
        except OSError:
            break

        with clients_lock:
            clients.append(conn)
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

    with clients_lock:
        for c in clients:
            try:
                c.close()
            except OSError:
                pass
        clients.clear()
    print("Сервер остановлен.")


if __name__ == "__main__":
    main()
