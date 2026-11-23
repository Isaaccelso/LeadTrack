"""MCP HTTP (Streamable HTTP, stateless) para o ProspectOS."""

import hashlib
import json
import secrets
import sqlite3
import sys
from datetime import date, datetime

from flask import Blueprint, jsonify, request

import db
from constantes import MAX_CARACTERES_OBSERVACOES, MAX_CARACTERES_TAGS, STATUS_QUE_ENCERRAM_FOLLOWUP, STATUS_VALIDOS
from rotas_leads import _enriquecer_lead_para_resposta

bp = Blueprint("mcp", __name__)
MCP_PROTOCOL_VERSION = "2025-03-26"
MCP_KEY_PREFIX = "lt_mcp_"
MAX_BODY_BYTES = 1_000_000

TOOLS = [
    {
        "name": "search_leads",
        "description": "Busca leads do CRM ProspectOS. Retorna até 100 resultados com filtros opcionais.",
        "inputSchema": {"type": "object", "properties": {
            "busca": {"type": "string", "description": "Busca por nome, endereço ou telefone."},
            "status": {"type": "string", "enum": sorted(STATUS_VALIDOS)},
            "nicho": {"type": "string"},
            "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 25},
        }},
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
        "permission": "read",
    },
    {
        "name": "get_lead",
        "description": "Consulta todos os dados disponíveis de um lead pelo place_id.",
        "inputSchema": {"type": "object", "properties": {"place_id": {"type": "string"}}, "required": ["place_id"]},
        "annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
        "permission": "read",
    },
    {
        "name": "create_lead",
        "description": "Cria um lead no CRM. place_id e nome são obrigatórios; valores não informados usam os padrões do ProspectOS.",
        "inputSchema": {"type": "object", "properties": {
            "place_id": {"type": "string", "minLength": 1}, "nome": {"type": "string", "minLength": 1},
            "categoria": {"type": "string"}, "endereco": {"type": "string"}, "telefone": {"type": "string"},
            "nicho": {"type": "string"}, "cidade": {"type": "string"}, "site_url": {"type": "string"},
            "status": {"type": "string", "enum": sorted(STATUS_VALIDOS)}, "observacoes": {"type": "string"},
            "tags": {"type": "string"}, "proximo_followup": {"type": "string", "description": "Data ISO YYYY-MM-DD."},
        }, "required": ["place_id", "nome"]},
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": False, "openWorldHint": False},
        "permission": "write",
    },
    {
        "name": "update_lead",
        "description": "Atualiza campos permitidos de um lead existente. Os campos enviados são substituídos; status mantém o histórico do CRM.",
        "inputSchema": {"type": "object", "properties": {
            "place_id": {"type": "string"}, "status": {"type": "string", "enum": sorted(STATUS_VALIDOS)},
            "observacoes": {"type": "string"}, "tags": {"type": "string"},
            "proximo_followup": {"type": ["string", "null"], "description": "Data ISO YYYY-MM-DD ou null para limpar."},
        }, "required": ["place_id"], "additionalProperties": False},
        "annotations": {"readOnlyHint": False, "destructiveHint": False, "idempotentHint": True, "openWorldHint": False},
        "permission": "write",
    },
]
_TOOL_BY_NAME = {tool["name"]: tool for tool in TOOLS}


def _ensure_key_table():
    con = db.conectar()
    try:
        con.execute("""CREATE TABLE IF NOT EXISTS mcp_api_keys (
            key_hash TEXT PRIMARY KEY, label TEXT NOT NULL, permissions TEXT NOT NULL,
            created_at TEXT NOT NULL, revoked_at TEXT
        )""")
        con.commit()
    finally:
        con.close()


def generate_api_key(label="agentes.chat", permissions="read,write"):
    """Gera e persiste uma chave. O valor puro é retornado somente nesta chamada."""
    allowed = {"read", "write"}
    scopes = {scope.strip() for scope in permissions.split(",") if scope.strip()}
    if not scopes or not scopes <= allowed:
        raise ValueError("permissões devem conter read e/ou write")
    token = MCP_KEY_PREFIX + secrets.token_urlsafe(32)
    _ensure_key_table()
    con = db.conectar()
    try:
        con.execute("INSERT INTO mcp_api_keys (key_hash, label, permissions, created_at) VALUES (?, ?, ?, ?)", (
            hashlib.sha256(token.encode()).hexdigest(), label[:100], ",".join(sorted(scopes)),
            datetime.now().isoformat(timespec="seconds"),
        ))
        con.commit()
    finally:
        con.close()
    return token


def revoke_api_keys(label):
    _ensure_key_table()
    con = db.conectar()
    try:
        cur = con.execute("UPDATE mcp_api_keys SET revoked_at = ? WHERE label = ? AND revoked_at IS NULL",
                          (datetime.now().isoformat(timespec="seconds"), label))
        con.commit()
        return cur.rowcount
    finally:
        con.close()


