#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460): cartaz de campanha com termômetro de meta e caixa de doações.
O GIF anima as barras crescendo e o carimbo/motivo descendo."""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 820, 460
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
BG = (214, 196, 160)
PAPEL = (253, 250, 240)
TINTA = (70, 44, 26)
SUAVE = (146, 116, 84)
LINHA = (238, 224, 196)
TITULO = 'ARA 563 · Cartaz da campanha'
SUB = 'projetos, doadores recorrentes e horas voluntárias'
ROWS = [('horta comunitária', '82%', 0.82, (46, 125, 91)), ('biblioteca do bairro', '45%', 0.45, (62, 96, 150)), ('mutirão de moradia', '100%', 1.0, (176, 125, 43)), ('horas voluntárias', '46 h', 0.7, (150, 60, 90))]  # (rotulo, valor, fracao 0..1, cor)
MOTIVO = 'caixa'
RODAPE = '127.0.0.1:5630 · dados fictícios da demo'


def fonte(tam, bold=False, sans=False):
    try:
        return ImageFont.truetype((SANS_B if bold else SANS) if sans else (SERIF_B if bold else SERIF), tam)
    except OSError:
        return ImageFont.load_default()


def motivo(d, cx, cy, s, cor):
    if MOTIVO == "pata":
        d.ellipse([cx - s, cy - s * 0.55, cx + s, cy + s * 0.75], fill=cor)
        for dx, dy, r in [(-1.15, -0.95, 0.42), (-0.42, -1.25, 0.46), (0.42, -1.25, 0.46), (1.15, -0.95, 0.42)]:
            d.ellipse([cx + dx * s - r * s, cy + dy * s - r * s, cx + dx * s + r * s, cy + dy * s + r * s], fill=cor)
    elif MOTIVO == "chave":
        d.ellipse([cx - s, cy - s, cx + s, cy + s], outline=cor, width=9)
        d.line([cx + s * 0.7, cy + s * 0.7, cx + s * 2.5, cy + s * 2.5], fill=cor, width=10)
        d.line([cx + s * 1.9, cy + s * 1.9, cx + s * 2.6, cy + s * 1.5], fill=cor, width=9)
        d.line([cx + s * 2.4, cy + s * 2.4, cx + s * 3.1, cy + s * 2.0], fill=cor, width=9)
    elif MOTIVO == "interfone":
        d.rounded_rectangle([cx - s, cy - s * 1.5, cx + s, cy + s * 1.5], 10, fill=(52, 58, 64), outline=cor, width=3)
        d.ellipse([cx - s * 0.55, cy - s * 1.25, cx + s * 0.55, cy - s * 0.35], fill=(20, 22, 24))
        for i in range(3):
            for j in range(2):
                x = cx - s * 0.55 + j * s * 0.75
                y = cy - s * 0.05 + i * s * 0.5
                d.rounded_rectangle([x, y, x + s * 0.4, y + s * 0.32], 4, fill=(210, 215, 220))
    elif MOTIVO == "sino":
        d.pieslice([cx - s, cy - s * 1.2, cx + s, cy + s * 0.9], 180, 360, fill=cor)
        d.rectangle([cx - s, cy - s * 0.15, cx + s, cy + s * 0.35], fill=cor)
        d.rectangle([cx - s * 1.18, cy + s * 0.35, cx + s * 1.18, cy + s * 0.58], fill=cor)
        d.ellipse([cx - s * 0.28, cy + s * 0.62, cx + s * 0.28, cy + s * 1.18], fill=cor)
        d.ellipse([cx - s * 0.22, cy - s * 1.5, cx + s * 0.22, cy - s * 1.06], outline=cor, width=6)
    elif MOTIVO == "caixa":
        d.polygon([(cx - s * 1.5, cy - s * 0.5), (cx + s * 1.5, cy - s * 0.5),
                   (cx + s * 1.25, cy + s * 1.3), (cx - s * 1.25, cy + s * 1.3)], fill=(196, 154, 102), outline=cor, width=3)
        d.polygon([(cx - s * 1.5, cy - s * 0.5), (cx - s * 2.0, cy - s * 1.2),
                   (cx - s * 0.3, cy - s * 1.2), (cx - s * 0.1, cy - s * 0.5)], fill=(214, 176, 128), outline=cor, width=3)
        d.polygon([(cx + s * 1.5, cy - s * 0.5), (cx + s * 2.0, cy - s * 1.2),
                   (cx + s * 0.3, cy - s * 1.2), (cx + s * 0.1, cy - s * 0.5)], fill=(214, 176, 128), outline=cor, width=3)
        d.rounded_rectangle([cx - s * 0.85, cy + s * 0.05, cx + s * 0.85, cy + s * 0.32], 6, fill=(90, 62, 34))
        d.ellipse([cx - s * 0.42, cy - s * 1.75, cx + s * 0.42, cy - s * 0.95], fill=(240, 200, 90), outline=(180, 140, 40), width=3)
        d.text((cx, cy - s * 1.35), "R$", font=fonte(20, True, True), fill=(120, 88, 20), anchor="mm")


def cena(t):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    pass
    d.rounded_rectangle([46, 30, 774, 430], 14, fill=PAPEL, outline=LINHA, width=3)
    d.text((76, 58), TITULO, font=fonte(27, True), fill=TINTA)
    d.text((76, 96), SUB, font=fonte(15), fill=SUAVE)
    y = 140
    for rotulo, valor, frac, cor in ROWS:
        d.text((76, y), rotulo, font=fonte(16), fill=TINTA)
        d.rounded_rectangle([330, y + 2, 650, y + 20], 5, fill=(0, 0, 0))
        # trilho claro por cima do preto (sem alpha): redesenha com cor de linha
        d.rounded_rectangle([330, y + 2, 650, y + 20], 5, fill=LINHA)
        larg = max(6, int(320 * min(1.0, frac) * t))
        d.rounded_rectangle([330, y + 2, 330 + larg, y + 20], 5, fill=cor)
        d.text((662, y), valor, font=fonte(15, True, True), fill=TINTA)
        y += 46
    # motivo desce com t
    my = 78 + int(46 * t)
    motivo(d, 706, my, 26, (140, 96, 52))
    d.text((76, 402), RODAPE, font=fonte(13), fill=SUAVE)
    return img


def main():
    os.makedirs(os.path.join(ROOT, "assets"), exist_ok=True)
    cena(1.0).save(os.path.join(ROOT, "assets", "print.png"))
    frames = [cena(i / 11) for i in range(12)]
    frames[0].save(os.path.join(ROOT, "assets", "demo.gif"), save_all=True,
                   append_images=frames[1:] + [frames[-1]] * 6, duration=110, loop=0)
    print("assets/print.png e assets/demo.gif gerados")


if __name__ == "__main__":
    main()
