"""Cores, fontes e medidas do relógio (um lugar só)."""

FUNDO = "#000000"
TEXTO = "#ffffff"
FONTE = ("Bahnschrift Condensed", 26)  # números altos e estreitos da referência

# (hora inicial, cor acesa)
FAIXAS = [
    (0, "#00c8f8"),   # madrugada
    (6, "#00e070"),   # manhã
    (12, "#ffc83c"),  # tarde
    (18, "#ff1a40"),  # noite
]

# Bloco que ainda não chegou
APAGADO_DIGITAL = "#3a383a"  # padrão: cinza, segmento desligado
APAGADO_ANALOGICO = 0.12     # analógico: a lâmpada colorida apagada, nesse brilho sobre o fundo

ESTILOS = ("digital", "analogico")  # o primeiro é o padrão

# Estilo analógico, luz acesa: centro mais claro e quente, canto saturado, um brilho vazando para fora
CAMADAS_LUZ = 10
RECUO_LUZ = 0.035    # cada camada entra esta fração da largura do bloco
BRILHO_CENTRO = 0.25 # quanto o centro puxa para o branco
HALO = 2             # pixels de brilho em volta (na escala 100%)
SOMBRA_CANTO = 0.18  # canto um pouco mais escuro que a cor pura, como o difusor de um LED
FORCA_HALO = 0.16    # brilho do halo sobre o fundo

SEGMENTOS_POR_HORA = 2
LARGURA_SEGMENTO = 26
VAO = 6
ALTURA_BARRA = 64
MARGEM = 20
MARGEM_LADO = 40  # esquerda e direita: o 0 e o 24 não encostam na borda
RAIO = 5          # canto arredondado dos blocos
ALTURA_ESCALA = 84

# Riscos da régua: brancos, grossos e com ponta redonda; meia hora com metade da altura
RISCO_PESO = 3
RISCO_HORA = 22
RISCO_MEIA = 11
RISCO_VAO = 12  # espaço entre o pé do risco e os blocos

MARCA = "#ff2a3a"           # hora marcada pela pessoa
TAMANHOS = [0.2, 0.4, 0.6, 0.8, 1.0, 1.2, 1.4]  # atalhos do menu
ESCALA_MIN, ESCALA_MAX = 0.2, 1.4
PASSO_RODA = 0.05  # Ctrl + roda gira como um botão de volume
ALCA = 18          # canto de redimensionar, em pixels
ALCA_COR = "#5a5a5a"
DESTAQUE = "#ff8a95"         # hora sob o mouse: prévia da marca

# Menu do botão direito
MENU_FUNDO = "#16161a"
MENU_BORDA = "#2c2a2e"
MENU_HOVER = "#2a2830"
MENU_SUAVE = "#8a8a8a"       # rótulo de seção e item desligado
MENU_FONTE = ("Bahnschrift", 11)