def _key_permissions(token):
    if not token or not token.startswith(MCP_KEY_PREFIX):
        return None
    _ensure_key_table()
    con = db.conectar()
    try:
        row = con.execute("SELECT permissions FROM mcp_api_keys WHERE key_hash = ? AND revoked_at IS NULL",
                          (hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
        return set(row["permissions"].split(",")) if row else None
    finally:
        con.close()


def _content(value, is_error=False):
    return {"content": [{"type": "text", "text": json.dumps(value, ensure_ascii=False, default=str)}], "isError": is_error}


def _search_leads(args):
    where, params = [], []
    if args.get("busca"):
        where.append("(nome LIKE ? OR endereco LIKE ? OR telefone LIKE ?)")
        term = f"%{args['busca']}%"
        params.extend([term, term, term])
    if args.get("status"):
        if args["status"] not in STATUS_VALIDOS:
            raise ValueError("status inválido")
        where.append("status = ?")
        params.append(args["status"])
    else:
        where.append("status != 'ignorado'")
    if args.get("nicho"):
        where.append("nicho = ?")
        params.append(args["nicho"])
    limit = args.get("limit", 25)
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("limit deve ser um inteiro entre 1 e 100")
    con = db.conectar()
    try:
        rows = con.execute("SELECT * FROM leads WHERE " + " AND ".join(where) +
                           " ORDER BY visto_em DESC LIMIT ?", (*params, limit)).fetchall()
        return {"leads": [_enriquecer_lead_para_resposta(dict(row)) for row in rows], "count": len(rows)}
    finally:
        con.close()


def _call_tool(name, args):
    if not isinstance(args, dict):
        raise ValueError("arguments deve ser um objeto JSON")
    if name == "search_leads":
        return _search_leads(args)
    if name == "get_lead":
        place_id = args.get("place_id")
        if not isinstance(place_id, str) or not place_id.strip():
            raise ValueError("place_id é obrigatório")
        con = db.conectar()
        try:
            row = con.execute("SELECT * FROM leads WHERE place_id = ?", (place_id,)).fetchone()
            if row is None:
                raise LookupError("lead não encontrado")
            return _enriquecer_lead_para_resposta(dict(row))
        finally:
            con.close()
    if name == "create_lead":
        place_id, nome = args.get("place_id"), args.get("nome")
        if not isinstance(place_id, str) or not place_id.strip() or not isinstance(nome, str) or not nome.strip():
            raise ValueError("place_id e nome são obrigatórios")
        status = args.get("status", "novo")
        if status not in STATUS_VALIDOS:
            raise ValueError("status inválido")
        observacoes, tags = args.get("observacoes", ""), args.get("tags", "")
        if not isinstance(observacoes, str) or len(observacoes) > MAX_CARACTERES_OBSERVACOES:
            raise ValueError(f"observacoes deve ter até {MAX_CARACTERES_OBSERVACOES} caracteres")
        if not isinstance(tags, str) or len(tags) > MAX_CARACTERES_TAGS:
            raise ValueError(f"tags deve ter até {MAX_CARACTERES_TAGS} caracteres")
        followup = args.get("proximo_followup")
        if followup is not None:
            if not isinstance(followup, str):
                raise ValueError("proximo_followup deve ser YYYY-MM-DD")
            date.fromisoformat(followup)
        agora = datetime.now().isoformat(timespec="seconds")
        fields = {key: args.get(key) for key in ("categoria", "endereco", "telefone", "nicho", "cidade", "site_url")}
        con = db.conectar()
        try:
            con.execute("""INSERT INTO leads (place_id,nome,categoria,endereco,telefone,nicho,cidade,site_url,status,
                observacoes,tags,proximo_followup,visto_em,atualizado_em) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (place_id.strip(), nome.strip(), fields["categoria"], fields["endereco"], fields["telefone"],
                 fields["nicho"], fields["cidade"], fields["site_url"], status, observacoes, tags, followup, agora, agora))
            con.commit()
        except sqlite3.IntegrityError as exc:
            raise ValueError("já existe um lead com esse place_id") from exc
        finally:
            con.close()
        return {"ok": True, "place_id": place_id}
    if name == "update_lead":
        place_id = args.get("place_id")
        if not isinstance(place_id, str) or not place_id.strip():
            raise ValueError("place_id é obrigatório")
        fields = {key: args[key] for key in ("status", "observacoes", "tags", "proximo_followup") if key in args}
        if not fields:
            raise ValueError("informe ao menos um campo para atualizar")
        if "status" in fields and fields["status"] not in STATUS_VALIDOS:
            raise ValueError("status inválido")
        if "observacoes" in fields and (not isinstance(fields["observacoes"], str) or len(fields["observacoes"]) > MAX_CARACTERES_OBSERVACOES):
            raise ValueError(f"observacoes deve ter até {MAX_CARACTERES_OBSERVACOES} caracteres")
        if "tags" in fields and (not isinstance(fields["tags"], str) or len(fields["tags"]) > MAX_CARACTERES_TAGS):
            raise ValueError(f"tags deve ter até {MAX_CARACTERES_TAGS} caracteres")
        if fields.get("proximo_followup") is not None:
            if not isinstance(fields["proximo_followup"], str):
                raise ValueError("proximo_followup deve ser YYYY-MM-DD ou null")
            date.fromisoformat(fields["proximo_followup"])
        con = db.conectar()
        try:
            old = con.execute("SELECT status FROM leads WHERE place_id = ?", (place_id,)).fetchone()
            if old is None:
                raise LookupError("lead não encontrado")
            now = datetime.now().isoformat(timespec="seconds")
            updates, values = [], []
            for key, value in fields.items():
                updates.append(f"{key} = ?")
                values.append(value)
            if fields.get("status") in STATUS_QUE_ENCERRAM_FOLLOWUP:
                updates.append("proximo_followup = NULL")
            updates.append("atualizado_em = ?")
            values.extend([now, place_id])
            con.execute(f"UPDATE leads SET {', '.join(updates)} WHERE place_id = ?", values)
            if "status" in fields and fields["status"] != old["status"]:
                con.execute("INSERT INTO historico_status (place_id,status_anterior,status_novo,alterado_em) VALUES (?,?,?,?)",
                            (place_id, old["status"], fields["status"], now))
            con.commit()
        finally:
            con.close()
        return {"ok": True, "place_id": place_id, "updated": list(fields)}
    raise LookupError(f"tool desconhecida: {name}")


def _jsonrpc_error(request_id, code, message):
    return {"jsonrpc": "2.0", "id": request_id, "error": {"code": code, "message": message}}


@bp.route("/mcp", methods=["POST"])
def mcp_endpoint():
    if request.content_length and request.content_length > MAX_BODY_BYTES:
        return jsonify({"error": "request too large"}), 413
    authorization = request.headers.get("Authorization", "")
    scheme, _, token = authorization.partition(" ")
    permissions = _key_permissions(token.strip()) if scheme.lower() == "bearer" else None
    if permissions is None:
        return jsonify({"error": "unauthorized"}), 401, {"WWW-Authenticate": 'Bearer realm="ProspectOS MCP"'}
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict) or payload.get("jsonrpc") != "2.0" or not isinstance(payload.get("method"), str):
        return jsonify(_jsonrpc_error(None, -32600, "Invalid Request")), 400
    method, params, request_id = payload["method"], payload.get("params") or {}, payload.get("id")
    if "id" not in payload:
        if method == "notifications/initialized":
            return "", 202
        return "", 202
    if method == "initialize":
        result = {"protocolVersion": MCP_PROTOCOL_VERSION, "capabilities": {"tools": {}},
                  "serverInfo": {"name": "prospectos-leadtrack", "version": "1.0.0"},
                  "instructions": "Ferramentas MCP para consultar e atualizar leads do ProspectOS. As ferramentas de escrita alteram o CRM."}
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": [{k: v for k, v in tool.items() if k != "permission"}
                            for tool in TOOLS if tool["permission"] in permissions]}
    elif method == "tools/call":
        name = params.get("name") if isinstance(params, dict) else None
        tool = _TOOL_BY_NAME.get(name)
        if not tool:
            return jsonify(_jsonrpc_error(request_id, -32602, "Unknown tool"))
        if tool["permission"] not in permissions:
            return jsonify(_jsonrpc_error(request_id, -32001, "API key does not allow this operation")), 403
        try:
            result = _content(_call_tool(name, params.get("arguments", {})))
        except (ValueError, LookupError) as exc:
            result = _content({"error": str(exc)}, is_error=True)
        except Exception:
            return jsonify(_jsonrpc_error(request_id, -32603, "Internal error")), 500
    else:
        return jsonify(_jsonrpc_error(request_id, -32601, "Method not found"))
    return jsonify({"jsonrpc": "2.0", "id": request_id, "result": result})


def _cli():
    if len(sys.argv) < 2 or sys.argv[1] not in ("--generate-api-key", "--revoke-label"):
        print("Uso: py mcp_server.py --generate-api-key [--label NOME] [--permissions read,write]\n"
              "     py mcp_server.py --revoke-label NOME")
        return 2
    if sys.argv[1] == "--revoke-label":
        if len(sys.argv) != 3:
            print("Informe o nome (--label) da chave a revogar.", file=sys.stderr)
            return 2
        print(f"Chaves revogadas: {revoke_api_keys(sys.argv[2])}")
        return 0
    label, permissions = "agentes.chat", "read,write"
    args = iter(sys.argv[2:])
    for arg in args:
        if arg == "--label":
            label = next(args, "agentes.chat")
        elif arg == "--permissions":
            permissions = next(args, "read,write")
        else:
            print(f"Opção desconhecida: {arg}", file=sys.stderr)
            return 2
    try:
        token = generate_api_key(label, permissions)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    print("API key criada (copie agora; ela não será exibida novamente):")
    print(token)
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
