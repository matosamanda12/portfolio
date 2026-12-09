"""Abre o site no navegador local: python3 portfolio/_gerador/servir.py  →  http://127.0.0.1:8150"""
import functools
import http.server
import os
import socketserver
from pathlib import Path

PASTA = str(Path(__file__).resolve().parent.parent / "site")
PORTA = 8150

os.chdir(PASTA)
print("servindo", PASTA, os.listdir(PASTA), flush=True)
handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=PASTA)
socketserver.TCPServer.allow_reuse_address = True
with socketserver.ThreadingTCPServer(("127.0.0.1", PORTA), handler) as httpd:
    httpd.serve_forever()
