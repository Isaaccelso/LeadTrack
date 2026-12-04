"""Smoke test da imagem final: python scripts/check-container.py leadtrack:verify."""

import subprocess
import sys
import time
import uuid

image = sys.argv[1] if len(sys.argv) > 1 else "leadtrack:verify"
name = "leadtrack-check-" + uuid.uuid4().hex[:12]


def docker(*args, **kwargs):
    return subprocess.run(["docker", *args], check=True, text=True, **kwargs)


checks = r'''
import http.cookiejar
import json
import os
from pathlib import Path
import subprocess
import urllib.error
import urllib.request

assert os.getuid() == 10001, "O app precisa rodar sem root"
base = "http://127.0.0.1:5000"
client = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
def get(path):
    return client.open(base + path, timeout=10)

assert b'<html' in get('/').read().lower(), "Frontend ausente"
assert json.load(get('/api/auth/status'))['configurado'] is True
try:
    get('/api/leads')
    raise AssertionError("API liberada sem login")
except urllib.error.HTTPError as exc:
    assert exc.code == 401
login = urllib.request.Request(base + '/api/auth/login',
    data=json.dumps({'login': 'smoke', 'senha': 'container-check-only'}).encode(),
    headers={'Content-Type': 'application/json'})
assert json.load(client.open(login, timeout=10))['ok'] is True
assert json.load(get('/api/auth/status'))['autenticado'] is True
assert get('/api/leads').status == 200, "API/banco indisponivel"
probe = Path('/data/.write-check')
probe.write_text('ok')
probe.unlink()
subprocess.run(['uv', 'pip', 'check'], check=True)
subprocess.run(['google-maps-scraper', '-h'], check=True, capture_output=True, timeout=15)
import jobs
os.environ.update({
    'GOSOM_CONCURRENCY': '1',
    'GOSOM_DEPTH': '2',
    'GOSOM_LANG': 'pt',
    'GOSOM_TIMEOUT': '30',
    'GOSOM_INACTIVITY': '2s',
    'GOSOM_FAST_MODE': 'false',
    'GOSOM_EMAIL': 'false',
})
ambiente = jobs.ambiente_scraper()
assert 'PLAYWRIGHT_NODEJS_PATH' not in ambiente, 'Container recebeu Node externo'
config = jobs.configuracao_gosom(ambiente)
comando = jobs.montar_comando_scraper('/data/smoke-empty.csv', config)
assert comando[comando.index('-c') + 1] == '1'
assert comando[comando.index('-depth') + 1] == '2'
assert comando[comando.index('-lang') + 1] == 'pt'
assert '-fast-mode' not in comando and '-email' not in comando
# Inicializa o binário e o driver pela mesma chamada de produção, sem busca externa.
Path('/data/queries.txt').write_text('')
erro = jobs._executar_scraper(Path('/data/smoke-empty.csv'), ambiente)
assert erro is None, erro
chromes = list(Path('/opt/browsers').glob('chromium-*/chrome-linux*/chrome'))
assert chromes, "Chromium ausente"
result = subprocess.run([str(chromes[0]), '--headless', '--no-sandbox', '--disable-dev-shm-usage',
    '--dump-dom', 'data:text/html,<p>leadtrack-browser-ok</p>'],
    check=True, capture_output=True, text=True, timeout=30)
assert 'leadtrack-browser-ok' in result.stdout, "Chromium nao iniciou"
print('OK: frontend, login, API, banco, permissoes, dependencias, scraper e Chromium')
'''

if "--live-search" in sys.argv[2:]:
    checks += r'''
import app  # configura os mesmos handlers de log da aplicação
import csv
Path('/data/queries.txt').write_text('restaurantes em Fortaleza Ceara\n')
saida = Path('/data/smoke-fortaleza.csv')
erro = jobs._executar_scraper(saida, jobs.ambiente_scraper(),
    ('-c', '1', '-depth', '1', '-exit-on-inactivity', '30s'))
assert erro is None, erro
with saida.open() as arquivo:
    empresas = list(csv.DictReader(arquivo))
assert empresas, 'Busca real nao retornou empresas'
print(f'OK: busca real em Fortaleza retornou {len(empresas)} empresas')
'''

try:
    network = [] if "--live-search" in sys.argv[2:] else ["--network", "none"]
    docker("run", "-d", "--name", name, *network,
           "-e", "PROSPECCAO_LOGIN=smoke",
           "-e", "PROSPECCAO_SENHA=container-check-only",
           "-e", "PROSPECCAO_SECRET_KEY=container-check-only-secret", image)
    for _ in range(60):
        state = docker("inspect", "--format", "{{.State.Health.Status}}", name,
                       capture_output=True).stdout.strip()
        if state == "healthy":
            break
        if state == "unhealthy":
            raise RuntimeError("Container unhealthy")
        time.sleep(2)
    else:
        raise RuntimeError("Container nao ficou healthy em 120 segundos")
    docker("exec", name, "python", "-c", checks)
    logs = docker("logs", name, capture_output=True)
    assert 'servindo em http://' in logs.stdout + logs.stderr, 'Logs de startup ausentes do Docker'
finally:
    subprocess.run(["docker", "logs", "--tail", "40", name], check=False)
    subprocess.run(["docker", "rm", "-fv", name], check=False)
