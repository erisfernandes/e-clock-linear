"""Gera todas as partes gráficas a partir de um desenho só (o ícone) e das capturas do app.

Uso: python loja/artes.py            tudo (abre o relógio para fotografar)
     python loja/artes.py --msix DIR  só os logos do pacote MSIX em DIR (sem abrir janela)
Saída: eclock/icone.ico, loja/Imagens/Logo, loja/Imagens/Arte e loja/Imagens/Capturas/<pt|en|es>.
"""

import os
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageGrab

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from eclock import core, tema

IMAGENS = RAIZ / "loja" / "Imagens"


def icone(lado: int) -> Image.Image:
    """O desenho único: quadrado escuro com 4 blocos, um por faixa do dia; o último ainda apagado."""
    g = 4  # desenha maior e reduz, para bordas lisas
    t = lado * g
    img = Image.new("RGBA", (t, t), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, t - 1, t - 1), radius=t * 0.22, fill=tema.FUNDO)
    cores = [f[1] for f in tema.FAIXAS[:3]] + [core.cor(core.total_segmentos() - 1, False)]
    margem, vao = t * 0.17, t * 0.05
    larg = (t - 2 * margem - 3 * vao) / 4
    for i, cor in enumerate(cores):
        x = margem + i * (larg + vao)
        d.rounded_rectangle((x, t * 0.28, x + larg, t * 0.72), radius=t * 0.02, fill=cor)
    return img.resize((lado, lado), Image.LANCZOS)


def capturar(estilo: str = "digital") -> Image.Image:
    """Abre o relógio de verdade (com 14 h e 9 h 30 marcadas) e fotografa a janela."""
    os.environ["APPDATA"] = tempfile.mkdtemp()  # não mexe na config de quem roda
    import ctypes
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
    from eclock.app import Relogio
    r = Relogio()
    r.raiz.geometry("+40+40")
    r.cfg["estilo"] = estilo
    r._desenhar()
    r._marcar(14, True)
    r._marcar(9.5, True)
    r.raiz.update()
    r.raiz.after(300)
    r.raiz.update()
    x, y = r.raiz.winfo_rootx(), r.raiz.winfo_rooty()
    foto = ImageGrab.grab((x, y, x + r.raiz.winfo_width(), y + r.raiz.winfo_height())).convert("RGBA")
    r.raiz.destroy()
    # a janela tem cantos redondos: o que aparece atrás deles na foto vira transparente
    mascara = Image.new("L", foto.size, 0)
    ImageDraw.Draw(mascara).rounded_rectangle((0, 0, foto.width - 1, foto.height - 1), radius=10, fill=255)
    foto.putalpha(mascara)
    return foto


def fonte(tamanho: int) -> ImageFont.FreeTypeFont:
    for nome in ("bahnschrift.ttf", "segoeui.ttf"):
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def arte(largura: int, altura: int, relogio: Image.Image, titulo: str) -> Image.Image:
    img = Image.new("RGB", (largura, altura), tema.FUNDO)
    d = ImageDraw.Draw(img)
    lado = round(min(largura, altura) * 0.22)
    img.paste(icone(lado), ((largura - lado) // 2, round(altura * 0.2)), icone(lado))
    f = fonte(round(lado * 0.42))
    d.text((largura / 2, altura * 0.2 + lado * 1.35), titulo, fill=tema.TEXTO, font=f, anchor="mm")
    r = relogio.copy()
    r.thumbnail((round(largura * 0.9), altura))
    img.paste(r, ((largura - r.width) // 2, round(altura * 0.62)), r)
    return img


MSIX = {"Square44x44Logo": (44, 44), "Square150x150Logo": (150, 150), "Square71x71Logo": (71, 71),
        "Square310x310Logo": (310, 310), "Wide310x150Logo": (310, 150), "StoreLogo": (50, 50),
        "SplashScreen": (620, 300)}


def peca(w: int, h: int, cheio: bool) -> Image.Image:
    """Ícone centralizado num fundo transparente; cheio = sem margem (44 e StoreLogo)."""
    lado = round(min(w, h) * (1.0 if cheio else 0.76))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.paste(icone(lado), ((w - lado) // 2, (h - lado) // 2))
    return img


def ativos_msix(pasta: Path) -> None:
    pasta.mkdir(parents=True, exist_ok=True)
    for nome, (w, h) in MSIX.items():
        cheio = nome in ("Square44x44Logo", "StoreLogo")
        for e in (100, 125, 150, 200, 400):
            peca(round(w * e / 100), round(h * e / 100), cheio).save(pasta / f"{nome}.scale-{e}.png")
    for t in (16, 24, 32, 48, 256):
        for sufixo in ("", "_altform-unplated"):
            peca(t, t, True).save(pasta / f"Square44x44Logo.targetsize-{t}{sufixo}.png")


def main() -> None:
    # ícone do executável e da janela
    icone(256).save(RAIZ / "eclock" / "icone.ico", sizes=[(s, s) for s in (16, 20, 24, 32, 48, 64, 256)])

    logo = IMAGENS / "Logo"
    logo.mkdir(parents=True, exist_ok=True)
    for lado in (71, 150, 300):
        icone(lado).save(logo / f"logo-{lado}x{lado}.png")

    relogio = capturar()
    analogico = capturar("analogico")
    # capturas da Store: 1920 x 1080 com o relógio em cima de um fundo neutro
    for idioma in ("pt", "en", "es"):
        pasta = IMAGENS / "Capturas" / idioma
        pasta.mkdir(parents=True, exist_ok=True)
        for nome, foto in (("1-relogio.png", relogio), ("2-analogico.png", analogico)):
            tela = Image.new("RGB", (1920, 1080), "#2b2d33")
            r = foto.copy()
            r.thumbnail((1760, 1080))
            tela.paste(r, ((1920 - r.width) // 2, (1080 - r.height) // 2), r)
            tela.save(pasta / nome)
    antiga = IMAGENS / "Capturas" / "1-relogio.png"
    antiga.unlink(missing_ok=True)

    pasta = IMAGENS / "Arte"
    pasta.mkdir(parents=True, exist_ok=True)
    arte(1440, 2160, relogio, "e-clock").save(pasta / "poster-1440x2160.png")
    arte(2160, 2160, relogio, "e-clock").save(pasta / "caixa-2160x2160.png")
    print("Pronto: ícone, logos, capturas e artes")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--msix":
        ativos_msix(Path(sys.argv[2]))
    else:
        main()
