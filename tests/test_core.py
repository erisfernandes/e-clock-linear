from datetime import datetime

from eclock import core, tema


def test_total():
    assert core.total_segmentos() == 48


def test_acesos():
    assert core.acesos(datetime(2026, 1, 1, 0, 0)) == 1
    assert core.acesos(datetime(2026, 1, 1, 0, 30)) == 2
    assert core.acesos(datetime(2026, 1, 1, 19, 29)) == 39
    assert core.acesos(datetime(2026, 1, 1, 23, 59)) == 48


def test_cores_por_faixa():
    assert core.cor(0, True) == tema.FAIXAS[0][1]
    assert core.cor(11, True) == tema.FAIXAS[0][1]
    assert core.cor(12, True) == tema.FAIXAS[1][1]
    assert core.cor(47, False) == tema.APAGADO_DIGITAL  # digital: cinza
    assert core.cor(47, False, "analogico") == "#1f0308"  # analógico: vermelho da noite bem apagado
    assert core.cor(0, False, "analogico") == "#00181e"


def test_camadas_de_luz():
    assert core.camadas(0, True) == [tema.FUNDO] + [tema.FAIXAS[0][1]] * tema.CAMADAS_LUZ  # digital: chapado
    acesa = core.camadas(0, True, "analogico")
    assert len(acesa) == tema.CAMADAS_LUZ + 1
    assert acesa[1] == core.misturar(tema.FAIXAS[0][1], "#000000", tema.SOMBRA_CANTO)  # canto mais escuro
    assert acesa[-1] == core.misturar(tema.FAIXAS[0][1], "#ffffff", tema.BRILHO_CENTRO)
    assert core.camadas(47, False, "analogico") == [tema.FUNDO] + ["#1f0308"] * tema.CAMADAS_LUZ
    assert core.misturar("#000000", "#ffffff", 0.5) == "#808080"


def test_ler_config():
    assert core.ler_config(None)["escala"] == 1.0
    cfg = core.ler_config({"escala": 0.2, "marcas": [14, 14, 99, "x", 0, 14.5, 3.3, True], "x": 5, "y": "a"})
    assert cfg == {"escala": 0.2, "marcas": [0, 14, 14.5], "x": 5, "y": 50, "estilo": "digital"}
    assert core.ler_config({"escala": 7})["escala"] == 1.0
    assert core.ler_config({})["estilo"] == "digital"
    assert core.ler_config({"estilo": "analogico"})["estilo"] == "analogico"
    assert core.ler_config({"estilo": "neon"})["estilo"] == "digital"
    assert core.ler_config({"escala": 0.737})["escala"] == 0.74
    assert core.ler_config({"escala": True})["escala"] == 1.0
    assert core.limitar_escala(9) == tema.ESCALA_MAX
    assert core.limitar_escala(0.01) == tema.ESCALA_MIN
    assert core.largura(1.0) == 1610
    assert core.largura(core.limitar_escala(1.4, 1920)) <= 1920  # notebook da certificação da Store
    assert core.limitar_escala(1.0, 1920) == 1.0
