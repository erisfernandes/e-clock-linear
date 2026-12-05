"""Menu do botão direito no mesmo visual do relógio (fundo escuro, cores das faixas)."""

import tkinter as tk

from eclock import tema, textos


class Menu:
    def __init__(self, relogio) -> None:
        self.r = relogio
        self.janela = None

    def abrir(self, x: int, y: int) -> None:
        self.fechar()
        j = self.janela = tk.Toplevel(self.r.raiz, bg=tema.MENU_BORDA, padx=1, pady=1)
        j.overrideredirect(True)
        j.attributes("-topmost", True)
        corpo = tk.Frame(j, bg=tema.MENU_FUNDO, padx=6, pady=6)
        corpo.pack()

        tk.Label(corpo, text=textos.TAMANHO, bg=tema.MENU_FUNDO, fg=tema.MENU_SUAVE, font=tema.MENU_FONTE,
                 anchor="w").pack(fill="x", padx=8, pady=(2, 4))
        linha = tk.Frame(corpo, bg=tema.MENU_FUNDO)
        linha.pack(fill="x", padx=4, pady=(0, 6))
        for t in tema.TAMANHOS:
            atual = abs(t - self.r.cfg["escala"]) < 0.01
            self._botao(linha, f"{round(t * 100)}", lambda t=t: self.r.definir_tamanho(t),
                        cor=tema.FAIXAS[0][1] if atual else tema.TEXTO, lado="left", fechar=False)

        tk.Label(corpo, text=textos.ESTILO, bg=tema.MENU_FUNDO, fg=tema.MENU_SUAVE, font=tema.MENU_FONTE,
                 anchor="w").pack(fill="x", padx=8, pady=(2, 4))
        linha = tk.Frame(corpo, bg=tema.MENU_FUNDO)
        linha.pack(fill="x", padx=4, pady=(0, 6))
        for e in tema.ESTILOS:
            self._botao(linha, textos.ESTILOS[e], lambda e=e: self.r.definir_estilo(e),
                        cor=tema.FAIXAS[0][1] if e == self.r.cfg["estilo"] else tema.TEXTO, lado="left", fechar=False)

        self._separador(corpo)
        marca = "✓  " if self.r.na_frente else "    "
        self._botao(corpo, marca + textos.SEMPRE_NA_FRENTE, self.r.alternar_frente)
        self._botao(corpo, "    " + textos.LIMPAR_MARCAS, self.r.limpar_marcas,
                    cor=tema.TEXTO if self.r.cfg["marcas"] else tema.MENU_SUAVE)
        self._separador(corpo)
        self._botao(corpo, "    " + textos.FECHAR, self.r.raiz.destroy, cor=tema.MARCA)

        j.update_idletasks()
        # não deixa o menu sair da tela
        x = min(x, j.winfo_screenwidth() - j.winfo_width())
        y = min(y, j.winfo_screenheight() - j.winfo_height())
        j.geometry(f"+{x}+{y}")
        j.bind("<Escape>", lambda e: self.fechar())
        j.bind("<FocusOut>", lambda e: self.fechar())
        j.focus_force()

    def fechar(self) -> None:
        if self.janela is not None:
            self.janela.destroy()
            self.janela = None

    def _botao(self, pai, texto, acao, cor=tema.TEXTO, lado=None, fechar=True) -> None:
        b = tk.Label(pai, text=texto, bg=tema.MENU_FUNDO, fg=cor, font=tema.MENU_FONTE, anchor="w",
                     padx=8, pady=5, cursor="hand2")
        b.pack(side=lado, fill=None if lado else "x")
        b.bind("<Enter>", lambda e: b.configure(bg=tema.MENU_HOVER))
        b.bind("<Leave>", lambda e: b.configure(bg=tema.MENU_FUNDO))

        def clicar(e) -> None:
            if fechar:
                self.fechar()
            acao()
        b.bind("<ButtonRelease-1>", clicar)

    def _separador(self, pai) -> None:
        tk.Frame(pai, bg=tema.MENU_BORDA, height=1).pack(fill="x", padx=4, pady=4)
