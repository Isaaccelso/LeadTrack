<div align="center">

<img src="frontend/public/logo-icon.svg" width="96" alt="ProspectOS logo" />

# ProspectOS

### Prospecção de leads no piloto automático: do Google Maps e Instagram direto pro seu CRM

Encontre pequenos negócios locais **sem site ou com site ruim**, receba a estratégia
de abordagem e a mensagem prontas por IA, gere um diagnóstico em PDF e acompanhe tudo
num CRM visual — do primeiro contato ao fechamento.

![Version](https://img.shields.io/badge/version-2.0.0-107a4a)
![Tests](https://img.shields.io/badge/tests-230%20passing-22c55e)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.1-000000?logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-8-646CFF?logo=vite&logoColor=white)
![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-4-06B6D4?logo=tailwindcss&logoColor=white)
![Platform](https://img.shields.io/badge/platform-Docker%20%7C%20Linux-0078D6?logo=docker&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

[![GitHub stars](https://img.shields.io/github/stars/nando0x/ProspectOS?style=social)](https://github.com/nando0x/ProspectOS)

<img src="https://res.cloudinary.com/doqqbpc2u/image/upload/v1783540529/ProspecOS_Print_pfnrc9.png" alt="Dashboard do ProspectOS" width="800" />

<!-- 🎬 Placeholder: GIF de demo (buscar, filtrar, gerar mensagem, mover no Kanban) -->
<!-- <img src="docs/demo.gif" alt="Demo do ProspectOS" width="800" /> -->

</div>

---

## 📋 Índice

- [O que é](#-o-que-é)
- [⚠️ Antes de usar](#️-antes-de-usar)
- [Features](#-features)
- [Quickstart](#-quickstart)
- [MCP e agentes.chat](docs/MCP.md)
- [Uso no dia a dia](#-uso-no-dia-a-dia)
- [Stack](#-stack)
- [Estrutura do projeto](#-estrutura-do-projeto)
- [Filosofia do projeto](#-filosofia-do-projeto)
- [Perguntas comuns](#-perguntas-comuns)
- [Contribuindo](#-contribuindo)
- [Licença](#-licença)
- [Agradecimentos](#-agradecimentos)

---

## 🎯 O que é

**ProspectOS** é uma ferramenta de prospecção de leads para quem vende sites, landing pages ou serviços digitais para pequenos negócios locais.

Ela resolve um problema específico de ponta a ponta: encontrar empresas que **precisam de um site** e transformá-las em conversas de venda. O ProspectOS varre o **Google Maps** (por nicho + cidade, ou por pino e raio num mapa) e os **comentários de posts do Instagram**, **analisa o site de cada empresa** para separar quem não tem site de quem tem um site ruim/lento/inseguro, prioriza por um score, e para cada lead entrega a **estratégia de abordagem**, a **mensagem pronta por IA** e um **diagnóstico em PDF** para mandar no WhatsApp — tudo num CRM visual com funil, follow-up e analytics.

**Para quem é:**
- Freelancers e agências de web design/landing pages que fazem a própria prospecção
- Devs e estudantes que querem estudar scraping, integração com IA e um CRM full-stack na prática
- Qualquer pessoa curiosa sobre como automatizar geração de leads locais

**Por que foi criado:** nasceu como ferramenta pessoal para simplificar um processo manual e repetitivo (abrir o Maps, checar site por site, anotar em planilha) e cresceu até virar uma ferramenta de prospecção completa. É uma base de código real e funcional, aberta para você aprender, adaptar e usar por sua conta.

> 💡 Continua sendo software que você roda localmente, na sua máquina, por sua conta e risco — não um SaaS pronto. Leia os avisos abaixo antes de usar.

---

## ⚠️ Antes de usar

Leia isto com atenção antes de rodar qualquer coisa:

- 🕷️ **Isto é uma ferramenta de scraping.** Raspar o Google Maps e o Instagram pode violar os Termos de Uso dessas plataformas. Use por sua conta e risco.
- 📸 **O módulo do Instagram usa sua conta pessoal** (via [instagrapi](https://github.com/subzeroid/instagrapi)) para logar e consultar dados. Isso pode resultar em **checkpoint de segurança ou banimento temporário/permanente da conta**. Recomendado: use uma conta secundária, rode com moderação, e nunca compartilhe o arquivo de sessão gerado.
- 💬 **O cockpit de conversa funciona no modo manual pelo navegador.** Você registra ou cola as mensagens para analisá-las; nenhuma mensagem é enviada automaticamente.
- 🔧 **Sem garantia de funcionamento contínuo.** Instagram e Google mudam suas proteções com frequência. Se algo parar de funcionar, é provavelmente por isso.
- 🚫 **Sem afiliação** com Google, Meta/Instagram, nem com os projetos de terceiros usados (`gosom/google-maps-scraper`, `instagrapi`).
- 📄 Fornecido **"como está"**, sem garantias. Veja [`LICENSE`](LICENSE) (MIT).
- 🐳 **Execução em container Linux.** O painel é acessado pelo navegador em qualquer sistema operacional.
- 🐳 **Dokploy:** o Docker compila o frontend e o scraper, instala Chromium/Playwright e executa a aplicação em um container Linux.

---

## ✨ Features

| Área | O que faz |
|---|---|
| 🗺️ **Canal Google Maps** | Busca por nicho + cidade **ou por pino e raio num mapa** (estilo segmentação do Facebook Ads), com catálogo de 170+ nichos clicáveis |
| 🔎 **Análise de site real** | Abre o site de cada empresa e detecta **sem site, site fora do ar, sem HTTPS, SSL inválido, não-mobile, lento ou feito em construtor pronto** (Wix, Canva...) — site ruim também é lead |
| 🩻 **Raio-X do site** | Extrai do HTML o que o site **tem e o que falta** (WhatsApp, telefone, e-mail, mapa, fotos, meta description, favicon) — dado real, não chute |
| 📄 **Diagnóstico em PDF** | Relatório de uma página pronto pra mandar no WhatsApp: reputação, problemas em linguagem leiga, raio-X e **nota oficial do Google PageSpeed** |
| 📸 **Canal Instagram** | Extrai comentários de um post, enriquece o perfil de cada autor e classifica prioridade com IA, com retomada de análises interrompidas |
| 🧠 **Mensagens com IA** | Copy de abordagem e follow-up **na sua voz** (perfil do vendedor), citando detalhes reais do site, com fallback entre 3 provedores gratuitos (Gemini, Groq, NVIDIA) |
| 🎯 **Estratégia por lead** | Cada lead vem com cenário detectado, ângulo de venda, ganchos concretos e objeções com respostas prontas |
| 🔥 **Score de priorização** | Nota + volume de avaliações + situação do site num score 0-100 para ordenar a fila de abordagem |
| ⚡ **Sessão de prospecção** | Modo foco: um lead por vez do mais quente ao mais frio (follow-ups primeiro), abordagem em um clique com atalhos de teclado |
| 📋 **Tarefas de hoje** | Follow-ups vencidos + leads quentes, cada um com o WhatsApp já preenchido |
| 📊 **CRM visual + Kanban** | Funil de status com histórico, drag-and-drop, tags, observações e follow-up com cadência crescente (+3/+5/+7 dias) |
| 📈 **Analytics** | Funil de conversão e desempenho por nicho, para os dois canais separados e combinados |
| 🧰 **Produtividade** | Filtros (inclusive por situação do site), histórico de buscas, busca global (Ctrl+K), exportação CSV, ações em lote, tema claro/escuro |
| 🔐 **Segurança** | As configurações do painel ficam no banco persistido pelo volume Docker |

---

## 🚀 Quickstart

### Requisitos

- Docker Engine e Docker Compose
- Um navegador moderno; o painel pode ser acessado em qualquer sistema operacional

### Instalação com Docker Compose

Clone o repositório e entre na pasta do projeto:

    git clone https://github.com/Isaaccelso/LeadTrack.git
    cd LeadTrack

Configure o acesso ao painel e a chave de sessão antes de iniciar:

    cp backend/.env.example backend/.env

Edite backend/.env e defina PROSPECCAO_LOGIN, PROSPECCAO_SENHA e uma PROSPECCAO_SECRET_KEY aleatória e estável (gere uma com docker run --rm python:3.11-slim python -c "import secrets; print(secrets.token_hex(32))"). Em produção com HTTPS, use PROSPECCAO_COOKIE_SECURE=true. Configure pelo menos uma chave de IA para gerar mensagens e classificar leads (Gemini, Groq ou NVIDIA); elas também podem ser definidas em Configurações depois que o painel iniciar.

Construa e inicie a aplicação:

    docker compose up --build -d

Abra http://localhost:5000 e entre com o login configurado. O Compose cria o volume prospectos-data, montado em /data, para manter o banco, backups, logs e sessões entre recriações do container. Para parar sem remover dados, execute docker compose down. Não use docker compose down --volumes se quiser preservar seus dados.

### Atualização pelo Docker Compose

Baixe as alterações e reconstrua a imagem mantendo o volume:

    git pull
    docker compose up --build -d

O volume prospectos-data não é removido por esses comandos.

### Instalação no Dokploy

Crie um serviço Docker Compose apontando para o repositório e a branch desejada. Use o Dockerfile da raiz, exponha a porta interna 5000 e monte um volume persistente em /data. Configure PROSPECCAO_LOGIN, PROSPECCAO_SENHA e uma PROSPECCAO_SECRET_KEY estável como variáveis do serviço. Com domínio HTTPS, defina PROSPECCAO_COOKIE_SECURE=true. O healthcheck da imagem consulta /api/auth/status.

Antes de publicar uma atualização, faça backup do volume persistente. Mantenha as mesmas credenciais e a mesma chave de sessão durante atualizações e recriações.

### Dependências reproduzíveis e validação

As dependências Python ficam em backend/pyproject.toml e backend/uv.lock. O Docker usa uv 0.13.8 e instala somente as dependências de produção. Uma alteração no manifesto sem atualização do lockfile interrompe o build.

Para atualizar dependências durante o desenvolvimento, use uv e versione juntos pyproject.toml, uv.lock e requirements.txt:

    python -m pip install uv==0.13.8
    uv add --project backend nome-do-pacote
    uv export --project backend --frozen --no-dev --format requirements-txt --output-file backend/requirements.txt --quiet

Os testes automatizados e a construção Linux da imagem são validados pelo GitHub Actions em pull requests. Para reproduzir a validação localmente em Linux:

    uv sync --project backend --locked
    cd backend
    uv run --locked pytest
    cd ../frontend
    npm ci
    npm run build
    npm run lint
    cd ..
    docker build -t leadtrack:verify .
    python scripts/check-container.py leadtrack:verify

A verificação do container usa dados descartáveis e uma rede isolada por padrão. Uma busca real pode ser verificada com a opção --live-search, quando houver acesso autorizado aos serviços externos.

### Scraper do Google Maps

A imagem compila uma versão fixada do projeto original gosom/google-maps-scraper para Linux e inclui Chromium e Playwright. Nenhum executável ou navegador precisa ser baixado durante a captura. A Google Places API continua disponível como fonte alternativa opcional em Configurações → Fonte de dados.

### Configuração de captura

Defina estas variáveis em backend/.env no Docker Compose ou no ambiente do serviço Dokploy. Elas são validadas na inicialização, aplicadas às buscas textuais e geográficas e registradas nos logs sem incluir URLs ou credenciais de proxy.

| Variável | Padrão | Limite ou formato |
|---|---:|---|
| GOSOM_CONCURRENCY | 4 | 1 a 32 workers |
| GOSOM_DEPTH | 10 | 1 a 100 |
| GOSOM_LANG | pt | Código como pt ou pt-BR |
| GOSOM_TIMEOUT | 900 | Segundos, de 1 a 86400 |
| GOSOM_INACTIVITY | 3m | Duração Go positiva, até o timeout |
| GOSOM_FAST_MODE | false | true ou false |
| GOSOM_EMAIL | false | true ou false |

Cada worker aumenta o consumo de CPU e memória do Chromium. Em VPS limitada, comece com 1 ou 2 workers e aumente gradualmente enquanto acompanha memória e logs. Aumentar a profundidade também amplia o tempo de busca. O modo rápido usa uma busca geográfica e retorna um conjunto diferente de campos; ele não pode ser combinado com extração de e-mails. A extração de e-mails visita sites e pode aumentar a duração. Proxies e parâmetros de localização continuam disponíveis nas configurações e na busca por mapa.

### Instagram

Acesse Configurações → Conta do Instagram no painel para iniciar a sessão. A senha é usada para autenticar e não é mantida pelo formulário; se a conta pedir verificação, informe o código 2FA na própria tela. A sessão autenticada é usada pelo canal de comentários e perfis. Consulte backend/instagram/LEIA-ME.md para os cuidados de segurança.
## 🛠️ Uso no dia a dia

**Canal Google Maps:**
```
Clique em "Nova busca" e escolha o modo:
- Por texto: nicho + cidade, um por linha (ex: corretor de imóveis em Curitiba)
- Por mapa: solte pinos, ajuste o raio de cada um e selecione os nichos no catálogo
```
A ferramenta analisa o site de cada empresa e mantém no CRM quem **não tem site ou tem site ruim** (fora do ar, inseguro, lento, não-mobile, construtor pronto...), descartando quem já tem um site decente.

**Canal Instagram:**
```
Cole o link de um post. A ferramenta extrai os comentários,
enriquece o perfil de cada autor e classifica a prioridade com IA
```

**Prospecção em ritmo:** abra a **Sessão de prospecção** — um lead por vez, do mais quente ao mais frio (follow-ups vencidos primeiro), com a estratégia e a mensagem prontas e abordagem em um clique. Ou a tela **Tarefas de hoje** para os follow-ups do dia.

**Em cada lead**, você tem:
- A **estratégia de abordagem** (cenário, ângulo, ganchos e objeções)
- O **raio-X do site** (o que tem e o que falta)
- A **mensagem por IA** na sua voz, e o **diagnóstico em PDF** para mandar no WhatsApp
- Funil de status (Kanban ou lista), tags, observações, follow-up com data e exportação CSV

> 💡 Aperte **Ctrl+K** de qualquer lugar para achar um lead pelo nome ou pular para uma tela.

---

## 🧱 Stack

**Backend**
- Python 3.11+ · Flask 3.1 (blueprints) · SQLite
- [instagrapi](https://github.com/subzeroid/instagrapi) (Instagram) · [gosom/google-maps-scraper](https://github.com/gosom/google-maps-scraper) (Maps, via Playwright)
- Gemini / Groq / NVIDIA Build (geração de texto e classificação por IA, com fallback automático)
- fpdf2 (diagnóstico em PDF) · keyring (cofre de credenciais) · PageSpeed Insights (opcional)

**Frontend**
- React 19 · TypeScript · Vite 8 · Tailwind CSS 4
- shadcn/ui (Radix primitives) · TanStack React Query · React Router 7
- Recharts (analytics) · Leaflet + OpenStreetMap (busca por mapa) · Framer Motion (animações) · Sonner (toasts) · dnd-kit (Kanban)

---

## 📁 Estrutura do projeto

```
ProspectOS/
├── backend/
│   ├── app.py                # monta o Flask e registra os blueprints
│   ├── rotas_*.py            # rotas por domínio (leads, instagram, analytics, config)
│   ├── ia.py                 # provedores de IA, prompts e fallback
│   ├── jobs.py               # jobs de background (scraper e análise do Instagram)
│   ├── processar.py          # análise de site + filtro/dedupe + schema do banco
│   ├── diagnostico.py        # geração do diagnóstico em PDF
│   ├── db.py                 # conexão, cofre de credenciais e backup
│   ├── instagram/            # login, raspagem e enriquecimento de perfis
│   └── tests/                # suíte de testes (pytest, 230 testes)
└── frontend/
    ├── src/
    │   ├── pages/            # telas (dashboard, leads, sessão, tarefas, analytics...)
    │   ├── components/       # UI por domínio (leads/, instagram/, dashboard/, search-modal/...)
    │   ├── hooks/            # data-fetching e mutations (React Query)
    │   ├── services/         # chamadas HTTP para a API do backend
    │   ├── lib/              # estratégia, catálogo de nichos, utilitários
    │   └── types/            # tipos TypeScript espelhando o schema do backend
    └── public/
```

---

## 💭 Filosofia do projeto

- **Dois canais, uma experiência.** Google Maps e Instagram têm fluxos de dados bem diferentes, mas o produto final (funil, tags, follow-up, IA) é espelhado nos dois. O que funciona num canal deveria funcionar igual no outro.
- **IA com fallback, nunca bloqueante.** Toda geração de texto por IA tenta múltiplos provedores gratuitos em sequência antes de desistir, porque depender de uma única API gratuita é assumir que ela vai falhar (cota, instabilidade) em algum momento.
- **Honestidade sobre os riscos.** Scraping e automação de contas pessoais têm risco real de banimento/bloqueio. O projeto não esconde isso em letra miúda: os avisos ficam no topo do README, não no rodapé.
- **Simples de operar.** Docker Compose padroniza a instalação e as atualizações; o painel funciona no navegador em qualquer sistema operacional.

---

## ❓ Perguntas comuns

**Quero apagar tudo e começar do zero.**
Pare o serviço, faça uma cópia do volume prospectos-data se quiser guardar os dados e só então remova o volume. A remoção do volume apaga banco, sessões, backups e demais dados da aplicação.

**Como acompanho os logs?**
Use docker compose logs -f prospectos. Em Dokploy, consulte os logs do serviço. A aplicação também mantém logs com rotação dentro de /data/logs.

**O canal Instagram depende do scraper do Google Maps?**
Não. Os canais são independentes; o login do Instagram é feito em Configurações no painel.

**Minha conta do Instagram perdeu a sessão.**
Entre novamente em Configurações → Conta do Instagram. Veja backend/instagram/LEIA-ME.md para os cuidados com sessões e automação.
## 🤝 Contribuindo

Contribuições são bem-vindas! Este é um projeto mantido nas horas vagas, então o processo é leve. Veja o guia completo em **[CONTRIBUTING.md](CONTRIBUTING.md)** — setup de dev, como rodar os testes e as convenções de código.

Resumo:

1. Abra uma [issue](../../issues) descrevendo o bug ou a ideia antes de codar algo grande. Isso evita retrabalho.
2. Para PRs pequenos (fix de bug, melhoria de doc), pode mandar direto.
3. Mantenha o padrão de código existente (nomes em português no domínio do negócio, testes com `pytest` no backend).
4. Seja respeitoso nas discussões. Sem necessidade de um processo formal, só bom senso.

---

## 📄 Licença

[MIT](LICENSE). Use, modifique e redistribua livremente, mas por sua conta e risco (veja os avisos no topo deste README).

---

## 🙏 Agradecimentos

- [gosom/google-maps-scraper](https://github.com/gosom/google-maps-scraper): scraper de Google Maps usado como dependência externa
- [subzeroid/instagrapi](https://github.com/subzeroid/instagrapi): biblioteca usada para o canal Instagram
- [shadcn/ui](https://ui.shadcn.com/): componentes base do frontend
- Google Gemini, Groq e NVIDIA Build: provedores de IA gratuitos usados na geração de texto

<div align="center">

Feito com foco em resolver um problema real de prospecção. Se ajudou você, considere deixar uma ⭐.

</div>

### Logs e execução no Dokploy

A aplicação e os eventos do scraper são enviados ao stdout em JSON e aparecem nos logs do serviço no Dokploy. O arquivo /data/logs/prospeccao.log também é mantido com rotação. Falhas incluem stack trace; eventos de conclusão do scraper incluem código de saída e duração.

O Playwright usa o Node, Chromium e driver instalados durante o build da imagem.
