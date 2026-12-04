# Contribuindo com o ProspectOS

Obrigado pelo interesse! Este é um projeto mantido nas horas vagas, então o
processo é leve — só bom senso.

## Antes de abrir um PR

1. **Abra uma [issue](../../issues)** descrevendo o bug ou a ideia antes de codar
   algo grande. Evita retrabalho e alinha a direção.
2. Para PRs pequenos (fix de bug, melhoria de doc), pode mandar direto.
3. Leia os avisos de risco no [README](README.md#️-antes-de-usar) — o projeto faz
   scraping e automação de conta pessoal, e isso tem implicações.

## Ambiente de desenvolvimento

O ambiente suportado para executar a aplicação é Docker Compose em Linux. O painel pode ser acessado por navegador em qualquer sistema operacional. Instale Docker Engine e o plugin Docker Compose, copie backend/.env.example para backend/.env, configure as credenciais e suba a aplicação:

    cp backend/.env.example backend/.env
    docker compose up --build -d

Para desenvolvimento, Python 3.11+, uv 0.13.8, Node.js 20+ e npm são necessários para editar e validar os módulos. Os comandos abaixo não iniciam o servidor da aplicação:

    uv sync --project backend --locked
    cd backend
    uv run --locked pytest
    cd ../frontend
    npm ci
    npm run build
    npm run lint

O fluxo Linux do GitHub Actions também constrói e valida a imagem Docker em cada pull request.

## Rodando os testes

Os testes do backend usam SQLite temporário e mocks dos provedores. Mudanças de comportamento devem vir acompanhadas de testes.
## Convenções de código

- **Nomes do domínio em português** (`leads`, `nichos`, `avaliar_site`,
  `gerar_mensagem`) — o vocabulário do negócio é pt-BR. Termos técnicos e libs
  ficam na forma original.
- **Backend**: Flask organizado em blueprints por domínio (`rotas_*.py`) + módulos
  dedicados (`ia.py`, `jobs.py`, `db.py`, `diagnostico.py`). Acesso ao banco sempre
  via `db.conectar()` com queries parametrizadas.
- **Frontend**: React + TypeScript. Server state com TanStack React Query; a camada
  é `services` (HTTP) → `hooks` (React Query) → `components`. Sem `any`.
- **Nunca** commite `.env`, `leads.db`, sessões do Instagram, CSVs de saída ou o
  binário do scraper — o `.gitignore` já cobre, mas confira com `git status` antes.

## Estilo de commit

Mensagens em português, no imperativo, com prefixo de tipo quando fizer sentido
(`feat:`, `fix:`, `refactor:`, `docs:`). Corpo explicando o *porquê* quando a
mudança não é óbvia.

Seja respeitoso nas discussões. É isso. 🙂
