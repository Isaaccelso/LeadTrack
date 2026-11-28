"""Regressão: o container Linux não pode receber um executável Windows."""

import sys
import subprocess
import time
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent.parent))
import jobs


def test_linux_usa_node_do_driver(monkeypatch):
    monkeypatch.setattr(jobs, "os", SimpleNamespace(name="posix", environ={"HOME": "/data"}))
    monkeypatch.setattr(jobs.db, "obter_config", lambda _: None)
    assert jobs.ambiente_scraper() == {"HOME": "/data"}


def test_respeita_node_do_ambiente(monkeypatch):
    monkeypatch.setattr(jobs, "os", SimpleNamespace(name="posix", environ={"PLAYWRIGHT_NODEJS_PATH": "/opt/node"}))
    monkeypatch.setattr(jobs.db, "obter_config", lambda _: None)
    assert jobs.ambiente_scraper()["PLAYWRIGHT_NODEJS_PATH"] == "/opt/node"


def test_configuracao_tem_prioridade(monkeypatch):
    monkeypatch.setattr(jobs, "os", SimpleNamespace(name="posix", environ={"PLAYWRIGHT_NODEJS_PATH": "/opt/node"}))
    monkeypatch.setattr(jobs.db, "obter_config", lambda _: "/custom/node")
    assert jobs.ambiente_scraper()["PLAYWRIGHT_NODEJS_PATH"] == "/custom/node"


def test_windows_preserva_fallback(monkeypatch, tmp_path):
    monkeypatch.setattr(jobs, "os", SimpleNamespace(name="nt", environ={}))
    monkeypatch.setattr(jobs.db, "obter_config", lambda _: None)
    monkeypatch.setattr(jobs, "caminho_recurso", lambda *args: tmp_path / "ausente.exe")
    assert jobs.ambiente_scraper()["PLAYWRIGHT_NODEJS_PATH"] == r"C:\Program Files\nodejs\node.exe"


def test_timeout_sem_stdout_encerra_processo():
    import pytest
    inicio = time.monotonic()
    with pytest.raises(subprocess.TimeoutExpired):
        jobs.rodar_scraper_com_progresso(
            [sys.executable, "-c", "import time; time.sleep(60)"],
            cwd=None, env=None, timeout_segundos=1,
        )
    assert time.monotonic() - inicio < 10


def test_log_container_tem_contexto_e_excecao():
    import json
    import logging
    from logging_config import ContainerFormatter
    try:
        raise RuntimeError("falha de teste")
    except RuntimeError:
        registro = logging.LogRecord("jobs", logging.ERROR, __file__, 1, "busca falhou", (), sys.exc_info())
    registro.event = "scraper.completed"
    registro.returncode = 1
    dados = json.loads(ContainerFormatter().format(registro))
    assert dados["service"] == "leadtrack"
    assert dados["event"] == "scraper.completed"
    assert dados["returncode"] == 1
    assert "RuntimeError: falha de teste" in dados["exception"]
