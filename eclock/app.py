"""Janela do relógio: barra sem borda, arrastável, menu no botão direito.

Um clique num número ou risco marca a hora (fica vermelha); duplo clique desmarca.
Tamanho: puxar o canto inferior direito, ou Ctrl + roda como um botão de volume.
"""

import json
import os
import sys
import tkinter as tk
from datetime import datetime
from pathlib import Path

from eclock import core, tema, textos
from eclock.menu import Menu

ARQUIVO = Path(os.environ.get("APPDATA", Path.home())) / "e-clock" / "config.json"


def carregar() -> dict:
    try:
        return core.ler_config(json.loads(ARQUIVO.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return core.ler_config(None)


class Relogio:
    def __init__(self) -> None:
        self.cfg = carregar()
        self.raiz = tk.Tk()
        self.raiz.configure(bg=tema.FUNDO)  # área nova ao puxar o canto nasce preta, sem piscar branco
        self.raiz.title(textos.TITULO)
        pasta = Path(getattr(sys, "_MEIPASS", Path(__file__).parent.parent))  # _MEIPASS: dentro do .exe
        try:
            self.raiz.iconbitmap(str(pasta / "eclock" / "icone.ico"))
        except tk.TclError:
            pass
        self.raiz.overrideredirect(True)
        try:  # cantos redondos da janela no Windows 11 (DWMWA_WINDOW_CORNER_PREFERENCE = ROUND)
            import ctypes
            self.raiz.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.raiz.winfo_id())
            dwm = ctypes.windll.dwmapi
            dwm.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(ctypes.c_int(2)), 4)
            # sem o contorno cinza do Windows 11 (DWMWA_BORDER_COLOR = DWMWA_COLOR_NONE)
            dwm.DwmSetWindowAttribute(hwnd, 34, ctypes.byref(ctypes.c_uint(0xFFFFFFFE)), 4)
        except (AttributeError, OSError):
            pass  # Windows 10 ou outro sistema: fica reto
        self.raiz.attributes("-topmost", True)
        self.raiz.geometry(f"+{self.cfg['x']}+{self.cfg['y']}")
        self.na_frente = True
        self.tela = tk.Canvas(self.raiz, bg=tema.FUNDO, highlightthickness=0)
        self.tela.pack(fill="both", expand=True)
        self.menu = Menu(self)
        self.tela.bind("<Button-3>", lambda e: self.menu.abrir(e.x_root, e.y_root))
        self.tela.bind("<Button-1>", self._pegar)
        self.tela.bind("<B1-Motion>", self._arrastar)
        self.tela.bind("<ButtonRelease-1>", self._soltar)
        self._puxando = self._quadro = None
        self._duplo = False
        self.tela.bind("<Control-MouseWheel>", self._roda)
        self.raiz.bind("<Escape>", lambda e: self.raiz.destroy())
        self._desenhar()
        self._atualizar()

    def _desenhar(self) -> None:
        # nunca mais largo que a tela (a Store testa em 1920 px com escala de 150%)
        s = self.cfg["escala"] = core.limitar_escala(self.cfg["escala"], self.raiz.winfo_screenwidth())
        n = core.total_segmentos()
        # tudo em pixel inteiro: com meio pixel os vãos e riscos saem tortos em alguns tamanhos
        larg, vao = max(2, round(tema.LARGURA_SEGMENTO * s)), max(1, round(tema.VAO * s))
        mrg, lado = round(tema.MARGEM * s), round(tema.MARGEM_LADO * s)
        passo = larg + vao
        base = mrg + round(tema.ALTURA_ESCALA * s)
        self.tela.delete("all")
        w, h = lado * 2 + n * passo - vao, base + round(tema.ALTURA_BARRA * s) + mrg
        self.tela.configure(width=w, height=h)
        self.raiz.geometry(f"{w}x{h}")
        fonte = (tema.FONTE[0], max(6, round(tema.FONTE[1] * s)))
        self._fonte, self._fonte_forte = fonte, (*fonte, "bold")
        self.blocos, self.rotulos = [], []
        alt_barra = round(tema.ALTURA_BARRA * s)
        for i in range(n + 1):
            # 0 na borda do primeiro bloco, 24 na borda do último, os outros no meio do vão
            x = lado if i == 0 else lado + n * passo - vao if i == n else lado + i * passo - vao // 2
            inteira = i % tema.SEGMENTOS_POR_HORA == 0
            v = i // tema.SEGMENTOS_POR_HORA if inteira else i / tema.SEGMENTOS_POR_HORA  # 14 ou 14.5
            alto = round((tema.RISCO_HORA if inteira else tema.RISCO_MEIA) * s)
            pe = base - round(tema.RISCO_VAO * s)
            # área invisível em volta do risco: o risco fino sozinho é difícil de acertar
            area = self.tela.create_rectangle(x - passo / 3, pe - tema.RISCO_HORA * s - 4 * s, x + passo / 3, pe,
                                              fill=tema.FUNDO, outline="")
            risco = self.tela.create_line(x, pe, x, pe - alto, width=max(2, round(tema.RISCO_PESO * s)),
                                          capstyle=tk.ROUND)
            itens = [area, risco]
            texto = None
            if inteira:
                texto = self.tela.create_text(x, pe - alto - 6 * s, text=str(v), font=fonte, anchor="s")
                itens.append(texto)
            for item in itens:
                self.tela.tag_bind(item, "<ButtonRelease-1>", lambda e, v=v: self._clique(e, v))
                self.tela.tag_bind(item, "<Double-Button-1>", lambda e, v=v: self._marcar(v, False))
                self.tela.tag_bind(item, "<Enter>", lambda e, v=v: self._sobre(v))
                self.tela.tag_bind(item, "<Leave>", lambda e: self._sobre(None))
            self.rotulos.append((v, texto, risco))
        # luz de cada bloco: brilho que vaza para fora, depois camadas do canto para o centro.
        # No digital o bloco é chapado: uma peça só, bem mais leve de desenhar.
        luz = self.cfg["estilo"] == "analogico"
        halos = []
        for i in range(n if luz else 0):
            x0 = lado + i * passo
            b = tema.HALO * s
            halos.append(self._redondo(x0 - b, base - b, x0 + larg + b, base + alt_barra + b, (tema.RAIO + 2) * s))
        for i in range(n):
            x0 = lado + i * passo
            camadas = [halos[i]] if luz else []
            for k in range(tema.CAMADAS_LUZ if luz else 1):
                d = round(k * larg * tema.RECUO_LUZ)
                camadas.append(self._redondo(x0 + d, base + d, x0 + larg - d, base + alt_barra - d,
                                             max(0, tema.RAIO * s - d)))
            self.blocos.append(camadas)
        # alça do canto: três riscos diagonais, como a borda serrilhada de um aparelho
        w, h = int(self.tela["width"]), int(self.tela["height"])
        for k in (5, 10, 15):
            self.tela.create_line(w - k, h - 3, w - 3, h - k, fill=tema.ALCA_COR, width=1, tags="alca")
        area = self.tela.create_rectangle(w - tema.ALCA, h - tema.ALCA, w, h, fill="", outline="", tags="alca")
        self.tela.tag_bind(area, "<Enter>", lambda e: self.tela.configure(cursor="size_nw_se"))
        self.tela.tag_bind(area, "<Leave>", lambda e: self.tela.configure(cursor=""))
        self.hover = None
        self._pintar()

    def _redondo(self, x0, y0, x1, y1, r) -> int:
        """Retângulo de cantos arredondados (o tkinter não tem um)."""
        r = min(r, (x1 - x0) / 2, (y1 - y0) / 2)
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1,
               x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.tela.create_polygon(pts, smooth=True, width=0)

    def _sobre(self, h) -> None:
        self.hover = h
        self.tela.configure(cursor="hand2" if h is not None else "")
        self._pintar()

    def _pintar(self) -> None:
        agora = datetime.now()
        acesos = core.acesos(agora)
        for i, camadas in enumerate(self.blocos):
            cores = core.camadas(i, i < acesos, self.cfg["estilo"])
            for item, cor in zip(camadas, cores if len(camadas) == len(cores) else cores[-1:]):
                self.tela.itemconfigure(item, fill=cor)
        for h, texto, risco in self.rotulos:
            if h == self.hover and h not in self.cfg["marcas"]:
                cor = tema.DESTAQUE
                if texto:
                    self.tela.itemconfigure(texto, font=self._fonte_forte)
            elif h in self.cfg["marcas"]:
                cor = tema.MARCA
            else:
                cor = tema.TEXTO
            if texto:
                if h != self.hover:
                    self.tela.itemconfigure(texto, font=self._fonte)
                self.tela.itemconfigure(texto, fill=cor)
            self.tela.itemconfigure(risco, fill=cor)

    def _atualizar(self) -> None:
        self._pintar()
        self.raiz.after(15_000, self._atualizar)

    def _clique(self, e, h: float) -> None:
        if self._duplo:  # soltar do segundo clique de um duplo: já desmarcou, não marca de novo
            self._duplo = False
            return
        if abs(e.x_root - self._x0) <= 3 and abs(e.y_root - self._y0) <= 3:  # arrastou a janela: não marca
            self._marcar(h, True)

    def _marcar(self, h: float, ligar: bool) -> None:
        self._duplo = not ligar
        marcas = set(self.cfg["marcas"]) | {h} if ligar else set(self.cfg["marcas"]) - {h}
        self.cfg["marcas"] = sorted(marcas)
        self._pintar()
        self._salvar()

    def limpar_marcas(self) -> None:
        self.cfg["marcas"] = []
        self._pintar()
        self._salvar()

    def definir_tamanho(self, escala: float) -> None:
        self.cfg["escala"] = escala
        self._desenhar()
        self._salvar()
        if self.menu.janela is not None:  # redesenha o menu com o tamanho atual marcado
            self.menu.abrir(self.menu.janela.winfo_x(), self.menu.janela.winfo_y())

    def definir_estilo(self, estilo: str) -> None:
        self.cfg["estilo"] = estilo
        self._desenhar()
        self._salvar()
        if self.menu.janela is not None:
            self.menu.abrir(self.menu.janela.winfo_x(), self.menu.janela.winfo_y())

    def alternar_frente(self) -> None:
        self.na_frente = not self.na_frente
        self.raiz.attributes("-topmost", self.na_frente)

    def _roda(self, e) -> None:
        nova = core.limitar_escala(self.cfg["escala"] + (tema.PASSO_RODA if e.delta > 0 else -tema.PASSO_RODA),
                                   self.raiz.winfo_screenwidth())
        if nova != self.cfg["escala"]:
            self.definir_tamanho(nova)

    def _pegar(self, e) -> None:
        self._dx, self._dy = e.x, e.y
        self._x0, self._y0 = e.x_root, e.y_root
        w, h = self.tela.winfo_width(), self.tela.winfo_height()
        no_canto = e.x >= w - tema.ALCA and e.y >= h - tema.ALCA
        self._puxando = (e.x_root, w, h, self.cfg["escala"]) if no_canto else None
        if no_canto:  # durante o puxão mostra só a peça de fora de cada bloco, para acompanhar o mouse
            for camadas in self.blocos:
                for item in camadas[:-1] if len(camadas) == 1 else camadas[:1] + camadas[2:]:
                    self.tela.itemconfigure(item, state="hidden")

    def _arrastar(self, e) -> None:
        if self._puxando is None:
            self.raiz.geometry(f"+{e.x_root - self._dx}+{e.y_root - self._dy}")
            return
        # junta os movimentos do mouse e aplica no máximo um por quadro: menos redesenho, menos piscada
        self._alvo = e.x_root
        if not self._quadro:
            self._quadro = self.raiz.after(16, self._esticar)

    def _esticar(self) -> None:
        self._quadro = None
        if self._puxando is None:
            return
        x0, largura, altura, escala = self._puxando  # a barra cresce na proporção da largura puxada
        nova = core.limitar_escala(escala * max(1, largura + self._alvo - x0) / largura, self.raiz.winfo_screenwidth())
        if nova == self.cfg["escala"]:
            return
        # durante o puxão só estica o que já está desenhado (rápido, sem piscar); redesenha ao soltar
        f = nova / self.cfg["escala"]
        self.cfg["escala"] = nova
        self.tela.scale("all", 0, 0, f, f)
        # muda a janela de uma vez (e não o canvas, que faria o Windows redesenhar duas vezes)
        g = nova / escala
        self.raiz.geometry(f"{round(largura * g)}x{round(altura * g)}")
        tam = max(6, round(tema.FONTE[1] * nova))
        for _, texto, _ in self.rotulos:
            if texto:
                self.tela.itemconfigure(texto, font=(tema.FONTE[0], tam))

    def _soltar(self, e) -> None:
        if self._puxando is not None:
            if self._quadro:
                self.raiz.after_cancel(self._quadro)
            self._alvo = e.x_root
            self._esticar()  # tamanho exato de onde o mouse soltou
            self._puxando = None
            self._desenhar()
        self._salvar()

    def _salvar(self) -> None:
        self.cfg["x"], self.cfg["y"] = self.raiz.winfo_x(), self.raiz.winfo_y()
        try:
            ARQUIVO.parent.mkdir(parents=True, exist_ok=True)
            ARQUIVO.write_text(json.dumps(self.cfg), encoding="utf-8")
        except OSError:
            pass  # sem gravar, o relógio continua funcionando

    def rodar(self) -> None:
        self.raiz.mainloop()


def main() -> None:
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(2)  # nítido em 125% e 150%
    except (AttributeError, OSError):
        pass
    Relogio().rodar()
