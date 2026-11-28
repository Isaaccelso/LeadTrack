"""Autenticação do painel com credenciais únicas definidas no ambiente."""

import hmac
import os

from flask import Blueprint, jsonify, request, session

bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _credenciais_configuradas():
    login = os.environ.get("PROSPECCAO_LOGIN", "")
    senha = os.environ.get("PROSPECCAO_SENHA", "")
    return bool(login and senha) and login != "seu_login" and senha != "troque_por_uma_senha_forte"


@bp.get("/status")
def status():
    configurado = _credenciais_configuradas()
    return jsonify({
        "configurado": configurado,
        "autenticado": configurado and bool(session.get("autenticado")),
    })


@bp.post("/login")
def login():
    if not _credenciais_configuradas():
        return jsonify({"erro": "Configure PROSPECCAO_LOGIN e PROSPECCAO_SENHA no arquivo .env e reinicie o sistema."}), 503

    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        return jsonify({"erro": "Informe login e senha."}), 400

    login_informado = dados.get("login")
    senha_informada = dados.get("senha")
    if not isinstance(login_informado, str) or not isinstance(senha_informada, str):
        return jsonify({"erro": "Informe login e senha."}), 400

    login_correto = hmac.compare_digest(login_informado.encode(), os.environ["PROSPECCAO_LOGIN"].encode())
    senha_correta = hmac.compare_digest(senha_informada.encode(), os.environ["PROSPECCAO_SENHA"].encode())
    if not (login_correto and senha_correta):
        return jsonify({"erro": "Login ou senha incorretos."}), 401

    session.clear()
    session["autenticado"] = True
    session.permanent = True
    return jsonify({"ok": True})


@bp.post("/logout")
def logout():
    session.clear()
    return jsonify({"ok": True})
