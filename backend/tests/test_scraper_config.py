import logging
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent.parent))
import jobs


def test_defaults_gosom_sao_tipados_e_limitados():
    config = jobs.configuracao_gosom({})
    assert config.concorrencia == 4
    assert config.profundidade == 10
    assert config.idioma == "pt"
    assert config.timeout_segundos == 900
    assert config.inatividade == "3m"
    assert config.modo_rapido is False
    assert config.extrair_email is False


def test_le_configuracao_customizada():
    config = jobs.configuracao_gosom({
        "GOSOM_CONCURRENCY": "2",
        "GOSOM_DEPTH": "6",
        "GOSOM_LANG": "pt-BR",
        "GOSOM_TIMEOUT": "600",
        "GOSOM_INACTIVITY": "1m30s",
        "GOSOM_FAST_MODE": "true",
        "GOSOM_EMAIL": "false",
    })
    assert config.concorrencia == 2
    assert config.profundidade == 6
    assert config.idioma == "pt-BR"
    assert config.timeout_segundos == 600
    assert config.inatividade == "1m30s"
    assert config.modo_rapido is True
    assert config.extrair_email is False


@pytest.mark.parametrize(
    ("nome", "valor"),
    [
        ("GOSOM_CONCURRENCY", "quatro"),
        ("GOSOM_CONCURRENCY", "0"),
        ("GOSOM_CONCURRENCY", "33"),
        ("GOSOM_DEPTH", "-1"),
        ("GOSOM_DEPTH", "101"),
        ("GOSOM_LANG", "português"),
        ("GOSOM_TIMEOUT", "novecentos"),
        ("GOSOM_TIMEOUT", "86401"),
        ("GOSOM_INACTIVITY", "3 minutos"),
        ("GOSOM_INACTIVITY", "20m"),
        ("GOSOM_FAST_MODE", "ativado"),
        ("GOSOM_EMAIL", "sim"),
    ],
)
def test_rejeita_configuracao_invalida(nome, valor):
    with pytest.raises(ValueError, match=nome):
        jobs.configuracao_gosom({nome: valor})


def test_fast_mode_e_email_nao_podem_ser_habilitados_juntos():
    with pytest.raises(ValueError, match="GOSOM_EMAIL"):
        jobs.configuracao_gosom({
            "GOSOM_FAST_MODE": "true",
            "GOSOM_EMAIL": "true",
        })


def test_monta_flags_preservando_proxies_e_area_geografica():
    config = jobs.configuracao_gosom({
        "GOSOM_CONCURRENCY": "3",
        "GOSOM_DEPTH": "7",
        "GOSOM_LANG": "pt",
        "GOSOM_TIMEOUT": "600",
        "GOSOM_INACTIVITY": "2m",
        "GOSOM_FAST_MODE": "true",
        "GOSOM_EMAIL": "false",
    })
    proxy = "http://usuario:senha@proxy.exemplo:8080"
    comando = jobs.montar_comando_scraper(
        "/data/resultado.csv",
        config,
        flags_extras=("-geo", "-23.5,-46.6", "-radius", "5000", "-zoom", "13"),
        proxies=proxy,
    )
    assert comando[:2] == [str(jobs.BINARIO_SCRAPER), "-input"]
    assert comando[comando.index("-c") + 1] == "3"
    assert comando[comando.index("-depth") + 1] == "7"
    assert comando[comando.index("-lang") + 1] == "pt"
    assert comando[comando.index("-exit-on-inactivity") + 1] == "2m"
    assert comando[comando.index("-geo") + 1] == "-23.5,-46.6"
    assert comando[comando.index("-radius") + 1] == "5000"
    assert comando[comando.index("-zoom") + 1] == "13"
    assert "-fast-mode" in comando and "-email" not in comando
    assert comando[comando.index("-proxies") + 1] == proxy


def test_modo_rapido_exige_coordenadas_e_email_usa_flag_propria():
    rapido = jobs.configuracao_gosom({"GOSOM_FAST_MODE": "true"})
    texto = jobs.montar_comando_scraper("/data/texto.csv", rapido)
    mapa = jobs.montar_comando_scraper(
        "/data/mapa.csv", rapido, flags_extras=("-geo", "-23.5,-46.6")
    )
    email = jobs.configuracao_gosom({"GOSOM_EMAIL": "true"})
    detalhado = jobs.montar_comando_scraper("/data/email.csv", email)
    assert "-fast-mode" not in texto
    assert "-fast-mode" in mapa
    assert "-email" in detalhado


def test_saida_de_processo_redige_credenciais_de_proxy(caplog):
    proxy = "http://usuario:senha@proxy.exemplo:8080"
    comando = [
        sys.executable,
        "-c",
        f"import sys; print({proxy!r}, file=sys.stderr)",
    ]
    caplog.set_level(logging.INFO, logger="jobs")
    codigo, stderr = jobs.rodar_scraper_com_progresso(
        comando,
        cwd=None,
        env=None,
        timeout_segundos=10,
        segredos_log=jobs._segredos_de_proxies(proxy),
    )
    assert codigo == 0
    assert proxy in stderr
    assert "senha" not in caplog.text
    assert "[proxy]" in caplog.text


def test_job_registra_configuracao_efetiva_sem_logar_proxy(
    caplog, monkeypatch, tmp_path
):
    binario = tmp_path / "google-maps-scraper"
    binario.write_text("fake")
    binario.chmod(0o755)
    proxy = "http://usuario:senha@proxy.exemplo:8080"
    chamada = {}

    monkeypatch.setattr(jobs, "BINARIO_SCRAPER", binario)
    monkeypatch.setattr(
        jobs.db,
        "obter_config",
        lambda chave: proxy if chave == "scraper_proxies" else None,
    )
    monkeypatch.setenv("GOSOM_CONCURRENCY", "2")
    monkeypatch.setenv("GOSOM_DEPTH", "6")
    monkeypatch.setenv("GOSOM_LANG", "pt")
    monkeypatch.setenv("GOSOM_TIMEOUT", "600")
    monkeypatch.setenv("GOSOM_INACTIVITY", "2m")
    monkeypatch.setenv("GOSOM_FAST_MODE", "false")
    monkeypatch.setenv("GOSOM_EMAIL", "false")
    monkeypatch.setattr(
        jobs,
        "rodar_scraper_com_progresso",
        lambda **kwargs: chamada.update(kwargs) or (0, ""),
    )

    caplog.set_level(logging.INFO, logger="jobs")
    assert jobs._executar_scraper(
        tmp_path / "resultado.csv", jobs.ambiente_scraper()
    ) is None
    assert "concurrency=2" in caplog.text
    assert "depth=6" in caplog.text
    assert "lang=pt" in caplog.text
    assert "timeout=600s" in caplog.text
    assert "inactivity=2m" in caplog.text
    assert "senha" not in caplog.text
    assert chamada["comando"][chamada["comando"].index("-proxies") + 1] == proxy
