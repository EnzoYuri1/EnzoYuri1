"""Gera assets/terminal.gif: terminal digitando + Motoko Kusanagi pontilhada.

Uso:  python gerar_gif.py [caminho_da_imagem_da_personagem.png]
Sem argumento, desenha uma silhueta procedural da Motoko.
Edite as constantes abaixo para trocar nome e textos.
"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageOps

# ---------- EDITE AQUI ----------
USUARIO = "EnzoYuri1"
LINHAS = [
    "Hi, I'm Enzo Yuri.",
    "Full Stack Developer Intern.",
    "Computer Science @ UNAMA.",
    "Backend: PHP/Laravel, Python/FastAPI",
    "Frontend: Vue, Angular, TypeScript",
    "Mobile: Flutter, React Native",
    "Exploring Machine Learning.",
]

# Linhas que começam com dois espaços são a continuação da linha anterior (sem prompt).
PROJETOS = [
    "ShopeGo [Mobile]",
    "  Marketplace app: auth, catalog, cart",
    "  React Native, TypeScript, Firebase",
    "EcoMonitor [Backend + Frontend]",
    "  Fire and deforestation monitoring",
    "  Python/FastAPI, Vue 3, Tailwind",
    "Café Aurora [Web]",
    "  Coffee shop landing page and menu",
    "  Nuxt 3, Tailwind CSS, TypeScript",
]
# --------------------------------

W, H = 1000, 480
BARRA = 38  # altura da barra de título da janela de projetos
BG = (33, 35, 39)
CIANO = (120, 245, 255)
TOM_ARTE = (97, 144, 147)
VERDE = (120, 255, 180)
BRANCO = (245, 247, 250)
AQUI = Path(__file__).parent
FONT = ImageFont.truetype(str(AQUI / "fonts" / "ShareTechMono-Regular.ttf"), 22)
FONT_B = FONT
FONT_G = ImageFont.truetype(str(AQUI / "fonts" / "Orbitron.ttf"), 40)
FONT_G.set_variation_by_name("Bold")
SAIDA = Path(__file__).parent / "assets" / "terminal.gif"

BAYER = [[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]


def silhueta(tam):
    """Silhueta procedural: cabelo curto, rosto, ombros, visor e portas no pescoço."""
    w, h = tam
    im = Image.new("L", tam, 0)
    d = ImageDraw.Draw(im)
    cx = w // 2
    # ombros / tronco
    d.polygon([(cx - 330, h), (cx - 290, h - 190), (cx - 150, h - 270), (cx + 150, h - 270),
               (cx + 290, h - 190), (cx + 330, h)], fill=110)
    # pescoço
    d.polygon([(cx - 55, h - 330), (cx + 55, h - 330), (cx + 75, h - 262), (cx - 75, h - 262)], fill=140)
    # cabelo (bob) atrás
    d.polygon([(cx - 190, 215), (cx - 120, 120), (cx, 90), (cx + 120, 120), (cx + 190, 215),
               (cx + 205, 400), (cx + 150, 440), (cx + 130, 330), (cx - 130, 330),
               (cx - 150, 440), (cx - 205, 400)], fill=18)
    # rosto
    d.ellipse([cx - 112, 170, cx + 112, 395], fill=150)
    d.polygon([(cx - 100, 330), (cx + 100, 330), (cx + 45, 400), (cx - 45, 400)], fill=180)
    # franja irregular
    d.polygon([(cx - 125, 205), (cx - 80, 185), (cx - 30, 215), (cx + 10, 180), (cx + 60, 218),
               (cx + 112, 190), (cx + 125, 215), (cx + 120, 150), (cx, 120), (cx - 120, 150)], fill=12)
    # olhos / visor
    d.polygon([(cx - 88, 268), (cx - 30, 258), (cx - 28, 280), (cx - 84, 286)], fill=0)
    d.polygon([(cx + 28, 258), (cx + 88, 268), (cx + 84, 286), (cx + 30, 280)], fill=0)
    d.line([(cx - 86, 276), (cx + 86, 276)], fill=25, width=3)
    # nariz e boca
    d.line([(cx, 290), (cx - 5, 325)], fill=140, width=3)
    d.line([(cx - 28, 355), (cx + 28, 355)], fill=120, width=3)
    # portas do pescoço e circuitos nos ombros
    for dx in (-22, 22):
        d.rectangle([cx + dx - 6, h - 318, cx + dx + 6, h - 296], fill=60)
    for i in range(6):
        y = h - 240 + i * 34
        d.line([(cx - 260 + i * 20, y), (cx - 150, y)], fill=170, width=2)
        d.line([(cx + 150, y), (cx + 260 - i * 20, y)], fill=170, width=2)
    return im.filter(ImageFilter.GaussianBlur(1.2))


def arte_pontilhada(tam, origem=None):
    """Aplica glow + dither de pontos tingido em ciano."""
    if origem:
        base = Image.open(origem).convert("L").resize(tam)
    else:
        base = silhueta(tam)
    mascara = base.point(lambda v: 255 if v > 10 else 0)
    glow = mascara.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.55))
    fora = ImageChops.multiply(glow, ImageChops.invert(mascara))
    lum = ImageChops.lighter(ImageChops.multiply(base, mascara), fora)
    w, h = tam
    px = lum.load()
    out = Image.new("RGBA", tam, (0, 0, 0, 0))
    po = out.load()
    for y in range(h):
        for x in range(w):
            v = px[x, y]
            if v > (BAYER[y % 4][x % 4] + 0.5) * 16:
                po[x, y] = CIANO + (255,) if v > 120 else (60, 160, 170, 255)
    return out


def filtro_pontilhado(rgb, largura, celula=2, lado="esq", gama=1.7, inverter=False):
    """Mesmo filtro do original: preto e branco contrastado, dither Bayer em azul-petróleo
    e halo suave ao redor das áreas claras. Cada ponto ocupa `celula` pixels."""
    w = largura // celula
    h = int(rgb.height * w / rgb.width)
    g = ImageOps.autocontrast(rgb.convert("L").resize((w, h), Image.LANCZOS), cutoff=6)
    if inverter:
        g = ImageOps.invert(g)
    g = g.point(lambda v: int(255 * (v / 255) ** gama))
    halo = g.filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * 0.4))
    lum = ImageChops.lighter(g, halo)
    # esmaece as bordas (esquerda mais forte) para o quadro não parecer recortado
    fade = Image.new("L", (w, h))
    fp = fade.load()
    for y in range(h):
        for x in range(w):
            if lado == "borda":
                v = min(x / (w * 0.22), (w - 1 - x) / (w * 0.22), y / (h * 0.18), (h - 1 - y) / (h * 0.25))
                fp[x, y] = int(255 * max(0.0, min(1.0, v)))
            elif lado == "baixo":
                fp[x, y] = int(255 * min(1.0, (h - 1 - y) / (h * 0.6)))
            else:
                xx = x if lado == "esq" else (w - 1 - x)
                fp[x, y] = int(255 * min(1.0, xx / (w * 0.35)))
    lum = ImageChops.multiply(lum, fade)
    px = lum.load()
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    po = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] > (BAYER[y % 4][x % 4] + 0.5) * 16:
                po[x, y] = TOM_ARTE + (255,)
    return out.resize((w * celula, h * celula), Image.NEAREST)


def quadros_gif(caminho, corte=(130, 0, 390, 273), largura=458, lado="esq", gama=1.7, inverter=False):
    im = Image.open(caminho)
    out = []
    for i in range(im.n_frames):
        im.seek(i)
        fr = im.convert("RGBA")
        base = Image.new("RGBA", fr.size, (0, 0, 0, 255))
        base.alpha_composite(fr)
        out.append(filtro_pontilhado(base.convert("RGB").crop(corte), largura, lado=lado, gama=gama, inverter=inverter))
    return out


CORES_BOLINHAS = [(47, 122, 128), (79, 176, 182), (120, 245, 255)]  # teal escuro, teal médio, ciano


def bolinhas(d, x=16, y=13, indices=None):
    """Três bolinhas de janela de terminal (desenhadas depois do filtro CRT)."""
    for k, c in enumerate(CORES_BOLINHAS):
        d.ellipse([x + k * 22, y, x + 12 + k * 22, y + 12], fill=c if indices is None else indices[k])


def quantiza(im, janela=False):
    """Reduz as cores do quadro; com janela=True reserva 3 posições para as bolinhas."""
    if not janela:
        return im.quantize(colors=48, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    q = im.quantize(colors=45, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = q.getpalette()[:45 * 3]
    pal += [v for c in CORES_BOLINHAS for v in c]
    q.putpalette(pal + [0] * (768 - len(pal)))
    bolinhas(ImageDraw.Draw(q), indices=[45, 46, 47])
    return q


def crt(im, txt, janela=False):
    """Efeito de monitor antigo: bloom no texto, leve desfoque e linhas de varredura."""
    suave = txt.filter(ImageFilter.GaussianBlur(0.7))
    bloom_fino = txt.filter(ImageFilter.GaussianBlur(2.0)).point(lambda v: int(v * 0.9))
    bloom_largo = txt.filter(ImageFilter.GaussianBlur(5.0)).point(lambda v: int(v * 0.6))
    luz = ImageChops.add(ImageChops.add(suave, bloom_fino), bloom_largo)
    im = ImageChops.screen(im, luz)
    # linhas de varredura: escurece 1 em cada 2 linhas
    scan = Image.new("L", im.size, 255)
    ds = ImageDraw.Draw(scan)
    for y in range(1, im.height, 2):
        ds.line([(0, y), (im.width, y)], fill=212)
    im = ImageChops.multiply(im, Image.merge("RGB", (scan, scan, scan)))
    if janela:  # bolinhas depois do filtro, para manter as cores nítidas
        bolinhas(ImageDraw.Draw(im))
    return im


def quadro(arte, titulo, linhas_prontas, parcial, cursor):
    im = Image.new("RGB", (W, H), BG)
    im.paste(arte, (W - arte.width, 0), arte)
    txt = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(txt)
    d.text((10, 40), "> " + USUARIO, font=FONT_B, fill=CIANO)
    d.text((10, 68), titulo, font=FONT_G, fill=VERDE)
    y = 137
    x0 = 40 + d.textlength(USUARIO + " ", font=FONT_B)
    todas = list(linhas_prontas) + ([parcial] if parcial is not None else [])
    for t in todas:
        if t.startswith("  "):
            cont = True
            t = t.strip()
        else:
            cont = False
            d.text((10, y), "> ", font=FONT_B, fill=VERDE)
            d.text((40, y), USUARIO, font=FONT_B, fill=CIANO)
        cor = (190, 205, 210) if cont else BRANCO
        d.text((x0, y), t, font=FONT, fill=cor)
        if t is parcial or (parcial is not None and t == parcial.strip() and todas[-1] is parcial):
            pass
        y += 36
    # cursor piscando na última linha
    if parcial is not None and cursor:
        ultimo = parcial.strip()
        yc = 105 + 36 * (len(todas) - 1)
        xc = x0 + d.textlength(ultimo, font=FONT)
        d.rectangle([xc + 2, yc + 3, xc + 12, yc + 25], fill=BRANCO)
    return crt(im, txt)


def gerar(saida, titulo, linhas, arte_lista):
    quadros, durs = [], []
    prontas = []
    k = 0
    def add(parcial, cursor, dur):
        nonlocal k
        q = quadro(arte_lista[k % len(arte_lista)], titulo, prontas, parcial, cursor)
        quadros.append(quantiza(q))
        durs.append(dur); k += 1
    for linha in linhas:
        for n in range(0, len(linha) + 1, 4):
            add(linha[:n], True, 70)
        prontas.append(linha)
        add(None, False, 300)
    for i in range(len(arte_lista)):
        add(None, i % 2 == 0, 80)
    saida.parent.mkdir(exist_ok=True)
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=durs,
                    loop=0, optimize=True)
    print(f"{saida.name} | {len(quadros)} quadros | {saida.stat().st_size/1024:.0f} KB")


# ---------- GIF de projetos (formato janela de terminal) ----------
FONT_P = ImageFont.truetype(str(AQUI / "fonts" / "ShareTechMono-Regular.ttf"), 21)
CINZA = (170, 190, 196)
CLARO = (150, 215, 215)


def barra_titulo(d, largura, nome):
    """Barra de título da janela: nome centralizado e linha separadora."""
    d.text((largura // 2, 8), nome, font=FONT_P, fill=CINZA, anchor="mt")
    d.line([(0, BARRA), (largura, BARRA)], fill=(70, 85, 90), width=1)

WP, HP = 1000, 600
PASSO = 29

PROJ_LINHAS = [
    [("EnzoYuri1@github", CIANO), (":~$ ", VERDE), ("ls projects/", BRANCO)],
    [],
    [("01  ", VERDE), ("ShopeGo", BRANCO), ("  [Mobile]", CIANO)],
    [("    Marketplace app: auth, catalog, cart", CINZA)],
    [("    React Native, TypeScript, Firebase", CLARO)],
    [],
    [("02  ", VERDE), ("EcoMonitor", BRANCO), ("  [Backend + Frontend]", CIANO)],
    [("    Fire and deforestation monitoring", CINZA)],
    [("    Python/FastAPI, Vue 3, Tailwind", CLARO)],
    [],
    [("03  ", VERDE), ("Café Aurora", BRANCO), ("  [Web]", CIANO)],
    [("    Coffee shop landing page and menu", CINZA)],
    [("    Nuxt 3, Tailwind CSS, TypeScript", CLARO)],
    [],
    [("04  ", VERDE), ("NexBank", BRANCO), ("  [Mobile]", CIANO)],
    [("    Bank simulation: transfers, live USD/EUR quotes", CINZA)],
    [("    Flutter, Dart, SQLite", CLARO)],
    [],
    [("05  ", VERDE), ("TaskFlow-API", BRANCO), ("  [Backend]", CIANO)],
    [("    RESTful API with Laravel 11 and Domain-Driven Design", CINZA)],
    [("    PHP, Laravel 11, Sanctum, UUID", CLARO)],
]


def quadro_proj(arte, prontas, parcial, cursor):
    im = Image.new("RGB", (WP, HP), BG)
    im.paste(arte, ((340 - arte.width) // 2, 38 + (HP - 38 - arte.height) // 2), arte)
    txt = Image.new("RGB", (WP, HP), (0, 0, 0))
    d = ImageDraw.Draw(txt)
    barra_titulo(d, WP, "projects.sh")
    x0, y = 340, 58
    todas = list(prontas) + ([parcial] if parcial is not None else [])
    for linha in todas:
        x = x0
        for texto, cor in linha:
            d.text((x, y), texto, font=FONT_P, fill=cor)
            x += d.textlength(texto, font=FONT_P)
        if linha is parcial and cursor:
            d.rectangle([x + 2, y + 3, x + 12, y + 24], fill=BRANCO)
        y += PASSO if linha else 12
    out = crt(im, txt, janela=True)
    return out


def recorta(linha, n):
    """Primeiros n caracteres de uma linha em segmentos."""
    res, resto = [], n
    for texto, cor in linha:
        if resto <= 0:
            break
        res.append((texto[:resto], cor))
        resto -= len(texto)
    return res


def gerar_proj(saida, arte_lista):
    quadros, durs, prontas, k = [], [], [], 0
    def add(parcial, cursor, dur):
        nonlocal k
        q = quadro_proj(arte_lista[k % len(arte_lista)], prontas, parcial, cursor)
        quadros.append(quantiza(q, janela=True))
        durs.append(dur); k += 1
    # texto fixo (sem digitação); só a arte anima
    prontas = list(PROJ_LINHAS[:-1])
    ultima = PROJ_LINHAS[-1]
    for i in range(len(arte_lista)):
        add(ultima, (i // 4) % 2 == 0, 90)   # cursor pisca no fim do texto
    saida.parent.mkdir(exist_ok=True)
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=durs,
                    loop=0, optimize=True)
    print(f"{saida.name} | {len(quadros)} quadros | {saida.stat().st_size/1024:.0f} KB")


# ---------- GIF "sobre mim" (formato editor vim, banner no topo) ----------
WA, HA = 1000, 410
BANNER_H = 0
LARGURA_LINHA = 74
DESTAQUE = CIANO
AZUL_TIL = (80, 120, 160)
SOBRE = [
    ("# About me", VERDE),
    None,
    "I'm a [[Computer Science]] student at [[UNAMA]], graduating in 2028. I have hands-on experience building and maintaining internal systems end-to-end, from the database and backend logic to the interfaces on top of it.",
    None,
    "I'm currently a [[Full Stack Developer Intern]] at [[Mônaco Diesel]], and I also have experience in data analysis at Soluções Técnicas Ambientais and in IT support at Rillsoft Sistemas.",
    None,
    "Right now, I'm exploring [[Machine Learning]] for data analysis and automation.",
]


def monta_linhas(paragrafo):
    """Converte 'texto [[destaque]] texto' em linhas (listas de segmentos) já quebradas."""
    chars, dest, k = [], False, 0
    while k < len(paragrafo):
        if paragrafo.startswith("[[", k):
            dest = True; k += 2; continue
        if paragrafo.startswith("]]", k):
            dest = False; k += 2; continue
        chars.append((paragrafo[k], DESTAQUE if dest else BRANCO)); k += 1
    palavras, atual = [], []
    for ch in chars:
        if ch[0] == " ":
            palavras.append(atual); atual = []
        else:
            atual.append(ch)
    palavras.append(atual)
    linhas, cur = [], []
    for pal in palavras:
        if cur and len(cur) + 1 + len(pal) > LARGURA_LINHA:
            linhas.append(cur); cur = []
        if cur:
            cur.append((" ", BRANCO))
        cur += pal
    if cur:
        linhas.append(cur)
    out = []
    for lin in linhas:
        segs = []
        for ch, cor in lin:
            if segs and segs[-1][1] == cor:
                segs[-1] = (segs[-1][0] + ch, cor)
            else:
                segs.append((ch, cor))
        out.append(segs)
    return out


def linhas_sobre():
    """Lista de (numero_ou_None, segmentos)."""
    rows, num = [], 1
    for item in SOBRE:
        if item is None:
            rows.append((num, []))
        elif isinstance(item, tuple):
            rows.append((num, [item]))
        else:
            for j, seg in enumerate(monta_linhas(item)):
                rows.append((num if j == 0 else None, seg))
        num += 1
    return rows


def quadro_sobre(arte, rows, nchars, cursor):
    im = Image.new("RGB", (WA, HA), BG)
    im.paste(arte, (70, 14), arte)
    txt = Image.new("RGB", (WA, HA), (0, 0, 0))
    d = ImageDraw.Draw(txt)
    y0, x0 = BANNER_H + 52, 70
    restante, y, ultimo = nchars, y0, None
    for num, segs in rows:
        total = sum(len(t) for t, _ in segs)
        if restante < 0:
            break
        if num is not None:
            d.text((14, y), f"{num:>3}", font=FONT_P, fill=AZUL_TIL)
        x = x0
        mostrar = min(total, restante)
        for t, cor in recorta(segs, mostrar):
            d.text((x, y), t, font=FONT_P, fill=cor)
            x += d.textlength(t, font=FONT_P)
        ultimo = (x, y)
        restante -= total
        if restante < 0:
            break
        restante -= 0
        y += PASSO
        if restante == 0 and mostrar == total and total == 0:
            pass
    # linhas vazias do editor
    while y < HA - 48:
        y += PASSO
        if y < HA - 48:
            d.text((14, y), "  ~", font=FONT_P, fill=AZUL_TIL)
    if cursor and ultimo:
        xc, yc = ultimo
        d.rectangle([xc + 2, yc + 3, xc + 12, yc + 25], fill=BRANCO)
    return crt(im, txt)


def gerar_sobre(saida, arte_lista):
    rows = linhas_sobre()
    # cada linha consome total+1 passo para avançar; usamos contagem contínua de caracteres
    total = sum(sum(len(t) for t, _ in segs) for _, segs in rows)
    quadros, durs, k = [], [], 0
    def add(n, cursor, dur):
        nonlocal k
        q = quadro_sobre(arte_lista[k % len(arte_lista)], rows, n, cursor)
        quadros.append(quantiza(q))
        durs.append(dur); k += 1
    # texto fixo (sem digitação); só a imagem anima
    for i in range(len(arte_lista)):
        add(total, i % 2 == 0, 550)
    saida.parent.mkdir(exist_ok=True)
    quadros[0].save(saida, save_all=True, append_images=quadros[1:], duration=durs,
                    loop=0, optimize=True)
    print(f"{saida.name} | {len(quadros)} quadros | {saida.stat().st_size/1024:.0f} KB")


def main():
    pasta = AQUI / "assets"
    mao = quadros_gif(AQUI / "mao-digitando.gif", corte=(284, 0, 674, 390), largura=480)
    motoko = quadros_gif(AQUI / "motoko.gif", largura=300, lado="dir")
    gerar(pasta / "terminal.gif", "WELCOME", LINHAS, mao)
    vazio = [Image.new("RGBA", (1, 1), (0, 0, 0, 0))] * 2  # sem imagem: só o cursor pisca
    gerar_sobre(pasta / "sobre.gif", vazio)
    gerar_proj(pasta / "projetos.gif", motoko)


if __name__ == "__main__":
    main()
