from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json
import os
import sqlite3


ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "rn_agropecuaria.db"
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "")


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS catalogo (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            produtos_json TEXT NOT NULL,
            atualizado_em TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    return connection


def get_products():
    with get_connection() as connection:
        row = connection.execute("SELECT produtos_json FROM catalogo WHERE id = 1").fetchone()

    if not row:
        return None

    return json.loads(row[0])


def save_products(products):
    payload = json.dumps(products, ensure_ascii=False, separators=(",", ":"))
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO catalogo (id, produtos_json, atualizado_em)
            VALUES (1, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(id) DO UPDATE SET
                produtos_json = excluded.produtos_json,
                atualizado_em = CURRENT_TIMESTAMP
            """,
            (payload,),
        )


class RNAgroHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/api/products":
            products = get_products()
            if products is None:
                self.send_json(404, {"error": "catalogo_vazio"})
                return

            self.send_json(200, {"products": products})
            return

        super().do_GET()

    def do_PUT(self):
        path = urlparse(self.path).path

        if path != "/api/products":
            self.send_error(404)
            return

        if ADMIN_PASSWORD and self.headers.get("X-Admin-Password", "") != ADMIN_PASSWORD:
            self.send_json(401, {"error": "senha_admin_invalida"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length).decode("utf-8")
            payload = json.loads(raw_body or "{}")
            products = payload.get("products", payload)

            if not isinstance(products, list) or len(products) == 0:
                self.send_json(400, {"error": "catalogo_invalido"})
                return

            save_products(products)
            self.send_json(200, {"ok": True, "count": len(products)})
        except Exception as error:
            self.send_json(500, {"error": "erro_ao_salvar", "detail": str(error)})


def run():
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer((host, port), RNAgroHandler)
    print(f"RN Agropecuaria rodando em http://{host}:{port}/index.html")
    print(f"Banco de dados: {DB_PATH}")
    server.serve_forever()


if __name__ == "__main__":
    run()
