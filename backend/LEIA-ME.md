# Backend do LeadTrack

A aplicação Flask é publicada e executada exclusivamente dentro da imagem Linux do Docker. Acesse o painel pelo navegador.

Na raiz do repositório, configure backend/.env a partir do exemplo e inicie o serviço:

    cp backend/.env.example backend/.env
    docker compose up --build -d

O painel fica disponível em http://localhost:5000. Para acompanhar os logs:

    docker compose logs -f prospectos

O banco SQLite, backups, logs e dados de sessão são mantidos pelo volume prospectos-data montado em /data. Antes de atualizar o container no Docker Compose ou Dokploy, faça backup do volume persistente.

Os testes do backend podem ser executados em um ambiente Linux de desenvolvimento com uv:

    uv sync --project backend --locked
    cd backend
    uv run --locked pytest
