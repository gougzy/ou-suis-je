# Sert le jeu en local, sans mise en cache : python scripts/servir.py, puis http://localhost:5193/
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

class Sans(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store"); super().end_headers()

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ThreadingHTTPServer(("127.0.0.1", 5193), Sans).serve_forever()
