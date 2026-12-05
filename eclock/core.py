"""Regra do relógio: quantos segmentos estão acesos e a cor de cada um."""

from datetime import datetime

from eclock import tema


def total_segmentos() -> int:
    return 24 * tema.SEGMENTOS_POR_HORA


def acesos(agora: datetime) -> int:
    """Segmentos acesos: os já começados, contando o atual."""
    minutos = agora.hour * 60 + agora.minute
    return minutos * tema.SEGMENTOS_POR_HORA // 60 + 1


def cor(indice: int, aceso: bool, estilo: str = "digital") -> str:
    hora = indice / tema.SEGMENTOS_POR_HORA
    acesa = [f for f in tema.FAIXAS if f[0] <= hora][-1][1]
    if aceso:
        return acesa
    if estilo == "digital":
        return tema.APAGADO_DIGITAL
    return misturar(tema.FUNDO, acesa, tema.APAGADO_ANALOGICO)


def misturar(a: str, b: str, t: float) -> str:
    """Cor entre a (t=0) e b (t=1)."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t):02x}" for i in (1, 3, 5))


def camadas(indice: int, aceso: bool, estilo: str = "digital") -> list[str]:
    """Cores do bloco: halo e depois as camadas do canto ao centro. Digital e apagado são chapados, sem halo."""
    base = cor(indice, aceso, estilo)
    if not aceso or estilo != "analogico":
        return [tema.FUNDO] + [base] * tema.CAMADAS_LUZ
    passos = tema.CAMADAS_LUZ - 1
    # do canto (sombra) ao centro (brilho), passando pela cor pura
    t = [-tema.SOMBRA_CANTO + (tema.SOMBRA_CANTO + tema.BRILHO_CENTRO) * k / passos for k in range(tema.CAMADAS_LUZ)]
    centro = [misturar(base, "#000000", -x) if x < 0 else misturar(base, "#ffffff", x) for x in t]
    return [misturar(tema.FUNDO, base, tema.FORCA_HALO)] + centro


def largura(escala: float = 1.0) -> int:
    """Largura da janela, em pixels, nessa escala."""
    n = total_segmentos()
    return round((2 * tema.MARGEM_LADO + n * (tema.LARGURA_SEGMENTO + tema.VAO) - tema.VAO) * escala)


def limitar_escala(escala: float, tela: int = 0) -> float:
    """Escala entre o mínimo e o máximo; com a largura da tela, nunca passa dela."""
    maxima = tema.ESCALA_MAX
    if tela:
        maxima = min(maxima, int(tela / largura() * 100) / 100)
    return round(min(maxima, max(tema.ESCALA_MIN, escala)), 2)


def ler_config(dados: object) -> dict:
    """Valida a config lida do disco; valor estranho volta ao padrão."""
    cfg = {"escala": 1.0, "marcas": [], "x": 50, "y": 50, "estilo": tema.ESTILOS[0]}
    if not isinstance(dados, dict):
        return cfg
    e = dados.get("escala")
    if isinstance(e, (int, float)) and not isinstance(e, bool) and tema.ESCALA_MIN <= e <= tema.ESCALA_MAX:
        cfg["escala"] = round(e, 2)
    marcas = dados.get("marcas")
    if isinstance(marcas, list):
        cfg["marcas"] = sorted({m for m in marcas if isinstance(m, (int, float)) and not isinstance(m, bool)
                                and 0 <= m <= 24 and (m * 2).is_integer()})  # hora cheia ou meia hora
    if dados.get("estilo") in tema.ESTILOS:
        cfg["estilo"] = dados["estilo"]
    for k in ("x", "y"):
        if isinstance(dados.get(k), int) and -10_000 < dados[k] < 10_000:
            cfg[k] = dados[k]
    return cfg
