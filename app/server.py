"""Deney icin basit web servisi: her istekte biraz CPU harcar ve "ok" doner."""

import math
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORK = int(os.environ.get("WORK", "20000"))  # istek basina hesap miktari


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # baglantiyi acik tutar (keep-alive)

    def do_GET(self):
        total = 0.0
        for i in range(WORK):
            total += math.sqrt(i)  # CPU harcayan is
        body = b"ok\n"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # her istegi ekrana yazmasin


if __name__ == "__main__":
    print("dinleniyor: 8000", flush=True)
    ThreadingHTTPServer(("", 8000), Handler).serve_forever()
