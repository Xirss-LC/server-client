import socket
import threading


HOST = "127.0.0.1"
PORT = 5000


def receiver(sock: socket.socket) -> None:
    try:
        with sock.makefile("r", encoding="utf-8") as reader:
            for line in reader:
                print(line.rstrip())
    except OSError:
        pass


def main() -> None:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect((HOST, PORT))
    print(f"Подключено к серверу {HOST}:{PORT}")
    print("Введите сообщение и нажмите Enter. Для выхода: /exit")

    threading.Thread(target=receiver, args=(sock,), daemon=True).start()

    try:
        while True:
            text = input()
            sock.sendall((text + "\n").encode("utf-8"))
            if text.strip().lower() == "/exit":
                break
    except (EOFError, KeyboardInterrupt):
        try:
            sock.sendall("/exit\n".encode("utf-8"))
        except OSError:
            pass
    finally:
        sock.close()
        print("Клиент завершил работу.")


if __name__ == "__main__":
    main()
