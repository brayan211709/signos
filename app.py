#!/usr/bin/env python3
"""
Servidor do site de signos zodiacais.
Usa HTML + CSS + JS no frontend e Python + SQLite (registros.bd) no backend.
"""

import json
import os
import re
import sqlite3
from datetime import datetime, date
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs

PORTA = 8080
DIR_BASE = os.path.dirname(os.path.abspath(__file__))
ARQUIVO_REGISTROS = os.path.join(DIR_BASE, "registros.bd")


def localizar_signos_db():
    """Procura signos.DB ou signos.db na pasta do projeto."""
    candidatos = [
        os.path.join(DIR_BASE, "signos.DB"),
        os.path.join(DIR_BASE, "signos.db"),
        os.path.join(DIR_BASE, "SIGNOS.DB"),
    ]
    for caminho in candidatos:
        if os.path.isfile(caminho):
            return caminho
    return None


ARQUIVO_SIGNOS_DB = localizar_signos_db()


def inicializar_banco():
    """Cria o arquivo registros.bd e a tabela se ainda não existirem."""
    if not ARQUIVO_SIGNOS_DB:
        print("ERRO: arquivo signos.DB nao encontrado!")
        print(f"Coloque o arquivo signos.DB nesta pasta: {DIR_BASE}")
        raise SystemExit(1)

    conn = sqlite3.connect(ARQUIVO_REGISTROS)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            data_nascimento TEXT NOT NULL,
            signo TEXT NOT NULL,
            data_acesso TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print(f"Banco de registros: {ARQUIVO_REGISTROS}")
    print(f"Banco de signos:    {ARQUIVO_SIGNOS_DB}")


def carregar_signos():
    """Lê todos os signos do arquivo signos.DB."""
    if not ARQUIVO_SIGNOS_DB or not os.path.isfile(ARQUIVO_SIGNOS_DB):
        raise FileNotFoundError(
            "Arquivo signos.DB nao encontrado. Coloque-o na mesma pasta do app.py"
        )

    conn = sqlite3.connect(ARQUIVO_SIGNOS_DB)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM signos")
    resultado = {}
    for row in cursor.fetchall():
        resultado[row["chave"]] = {
            "nome": row["nome"],
            "simbolo": row["simbolo"],
            "datas": row["datas"],
            "elemento": row["elemento"],
            "modalidade": row["modalidade"],
            "planeta": row["planeta"],
            "cor": row["cor"],
            "caracteristicas": row["caracteristicas"],
            "pontos_fortes": json.loads(row["pontos_fortes"]),
            "pontos_fracos": json.loads(row["pontos_fracos"]),
            "compatibilidade": row["compatibilidade"],
        }
    conn.close()

    if not resultado:
        raise RuntimeError("signos.DB esta vazio ou a tabela 'signos' nao existe")

    return resultado


def obter_signo(mes, dia):
    if (mes == 3 and dia >= 21) or (mes == 4 and dia <= 19):
        return "aries"
    if (mes == 4 and dia >= 20) or (mes == 5 and dia <= 20):
        return "touro"
    if (mes == 5 and dia >= 21) or (mes == 6 and dia <= 20):
        return "gemeos"
    if (mes == 6 and dia >= 21) or (mes == 7 and dia <= 22):
        return "cancer"
    if (mes == 7 and dia >= 23) or (mes == 8 and dia <= 22):
        return "leao"
    if (mes == 8 and dia >= 23) or (mes == 9 and dia <= 22):
        return "virgem"
    if (mes == 9 and dia >= 23) or (mes == 10 and dia <= 22):
        return "libra"
    if (mes == 10 and dia >= 23) or (mes == 11 and dia <= 21):
        return "escorpiao"
    if (mes == 11 and dia >= 22) or (mes == 12 and dia <= 21):
        return "sagitario"
    if (mes == 12 and dia >= 22) or (mes == 1 and dia <= 19):
        return "capricornio"
    if (mes == 1 and dia >= 20) or (mes == 2 and dia <= 18):
        return "aquario"
    if (mes == 2 and dia >= 19) or (mes == 3 and dia <= 20):
        return "peixes"
    return None


def salvar_registro(nome, data_nascimento, signo):
    """Grava no arquivo registros.bd quem usou o site."""
    conn = sqlite3.connect(ARQUIVO_REGISTROS)
    cursor = conn.cursor()
    cursor.execute(
        """
        INSERT INTO registros (nome, data_nascimento, signo, data_acesso)
        VALUES (?, ?, ?, ?)
        """,
        (nome or "Anônimo", data_nascimento, signo, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )
    conn.commit()
    conn.close()


def listar_registros():
    conn = sqlite3.connect(ARQUIVO_REGISTROS)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, nome, data_nascimento, signo, data_acesso FROM registros ORDER BY id DESC LIMIT 100"
    )
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()
    return rows


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR_BASE, **kwargs)

    def _json_response(self, status, data):
        corpo = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corpo)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(corpo)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            caminho = os.path.join(DIR_BASE, "index.html")
            with open(caminho, "rb") as f:
                conteudo = f.read()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(conteudo)))
            self.end_headers()
            self.wfile.write(conteudo)
            return

        if self.path == "/api/registros":
            self._json_response(200, {"registros": listar_registros()})
            return

        if self.path == "/api/signos":
            self._json_response(200, carregar_signos())
            return

        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/descobrir":
            self._json_response(404, {"erro": "Rota não encontrada"})
            return

        tamanho = int(self.headers.get("Content-Length", 0))
        corpo = self.rfile.read(tamanho).decode("utf-8")

        try:
            dados = json.loads(corpo)
        except json.JSONDecodeError:
            self._json_response(400, {"erro": "JSON inválido"})
            return

        nome = (dados.get("nome") or "").strip()
        data_str = (dados.get("data") or "").strip().replace("-", "/")

        if not re.match(r"^\d{2}/\d{2}/\d{4}$", data_str):
            self._json_response(400, {"erro": "Formato inválido. Use DD/MM/AAAA"})
            return

        dia, mes, ano = map(int, data_str.split("/"))

        try:
            data_nasc = date(ano, mes, dia)
        except ValueError:
            self._json_response(400, {"erro": "Data inválida"})
            return

        if ano < 1900 or data_nasc > date.today():
            self._json_response(400, {"erro": "Ano inválido ou data no futuro"})
            return

        chave = obter_signo(mes, dia)
        signos = carregar_signos()

        if not chave or chave not in signos:
            self._json_response(400, {"erro": "Não foi possível determinar o signo"})
            return

        signo_info = signos[chave]

        # Grava no arquivo registros.bd
        salvar_registro(nome, data_str, signo_info["nome"])

        self._json_response(
            200,
            {
                "ok": True,
                "data_formatada": data_str,
                "signo": signo_info,
            },
        )


def main():
    os.chdir(DIR_BASE)
    inicializar_banco()
    servidor = HTTPServer(("0.0.0.0", PORTA), Handler)
    print(f"Servidor rodando em http://localhost:{PORTA}")
    print(f"Banco de registros: {ARQUIVO_REGISTROS}")
    print("Pressione Ctrl+C para parar.")
    servidor.serve_forever()


if __name__ == "__main__":
    main()
