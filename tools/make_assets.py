#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (1100x640) com PIL.
Mural azul-vidro: cartões por urgência com barras de confirmação.
Números reais da demo do agente."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from PIL import Image, ImageDraw, ImageFont
from canais_avisos import core
RAIZ = os.path.join(os.path.dirname(__file__), ".."); L, A = 1100, 640
COR = {"critica": (251, 113, 133), "alta": (251, 191, 36),
       "media": (56, 189, 248), "baixa": (52, 211, 153)}

def fonte(t, b=False):
    nome = "DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"
    for pasta in ("/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"):
        if os.path.exists(pasta + nome):
            return ImageFont.truetype(pasta + nome, t)
    return ImageFont.load_default()

def cena(pulso):
    d = core.demo(); img = Image.new("RGB", (L, A), (4, 18, 31))
    dr = ImageDraw.Draw(img, "RGBA")
    dr.ellipse([-240, -280, 520, 240], fill=(12, 74, 110, 130))
    dr.ellipse([760, -240, 1280, 220], fill=(8, 47, 73, 110))
    dr.text((40, 30), "ARA 245 · Canais de Avisos", font=fonte(32, True),
            fill=(224, 242, 254))
    dr.text((42, 72), "mural por urgência · confirmações de leitura — 127.0.0.1:2450",
            font=fonte(17), fill=(125, 211, 252))
    # painel saúde
    dr.rounded_rectangle([40, 112, 330, 604], 24, fill=(125, 211, 252, 22),
                         outline=(125, 211, 252, 80))
    dr.text((66, 134), "SAÚDE DO MURAL", font=fonte(15, True),
            fill=(125, 211, 252))
    dr.text((62, 158), str(d["saude"]), font=fonte(96, True),
            fill=(56, 189, 248))
    dr.text((66, 268), f"{d['taxa_confirmacao_geral']}% confirmaram · "
            f"{d['ativos']} ativos", font=fonte(17), fill=(219, 234, 254))
    y = 316
    for c in d["canais"]:
        dr.text((66, y), c["nome"][:24], font=fonte(16),
                fill=(224, 242, 254))
        dr.rounded_rectangle([66, y + 24, 304, y + 38], 7, fill=(15, 44, 71))
        dr.rounded_rectangle([66, y + 24, 66 + int(238 * c["taxa_confirmacao"] / 100),
                              y + 38], 7, fill=(56, 189, 248))
        dr.text((66, y + 42), f"{c['taxa_confirmacao']}%", font=fonte(15, True),
                fill=(125, 211, 252)); y += 82
    # cartões do mural
    x0, y0 = 356, 112
    for i, a in enumerate(d["mural"][:4]):
        x = x0 + (i % 2) * 362; y = y0 + (i // 2) * 252
        cor = COR[a["urgencia"]]
        dr.rounded_rectangle([x, y, x + 344, y + 234], 22,
                             fill=(255, 255, 255, 16),
                             outline=(255, 255, 255, 45))
        dr.rounded_rectangle([x, y, x + 344, y + 8], 4, fill=cor)
        dr.rounded_rectangle([x + 18, y + 22, x + 108, y + 50], 14, fill=cor)
        dr.text((x + 30, y + 27), a["rotulo_urgencia"], font=fonte(15, True),
                fill=(4, 18, 31))
        dr.text((x + 120, y + 27), a["canal"][:18], font=fonte(15),
                fill=(186, 230, 253))
        titulo = a["titulo"]
        dr.text((x + 18, y + 66), titulo[:30], font=fonte(19, True),
                fill=(255, 255, 255))
        if len(titulo) > 30:
            dr.text((x + 18, y + 92), titulo[30:60], font=fonte(19, True),
                    fill=(255, 255, 255))
        dr.rounded_rectangle([x + 18, y + 140, x + 326, y + 156], 8,
                             fill=(15, 44, 71))
        largura = int(308 * a["taxa_confirmacao"] / 100)
        dr.rounded_rectangle([x + 18, y + 140, x + 18 + largura, y + 156], 8,
                             fill=cor)
        r = 4 + pulso if a["urgencia"] == "critica" else 0
        if r:
            dr.ellipse([x + 312 - r, y + 36 - r, x + 312 + r, y + 36 + r],
                       fill=(251, 113, 133))
        dr.text((x + 18, y + 168),
                f"{a['taxa_confirmacao']}% · faltam {a['pendentes']}",
                font=fonte(18, True), fill=(255, 255, 255))
        dr.text((x + 18, y + 196), f"expira em {a['dias_restantes']}d · "
                f"clareza {a['clareza']}", font=fonte(15),
                fill=(147, 197, 253))
    return img

def main():
    os.makedirs(os.path.join(RAIZ, "assets"), exist_ok=True)
    cena(2).save(os.path.join(RAIZ, "assets", "print.png"))
    quadros = [cena(i % 4) for i in range(12)]
    quadros[0].save(os.path.join(RAIZ, "assets", "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=140, loop=0)
    print("print.png e demo.gif gerados (1100x640, 12 quadros)")

if __name__ == "__main__":
    main()
