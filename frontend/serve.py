"""
SAHEL EYE AI — Serveur local pour le frontend
Lance un serveur HTTP sur le port 8000 pour visualiser les 6 écrans.

Usage :
    python frontend/serve.py
    puis ouvrir http://localhost:8000
"""

import http.server
import socketserver
import os

PORT = 8000
DIRECTORY = os.path.dirname(os.path.abspath(__file__))


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)


if __name__ == "__main__":
    os.chdir(DIRECTORY)
    with socketserver.TCPServer(("", PORT), Handler) as httpd:
        print(f"SAHEL EYE AI — Frontend")
        print(f"Serveur lancé sur http://localhost:{PORT}")
        print(f"Répertoire : {DIRECTORY}")
        print("Ctrl+C pour arrêter")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServeur arrêté.")