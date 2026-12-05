# e-clock Linear

Relógio linear de 24 horas para a área de trabalho do Windows. Gratuito e de código aberto.

*A 24 hour linear clock for the Windows desktop: one bar of 48 half hour blocks that lights up as the day goes by.*

Na Microsoft Store: https://apps.microsoft.com/detail/9NZQ5CH2GDPW

![e-clock no estilo Digital](docs/captura.png)

Uma barra de 48 blocos, um por meia hora, que acende conforme o dia passa. Azul de 0 h a 6 h, verde até 12 h,
amarelo até 18 h e vermelho até 24 h.

## Usar

- **Mover:** arraste com o botão esquerdo.
- **Marcar:** um clique num número ou num risco de meia hora deixa a hora em vermelho. Duplo clique desmarca.
- **Tamanho:** puxe o canto inferior direito, ou use Ctrl + roda do mouse. Vai de 20% a 140%, sem passar da largura da tela.
- **Menu:** botão direito em qualquer lugar do relógio: Tamanho, Estilo (Digital ou Analógico), Sempre na frente,
  Limpar marcações e Fechar. `Esc` também fecha.
- Tamanho, estilo, posição e marcações ficam salvos em `%AppData%\e-clock\config.json`.

Sem conta, sem anúncio e sem internet: o app não faz nenhum pedido de rede.

## Rodar a partir do código

Precisa de Python 3.12 no Windows. O app usa só a biblioteca padrão (tkinter).

```powershell
python run.py
```

Testes e lint:

```powershell
pip install -r requirements-dev.txt
ruff check .
python -m pytest -q
```

## Gerar o executável

```powershell
.\empacotar\gerar.ps1
```

Sai em `dist\e-clock\e-clock.exe` e num zip portátil. Com `-Msix` o script também monta um pacote MSIX (veja os
parâmetros no começo de `empacotar\gerar.ps1`).

## Onde fica cada coisa

| O quê | Onde |
|---|---|
| Cores, fonte e medidas | `eclock/tema.py` |
| Textos da interface | `eclock/textos.py` |
| Regra do relógio (testada) | `eclock/core.py` e `tests/` |
| Janela e menu | `eclock/app.py` e `eclock/menu.py` |
| Ícone e capturas | `loja/artes.py` |

## Licença

MIT. Veja `LICENSE`.
