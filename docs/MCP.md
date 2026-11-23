# MCP do ProspectOS

O backend oferece um servidor MCP compatível com **Streamable HTTP**, no endereço `/mcp`. Ele usa o mesmo banco SQLite do CRM. O transporte HTTP permite conectar o ProspectOS ao agentes.chat e a outros clientes MCP sem instalar um processo MCP separado.

## Ativar e gerar uma chave

Na pasta `backend`, instale as dependências e gere uma chave:

```powershell
py -m pip install -r requirements.txt
py mcp_server.py --generate-api-key --label agentes.chat --permissions read,write
```

Copie a chave mostrada no terminal. Ela só é exibida nessa criação; o banco guarda somente o hash. As permissões aceitas são `read`, `write` ou `read,write`. É possível criar chaves diferentes para cada integração.

Inicie o ProspectOS normalmente (`py app.py` ou Docker Compose). A API local padrão escuta em `http://127.0.0.1:5000`; clientes remotos precisam alcançar a instalação por HTTPS, usando um domínio e proxy reverso com TLS. O endpoint de produção será, por exemplo, `https://crm.exemplo.com/mcp`.

Para revogar todas as chaves associadas a um nome:

```powershell
py mcp_server.py --revoke-label agentes.chat
```

## Conectar ao agentes.chat

1. Publique o backend em uma URL HTTPS acessível pelo agentes.chat.
2. Nas configurações de MCP/conectores do agentes.chat, adicione o endereço completo terminado em `/mcp`.
3. Quando solicitado, informe a API key gerada. O servidor autentica pelo cabeçalho `Authorization: Bearer <API_KEY>`.
4. Conceda ao agente acesso de leitura e escrita conforme o trabalho esperado. O servidor também limita as ferramentas expostas pelos escopos da API key.

O endereço e a chave são específicos desta instalação. O MCP não cria uma conta ou workspace no agentes.chat; ele conecta o CRM como ferramenta externa.

## Ferramentas disponíveis

| Ferramenta | Escopo | Ação |
|---|---|---|
| `search_leads` | `read` | Pesquisa por nome, endereço, telefone, status ou nicho (até 100 resultados). |
| `get_lead` | `read` | Lê um lead pelo `place_id`. |
| `create_lead` | `write` | Cria um lead, com nome e `place_id` obrigatórios. |
| `update_lead` | `write` | Atualiza status, observações, tags e/ou próximo follow-up. Alterações de status entram no histórico do CRM. |

As ferramentas não apagam leads nem iniciam buscas/scraping. Status aceitos: `novo`, `contatado`, `respondeu`, `fechou`, `recusou` e `ignorado`. Observações têm limite de 5.000 caracteres e tags de 500. Datas de follow-up usam `YYYY-MM-DD` ou `null` para limpar.

## HTTP e autenticação

Todas as chamadas MCP são `POST` para `/mcp`, com `Content-Type: application/json` e `Authorization: Bearer <API_KEY>`. O servidor responde ao protocolo JSON-RPC 2.0 e anuncia a versão MCP `2025-03-26`. Chaves sem escopo `read` ou `write` não recebem as ferramentas correspondentes; chamadas sem permissão são recusadas.

Proteja a chave como uma senha: não a coloque no frontend, em repositórios ou em logs. Se houver suspeita de exposição, revogue-a e gere outra. Mantenha HTTPS e proteja o volume/diretório que contém `leads.db`.
