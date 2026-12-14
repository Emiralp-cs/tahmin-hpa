"""Deney icin basit web servisi: her istekte biraz CPU harcar ve "ok" doner."""

import math
import os
import signal
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORK = int(os.environ.get("WORK", "20000"))  # istek basina hesap miktari
closing = False  # Kubernetes pod'u kapatirken True olur


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # baglantiyi acik tutar (keep-alive)

    def do_GET(self):
        total = 0.0
        for i in range(WORK):
            total += math.sqrt(i)  # CPU harcayan is
        body = b"ok\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        if closing:
            self.send_header("Connection", "close")  # istemci yeni baglantiyi baska pod'a acsin
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # her istegi ekrana yazmasin


class Server(ThreadingHTTPServer):
    request_queue_size = 128  # ayni anda bekleyebilecek baglanti sayisi (varsayilan 5)


def on_sigterm(*args):
    """Pod kapatilirken istekleri yarida kesme: 10 sn daha cevap ver, sonra cik."""
    global closing
    closing = True
    threading.Timer(10, lambda: os._exit(0)).start()


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, on_sigterm)
    print("dinleniyor: 8000", flush=True)
    Server(("", 8000), Handler).serve_forever()
