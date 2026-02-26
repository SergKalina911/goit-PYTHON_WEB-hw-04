import mimetypes
import urllib.parse
import json
import logging
import socket
import signal
import sys
import time
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
from datetime import datetime

BASE_DIR = Path()
BUFFER_SIZE = 1024
HTTP_PORT = 3000
HTTP_HOST = '0.0.0.0'
SOCKET_HOST = '127.0.0.1'
SOCKET_PORT = 5000

# Перевірка каталогу storage
storage_dir = Path("storage")
storage_dir.mkdir(exist_ok=True)
data_file = storage_dir / "data.json"
if not data_file.exists():
    data_file.write_text("{}", encoding="utf-8")


class SimpleFramework(BaseHTTPRequestHandler):
    """
    Простий HTTP сервер, який обробляє GET та POST запити.
    - GET: віддає HTML сторінки та статичні файли.
    - POST: приймає дані з форми та пересилає їх через UDP сокет.
    """

    def do_GET(self):
        """
        Обробка GET запитів.
        В залежності від URL:
        - '/' → index.html
        - '/message' → message.html
        - '/style.css' → style.css
        - '/logo.png' → logo.png
        - інші → error.html (404)
        """
        route = urllib.parse.urlparse(self.path)
        match route.path:
            case '/':
                self.send_html('index.html')
            case '/message':
                self.send_html('message.html')
            case '/style.css':
                self.send_static('style.css')
            case '/logo.png':
                self.send_static('logo.png')
            case _:
                self.send_html('error.html', 404)

    def do_POST(self):
        """
        Обробка POST запитів.
        - Приймає дані з форми (username, message).
        - Відправляє їх через UDP сокет на порт 5000.
        - Виконує редирект назад на сторінку /message.
        """
        if self.path == "/message":
            size = int(self.headers.get('Content-Length', 0))
            data = self.rfile.read(size)

            client_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            client_socket.sendto(data, (SOCKET_HOST, SOCKET_PORT))
            client_socket.close()

            self.send_response(302)
            self.send_header('Location', '/message')
            self.end_headers()

    def send_html(self, filename, status_code=200):
        """
        Допоміжний метод для відправки HTML сторінок.
        Якщо файл не знайдено → показує error.html.
        """
        try:
            self.send_response(status_code)
            self.send_header('Content-Type', 'text/html')
            self.end_headers()
            with open(filename, 'rb') as file:
                self.wfile.write(file.read())
        except FileNotFoundError:
            self.send_html('error.html', 404)

    def send_static(self, filename, status_code=200):
        """
        Допоміжний метод для відправки статичних файлів (CSS, PNG).
        Визначає MIME-тип автоматично.
        """
        self.send_response(status_code)
        mime_type, *_ = mimetypes.guess_type(filename)
        if mime_type:
            self.send_header('Content-Type', mime_type)
        else:
            self.send_header('Content-Type', 'text/plain')
        self.end_headers()
        with open(filename, 'rb') as file:
            self.wfile.write(file.read())


def save_data_from_form(data: bytes):
    """
    Збереження даних, отриманих з форми.
    - Декодує дані з POST.
    - Перетворює їх у словник {username, message}.
    - Додає у storage/data.json з ключем datetime.now().
    """
    parse_data = urllib.parse.unquote_plus(data.decode())
    try:
        parse_dict = {key: value for key, value in [el.split('=') for el in parse_data.split('&')]}
        timestamp = str(datetime.now())
        with open(data_file, 'r', encoding='utf-8') as file:
            db = json.load(file)
        db[timestamp] = parse_dict
        with open(data_file, 'w', encoding='utf-8') as file:
            json.dump(db, file, ensure_ascii=False, indent=4)
    except Exception as err:
        logging.error(err)


def run_socket_server(host, port):
    """
    UDP сокет сервер.
    - Слухає порт 5000.
    - Приймає повідомлення з HTTP сервера.
    - Зберігає їх у storage/data.json.
    """
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((host, port))
    logging.info("Starting socket server")
    try:
        while True:
            msg, address = server_socket.recvfrom(BUFFER_SIZE)
            logging.info(f"Socket received {address}: {msg}")
            save_data_from_form(msg)
    except Exception as err:
        logging.error(err)
    finally:
        server_socket.close()


def run_http_server(host, port):
    """
    HTTP сервер.
    - Слухає порт 3000.
    - Обробляє GET та POST запити.
    """
    address = (host, port)
    http_server = HTTPServer(address, SimpleFramework)
    logging.info("Starting http server")
    try:
        http_server.serve_forever()
    except Exception as err:
        logging.error(err)
    finally:
        http_server.server_close()


def shutdown(signum, frame):
    """
    Обробник сигналів завершення.
    Викликається при Ctrl+C або docker stop.
    """
    logging.info("Shutting down servers...")
    sys.exit(0)


if __name__ == '__main__':
    logging.basicConfig(level=logging.DEBUG, format='%(threadName)s %(message)s')

    # Обробка сигналів для коректного завершення
    signal.signal(signal.SIGINT, shutdown)   # Ctrl+C
    signal.signal(signal.SIGTERM, shutdown)  # docker stop

    # Запускаємо сервери як daemon-потоки
    server = Thread(target=run_http_server, args=(HTTP_HOST, HTTP_PORT), daemon=True)
    server.start()

    server_socket = Thread(target=run_socket_server, args=(SOCKET_HOST, SOCKET_PORT), daemon=True)
    server_socket.start()

    # Головний потік чекає, поки не прийде Ctrl+C
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        shutdown(None, None)
