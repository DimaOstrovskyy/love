from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import webbrowser


class Page(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return

        html = Path(__file__).with_name("index.html").read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(html)))
        self.end_headers()
        self.wfile.write(html)


import socket
import ipaddress


def local_addresses():
    addresses = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        try:
            # Вибираємо мережевий інтерфейс без надсилання даних.
            sock.connect(("192.0.2.1", 80))
            addresses.append(sock.getsockname()[0])
        except OSError:
            pass
    try:
        addresses.extend(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError:
        pass
    return [ip for ip in dict.fromkeys(addresses)
            if ipaddress.ip_address(ip).is_private
            and not ipaddress.ip_address(ip).is_loopback]


if __name__ == "__main__":
    with ThreadingHTTPServer(("0.0.0.0", 0), Page) as server:
        port = server.server_port
        url = f"http://127.0.0.1:{port}/"
        print("ПК", url)
        addresses = local_addresses()
        for ip in addresses:
            print(f"Телефон  http://{ip}:{port}/")
        if not addresses:
            print(f"Знайди IPv4 через ipconfig. На телефоні відкрий http://IPv4:{port}/")
        print("Для зупинки натисни Ctrl+C", flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
