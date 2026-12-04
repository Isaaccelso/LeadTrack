"""Regressões do runtime Linux empacotado na imagem Docker."""

import sys
import subprocess
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import jobs


def test_remove_caminho_legado_de_node_e_usa_driver_da_imagem(monkeypatch):
    monkeypatch.setenv("HOME", "/data")
    monkeypatch.setenv("PLAYWRIGHT_NODEJS_PATH", "/legacy/node")
    ambiente = jobs.ambiente_scraper()
    assert ambiente["HOME"] == "/data"
    assert "PLAYWRIGHT_NODEJS_PATH" not in ambiente


@pytest.mark.skipif(not Path("/proc").exists(), reason="process groups are validated on Linux")
def test_timeout_encerra_filhos_que_ignoram_sigterm():
    codigo_filho = (
        "import signal, time; "
        "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
        "time.sleep(60)"
    )
    codigo_pai = (
        "import subprocess, sys, time\n"
        f"filho = subprocess.Popen([sys.executable, '-c', {codigo_filho!r}])\n"
        "print(filho.pid, flush=True)\n"
        "while True:\n"
        "    print('progresso', flush=True)\n"
        "    time.sleep(0.05)\n"
    )
    linhas = []
    with pytest.raises(subprocess.TimeoutExpired):
        jobs.rodar_scraper_com_progresso(
            [sys.executable, "-c", codigo_pai],
            cwd=None,
            env=None,
            timeout_segundos=1,
            callback_linha=linhas.append,
        )

    pid_filho = int(linhas[0])
    stat = Path(f"/proc/{pid_filho}/stat")

    def estado_processo():
        try:
            return stat.read_text().split()[2]
        except FileNotFoundError:
            return None

    limite = time.monotonic() + 3
    estado = estado_processo()
    while estado not in (None, "Z") and time.monotonic() < limite:
        time.sleep(0.05)
        estado = estado_processo()
    assert estado in (None, "Z")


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
