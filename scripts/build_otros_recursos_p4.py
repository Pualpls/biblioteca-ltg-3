#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_otros_recursos_p4.py
--------------------------
Genera las 13 láminas proyectables de apoyo docente («Otros Recursos») del Proyecto 4
a partir de todos los materiales de demostración/pintarrón mencionados en la planeación
que no son fichas imprimibles de los alumnos. Exporta en WebP 1920x1080 súper nítido
para la pantalla táctil Computerland y actualiza data/proyectos.json.
"""

import json
import os
import textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

REPO_ROOT = Path(r"a:\Antigravity\biblioteca-ltg-3")
OUT_DIR = REPO_ROOT / "otros-recursos" / "proyecto-4"
OUT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 1920, 1080


def font(size, bold=False):
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def new_slide(badge_text, title_text, subtitle_text, accent=(37, 99, 235)):
    im = Image.new("RGB", (W, H), (248, 250, 252))
    draw = ImageDraw.Draw(im)

    # Barra superior limpia
    draw.rectangle([0, 0, W, 152], fill=(15, 23, 42))
    draw.rectangle([0, 144, W, 152], fill=accent)

    # Badge de sesión
    f_badge = font(26, bold=True)
    bw = draw.textbbox((0, 0), badge_text, font=f_badge)[2] + 36
    draw.rounded_rectangle([54, 24, 54 + bw, 68], radius=20, fill=accent)
    draw.text((72, 30), badge_text, font=f_badge, fill=(255, 255, 255))

    # Título principal
    draw.text((54, 78), title_text, font=font(46, bold=True), fill=(255, 255, 255))

    # Subtítulo a la derecha arriba
    if subtitle_text:
        f_sub = font(26, bold=False)
        sw = draw.textbbox((0, 0), subtitle_text, font=f_sub)[2]
        draw.text((W - 54 - sw, 32), subtitle_text, font=f_sub, fill=(203, 213, 225))

    # Pie discreto
    draw.text((54, H - 44), "3° \"A\" · Proyecto 4 · Recurso proyectable de aula (puedes rayar o resaltar encima con el lápiz)", font=font(21), fill=(100, 116, 139))
    return im, draw


def draw_wrapped(draw, text, x, y, max_chars, fnt, fill=(15, 23, 42), line_h=52):
    cy = y
    for line in textwrap.wrap(text, width=max_chars):
        draw.text((x, cy), line, font=fnt, fill=fill)
        cy += line_h
    return cy


def save_slide(im, filename):
    path = OUT_DIR / filename
    im.save(path, format="WEBP", quality=86, method=4)
    return f"otros-recursos/proyecto-4/{filename}"


def make_all_slides():
    catalogo = []

    # 1. Sesión 1 · Pregunta generadora y 3 productos del mes
    im, d = new_slide("Sesión 1 · Lun 30 Nov", "Pregunta Generadora y Productos del Proyecto 4", "Lanzamiento", (217, 119, 6))
    d.rounded_rectangle([64, 188, W - 64, 474], radius=24, fill=(254, 243, 199), outline=(245, 158, 11), width=4)
    d.text((100, 210), "PREGUNTA GENERADORA DEL PROYECTO", font=font(28, True), fill=(180, 83, 9))
    draw_wrapped(
        d,
        "¿Cómo podemos escribir instructivos claros para construir juguetes con materiales reciclados y piñatas midiendo sus materiales, y organizarnos en equipo para compartir nuestras tradiciones en la escuela?",
        100, 268, 76, font(38, True), fill=(15, 23, 42), line_h=56
    )
    d.text((70, 515), "PRODUCTOS QUE ELABORAREMOS EN DICIEMBRE:", font=font(32, True), fill=(15, 23, 42))
    prods = [
        ("1", "Instructivos de juguetes y piñatas", "Título, materiales con comas, pasos numerados, verbos en infinitivo y presentación en Canva.", (139, 92, 246)),
        ("2", "Juguetes con material reciclado", "Figuras de papiroflexia y avioncito con broche de madera y abatelenguas medidos en centímetros.", (14, 165, 233)),
        ("3", "Elaboración de piñatas", "Engrudo, medición en metros, balanza en kilogramos y gramos, y comisiones para la posada.", (16, 185, 129)),
    ]
    cw = (W - 128 - 48) // 3
    for i, (num, tit, desc, col) in enumerate(prods):
        x0 = 64 + i * (cw + 24)
        d.rounded_rectangle([x0, 575, x0 + cw, 975], radius=22, fill=(255, 255, 255), outline=col, width=4)
        d.ellipse([x0 + 28, 602, x0 + 96, 670], fill=col)
        d.text((x0 + 50, 610), num, font=font(42, True), fill=(255, 255, 255))
        draw_wrapped(d, tit, x0 + 114, 606, 20, font(32, True), fill=(15, 23, 42), line_h=40)
        draw_wrapped(d, desc, x0 + 30, 725, 28, font(28), fill=(51, 65, 85), line_h=40)
    catalogo.append({
        "id": "or-01-pregunta-productos",
        "title": "Pregunta Generadora y 3 Productos del Mes",
        "sesion": "Sesión 1 · Lun 30 Nov",
        "campo": "Lanzamiento",
        "pages": [save_slide(im, "01_pregunta_y_productos.webp")],
    })

    # 2. PM Reto 1 · Código de colores UM-C-D-U y serie del 1,000 al 9,000
    im, d = new_slide("Reto Matemático 1 · Lun 30 Nov", "Código de Colores: Unidad de Millar (UM) y Serie de Miles", "Pensamiento Matemático", (22, 163, 74))
    cols = [
        ("UM", "Unidad de Millar", "Vale 1,000", "10 centenas = 1 millar", (22, 163, 74), (220, 252, 231)),
        ("C", "Centena", "Vale 100", "10 decenas = 1 centena", (202, 138, 4), (254, 249, 195)),
        ("D", "Decena", "Vale 10", "10 unidades = 1 decena", (220, 38, 38), (254, 226, 226)),
        ("U", "Unidad", "Vale 1", "Fichas sueltas de 1", (37, 99, 235), (219, 234, 254)),
    ]
    cw = (W - 128 - 72) // 4
    for i, (ab, nom, val, eq, c_dark, c_bg) in enumerate(cols):
        x0 = 64 + i * (cw + 24)
        d.rounded_rectangle([x0, 195, x0 + cw, 540], radius=22, fill=c_bg, outline=c_dark, width=5)
        d.rounded_rectangle([x0 + 24, 220, x0 + cw - 24, 315], radius=16, fill=c_dark)
        tw = d.textbbox((0, 0), ab, font=font(56, True))[2]
        d.text((x0 + (cw - tw) // 2, 232), ab, font=font(56, True), fill=(255, 255, 255))
        d.text((x0 + 28, 342), nom, font=font(32, True), fill=(15, 23, 42))
        d.text((x0 + 28, 396), val, font=font(40, True), fill=c_dark)
        d.text((x0 + 28, 466), eq, font=font(25, True), fill=(51, 65, 85))

    d.rounded_rectangle([64, 585, W - 64, 985], radius=22, fill=(255, 255, 255), outline=(22, 163, 74), width=4)
    d.text((100, 610), "SERIE DE MIL EN MIL (ASCENDENTE Y DESCENDENTE):", font=font(30, True), fill=(22, 163, 74))
    miles = [
        ("1,000", "Mil"), ("2,000", "Dos mil"), ("3,000", "Tres mil"),
        ("4,000", "Cuatro mil"), ("5,000", "Cinco mil"), ("6,000", "Seis mil"),
        ("7,000", "Siete mil"), ("8,000", "Ocho mil"), ("9,000", "Nueve mil"),
    ]
    for idx, (num, let) in enumerate(miles):
        r, c = divmod(idx, 3)
        bx = 100 + c * 585
        by = 675 + r * 98
        d.rounded_rectangle([bx, by, bx + 550, by + 80], radius=14, fill=(240, 253, 244), outline=(134, 239, 172), width=2)
        d.text((bx + 24, by + 14), num, font=font(42, True), fill=(21, 128, 61))
        d.text((bx + 195, by + 20), let, font=font(34, True), fill=(30, 41, 59))
    catalogo.append({
        "id": "or-02-codigo-um-miles",
        "title": "Código de Colores UM-C-D-U y Serie de Miles",
        "sesion": "Reto Matemático 1 · Lun 30 Nov",
        "campo": "Pensamiento Matemático",
        "pages": [save_slide(im, "02_codigo_um_miles.webp")],
    })

    # 3. Sesión 2 · PP1 — ¡EL QUE MENCIONÓ EL DOCENTE! Pasos revueltos para preparar engrudo + Banco de verbos/conectores
    im1, d1 = new_slide("Sesión 2 · PP1 · Mar 01 Dic", "Hoja de Inicio: Pasos Revueltos para Preparar Engrudo", "¿Por qué no se entiende qué hacer primero?", (139, 92, 246))
    d1.rounded_rectangle([70, 185, W - 70, 960], radius=24, fill=(255, 255, 255), outline=(139, 92, 246), width=5)
    d1.text((115, 212), "INSTRUCTIVO REVUELTO (SIN NÚMEROS): ¿CÓMO PREPARAR ENGRUDO?", font=font(32, True), fill=(109, 40, 217))
    pasos_revueltos = [
        "• Dejar enfriar la mezcla tibia antes de aplicarla con las manos sobre el periódico.",
        "• Mover sin parar con la cuchara a fuego bajo hasta que espese y no queden grumos.",
        "• Reunir una taza de harina de trigo, tres tazas de agua, una olla y una cuchara.",
        "• Vaciar la mezcla en un recipiente amplio para repartirla entre el equipo.",
        "• Disolver primero la harina en el agua fría dentro de la olla antes de calentarla.",
    ]
    py = 290
    for txt in pasos_revueltos:
        d1.rounded_rectangle([110, py, W - 110, py + 112], radius=16, fill=(245, 243, 255), outline=(196, 181, 253), width=3)
        d1.rounded_rectangle([130, py + 24, 198, py + 88], radius=10, fill=(255, 255, 255), outline=(139, 92, 246), width=3)
        draw_wrapped(d1, txt[2:], 225, py + 18, 60, font(33, True), fill=(15, 23, 42), line_h=42)
        py += 130

    im2, d2 = new_slide("Sesión 2 · PP1 · Mar 01 Dic", "Verbos en Infinitivo (-ar, -er, -ir) y Conectores de Orden", "Apoyo visual de pintarrón", (139, 92, 246))
    d2.rounded_rectangle([64, 195, 1160, 965], radius=22, fill=(255, 255, 255), outline=(139, 92, 246), width=4)
    d2.text((100, 222), "VERBOS EN INFINITIVO (NO CONJUGADOS)", font=font(34, True), fill=(109, 40, 217))
    grupos_v = [
        ("Terminación  -AR", ["doblar", "recortar", "pegar", "mezclar", "pintar", "decorar"], (239, 68, 68), (254, 242, 242)),
        ("Terminación  -ER", ["poner", "envolver", "extender", "sostener", "mover", "hervir*"], (37, 99, 235), (239, 246, 255)),
        ("Terminación  -IR", ["medir", "unir", "hervir", "cubrir", "repartir", "dividir"], (16, 185, 129), (236, 253, 245)),
    ]
    grupos_v[1] = ("Terminación  -ER", ["poner", "envolver", "extender", "sostener", "mover", "leer"], (37, 99, 235), (239, 246, 255))
    gy = 290
    for tit, vs, col, bg in grupos_v:
        d2.rounded_rectangle([96, gy, 1126, gy + 200], radius=18, fill=bg, outline=col, width=3)
        d2.text((126, gy + 18), tit, font=font(32, True), fill=col)
        d2.text((126, gy + 72), "   ·   ".join(vs[:3]), font=font(38, True), fill=(15, 23, 42))
        d2.text((126, gy + 128), "   ·   ".join(vs[3:]), font=font(38, True), fill=(15, 23, 42))
        gy += 222

    d2.rounded_rectangle([1200, 195, W - 64, 965], radius=22, fill=(254, 243, 199), outline=(245, 158, 11), width=4)
    d2.text((1236, 225), "PALABRAS DE ORDEN", font=font(34, True), fill=(180, 83, 9))
    d2.text((1236, 272), "(Conectores temporales)", font=font(26), fill=(120, 53, 15))
    conns = ["1. Primero,", "2. Antes de...", "3. Después,", "4. Enseguida,", "5. Luego,", "6. Finalmente,"]
    cy = 340
    for c_txt in conns:
        d2.rounded_rectangle([1236, cy, W - 100, cy + 82], radius=14, fill=(255, 255, 255), outline=(245, 158, 11), width=3)
        d2.text((1268, cy + 16), c_txt, font=font(40, True), fill=(15, 23, 42))
        cy += 98

    catalogo.append({
        "id": "or-03-engrudo-revuelto",
        "title": "Pasos Revueltos del Engrudo + Verbos y Conectores",
        "sesion": "Sesión 2 (PP1) · Mar 01 Dic",
        "campo": "Lenguajes · PP1",
        "pages": [
            save_slide(im1, "03_engrudo_pasos_revueltos_p1.webp"),
            save_slide(im2, "03_verbos_conectores_p2.webp"),
        ],
    })

    # 4. Sesión 3 · PP1 — Lista sin signos de puntuación vs. Estructura con dos puntos y comas
    im, d = new_slide("Sesión 3 · PP1 · Mié 02 Dic", "¿Por qué hacen falta los dos puntos y las comas?", "Inicio y modelado de instructivo", (139, 92, 246))
    d.rounded_rectangle([70, 190, W - 70, 445], radius=22, fill=(254, 226, 226), outline=(220, 38, 38), width=4)
    d.text((110, 215), "1. INTENTA LEERLO DE CORRIDO (SIN COMAS NI DOS PUNTOS):", font=font(28, True), fill=(185, 28, 28))
    draw_wrapped(d, "Materiales hojas de papel broche de madera abatelenguas pegamento tijeras", 110, 275, 44, font(50, True), fill=(15, 23, 42), line_h=66)

    d.rounded_rectangle([70, 485, W - 70, 975], radius=22, fill=(236, 253, 245), outline=(16, 185, 129), width=4)
    d.text((110, 512), "2. MODELADO CON DOS PUNTOS, COMAS Y PUNTO Y APARTE:", font=font(28, True), fill=(6, 95, 70))
    d.text((110, 576), "Materiales:", font=font(42, True), fill=(220, 38, 38))
    draw_wrapped(d, "Hojas de papel, broche de madera, abatelenguas, pegamento y tijeras.", 360, 578, 46, font(40, True), fill=(15, 23, 42), line_h=52)
    d.text((110, 710), "Procedimiento:", font=font(42, True), fill=(220, 38, 38))
    d.text((110, 775), "1. Medir el largo de los abatelenguas con la regla.", font=font(36, True), fill=(15, 23, 42))
    d.text((110, 835), "2. Marcar la mitad exacta de cada pieza con lápiz.", font=font(36, True), fill=(15, 23, 42))
    d.text((110, 895), "3. Pegar las alas arriba y abajo del broche de madera.", font=font(36, True), fill=(15, 23, 42))
    catalogo.append({
        "id": "or-04-lista-sin-comas",
        "title": "Lista Sin Puntuación vs. Modelo con Dos Puntos y Comas",
        "sesion": "Sesión 3 (PP1) · Mié 02 Dic",
        "campo": "Lenguajes · PP1",
        "pages": [save_slide(im, "04_lista_sin_comas_instructivo.webp")],
    })

    # 5. PM Reto 2 · Situaciones de ahorro familiar (4 cifras y el papel del 0)
    im, d = new_slide("Reto Matemático 2 · Mié 02 Dic", "Situaciones de Ahorro Familiar (Números de 4 Cifras)", "Valor Posicional UM-C-D-U", (22, 163, 74))
    casos = [
        ("Familia de Jarol", "Ahorró para la cena de diciembre:", "1", "3", "4", "5", "$1,345"),
        ("Mamá de Naomi", "Apartó para chamarra y calzado:", "2", "5", "2", "0", "$2,520"),
        ("Papá de Alexander", "Reunió en su alcancía (¡ojo al 0!):", "3", "1", "0", "8", "$3,108"),
    ]
    col_c = [(22, 163, 74), (202, 138, 4), (220, 38, 38), (37, 99, 235)]
    col_lbl = ["UM", "C", "D", "U"]
    y0 = 195
    for nom, desc, u1, c1, d1, un1, tot in casos:
        d.rounded_rectangle([64, y0, W - 64, y0 + 235], radius=22, fill=(255, 255, 255), outline=(148, 163, 184), width=3)
        d.text((100, y0 + 28), nom, font=font(38, True), fill=(15, 23, 42))
        d.text((100, y0 + 82), desc, font=font(28), fill=(71, 85, 105))
        d.text((100, y0 + 135), tot, font=font(54, True), fill=(21, 128, 61))
        for ci, dig in enumerate([u1, c1, d1, un1]):
            bx = 980 + ci * 210
            d.rounded_rectangle([bx, y0 + 26, bx + 185, y0 + 206], radius=16, fill=(248, 250, 252), outline=col_c[ci], width=5)
            d.rounded_rectangle([bx, y0 + 26, bx + 185, y0 + 76], radius=12, fill=col_c[ci])
            d.text((bx + 68, y0 + 34), col_lbl[ci], font=font(30, True), fill=(255, 255, 255))
            d.text((bx + 66, y0 + 92), dig, font=font(76, True), fill=col_c[ci])
        y0 += 260
    catalogo.append({
        "id": "or-05-ahorro-4cifras",
        "title": "Situaciones de Ahorro Familiar (4 Cifras: Jarol, Naomi y Alexander)",
        "sesion": "Reto Matemático 2 · Mié 02 Dic",
        "campo": "Pensamiento Matemático",
        "pages": [save_slide(im, "05_ahorro_familiar_4cifras.webp")],
    })

    # 6. LEE Sesión 2 · Oración pegada sin comas vs. lista de piñata con comas en rojo
    im, d = new_slide("LEE Sesión 2 · Mié 02 Dic", "Uso de la Coma en Enumeraciones de Materiales", "Convenciones de escritura", (236, 72, 153))
    d.rounded_rectangle([70, 200, W - 70, 505], radius=22, fill=(254, 242, 242), outline=(239, 68, 68), width=4)
    d.text((110, 226), "SIN COMAS (COLOCA LAS COMAS CON EL LÁPIZ ROJO EN PANTALLA):", font=font(28, True), fill=(185, 28, 28))
    draw_wrapped(d, "Para armar la piñata necesitamos un globo papel periódico harina agua cartoncillo papel de colores tijeras y mecate", 110, 290, 48, font(46, True), fill=(15, 23, 42), line_h=64)

    d.rounded_rectangle([70, 545, W - 70, 960], radius=22, fill=(255, 255, 255), outline=(16, 185, 129), width=4)
    d.text((110, 574), "MODELADO CORRECTO (MAYÚSCULA INICIAL, COMAS EN ROJO Y \"Y\" ANTES DEL ÚLTIMO):", font=font(27, True), fill=(6, 95, 70))
    draw_wrapped(d, "Para armar la piñata necesitamos un globo, papel periódico, harina, agua, cartoncillo, papel de colores, tijeras y mecate.", 110, 645, 48, font(46, True), fill=(15, 23, 42), line_h=64)
    d.text((110, 882), "Regla clave:  Antes del último elemento NO ponemos coma, escribimos la letra \"y\".", font=font(32, True), fill=(190, 24, 93))
    catalogo.append({
        "id": "or-06-coma-pinata",
        "title": "Lista de Piñata Sin Comas vs. Enumeración Correcta",
        "sesion": "LEE Sesión 2 · Mié 02 Dic",
        "campo": "LEE · Convenciones",
        "pages": [save_slide(im, "06_coma_enumeraciones_pinata.webp")],
    })

    # 7. PM Reto 3 · Paquete A ($2,480) vs Paquete B ($2,840) + Descomposición 3,629
    im, d = new_slide("Reto Matemático 3 · Jue 03 Dic", "Comparación de Miles y Descomposición Aditiva", "Paquete A vs. Paquete B", (22, 163, 74))
    d.rounded_rectangle([70, 195, 920, 550], radius=24, fill=(239, 246, 255), outline=(37, 99, 235), width=5)
    d.text((120, 228), "PAQUETE A · POSADA VECINAL", font=font(32, True), fill=(29, 78, 216))
    d.text((170, 305), "$2,480 pesos", font=font(88, True), fill=(15, 23, 42))
    d.text((120, 455), "Usa los mismos dígitos:  2,  4,  8  y  0", font=font(30, True), fill=(71, 85, 105))

    d.rounded_rectangle([1000, 195, W - 70, 550], radius=24, fill=(254, 243, 199), outline=(217, 119, 6), width=5)
    d.text((1050, 228), "PAQUETE B · POSADA VECINAL", font=font(32, True), fill=(180, 83, 9))
    d.text((1100, 305), "$2,840 pesos", font=font(88, True), fill=(15, 23, 42))
    d.text((1050, 455), "¿Cuál cuesta más? ¿En qué columna cambia?", font=font(30, True), fill=(120, 53, 15))

    d.rounded_rectangle([70, 595, W - 70, 975], radius=24, fill=(255, 255, 255), outline=(22, 163, 74), width=4)
    d.text((110, 622), "MODELO DE DESCOMPOSICIÓN ADITIVA POR COLORES:", font=font(30, True), fill=(21, 128, 61))
    d.text((110, 690), "3,629  =  3,000  +  600  +  20  +  9", font=font(68, True), fill=(15, 23, 42))
    d.text((110, 795), "Orden para comparar dos cantidades de cuatro cifras:", font=font(32, True), fill=(15, 23, 42))
    d.text((110, 855), "1° UM (verde)   >   2° C (amarillo)   >   3° D (rojo)   >   4° U (azul)", font=font(40, True), fill=(30, 64, 175))
    d.text((110, 918), "Enigma de cierre: ¿Por qué 4,100 es mayor que 3,999 aunque el segundo tenga puros nueves?", font=font(27, True), fill=(185, 28, 28))
    catalogo.append({
        "id": "or-07-paquetes-descomposicion",
        "title": "Etiquetas Paquete A ($2,480) vs. Paquete B ($2,840) y Descomposición",
        "sesion": "Reto Matemático 3 · Jue 03 Dic",
        "campo": "Pensamiento Matemático",
        "pages": [save_slide(im, "07_paquetes_y_descomposicion.webp")],
    })

    # 8. PM Reto 4 · 8 Desafíos de cálculo mental (+100 / -100 / +1,000 / -1,000)
    im, d = new_slide("Reto Matemático 4 · Lun 07 Dic", "8 Desafíos de Cálculo Mental con Centenas y Millares", "Solo cambia la columna amarilla o la verde", (22, 163, 74))
    d.rounded_rectangle([70, 185, W - 70, 315], radius=18, fill=(240, 253, 244), outline=(22, 163, 74), width=3)
    d.text((110, 206), "Ejemplos guiados:   2,340 + 100 = 2,440 (cambia C amarilla)     |     2,340 + 1,000 = 3,340 (cambia UM verde)", font=font(31, True), fill=(21, 128, 61))
    d.text((110, 260), "Inicio oral: Tenemos $1,500 ahorrados y agregamos un billete de $1,000 -> ¿Cuánto tenemos sin escribir la cuenta?", font=font(27), fill=(30, 41, 59))

    retos_cm = [
        "1)   1,200  +  300  =  ________",
        "2)   4,500  -  1,000  =  ________",
        "3)   2,800  +  200  =  ________",
        "4)   3,600  -  400  =  ________",
        "5)   1,800  +  200  =  ________",
        "6)   5,400  +  1,000  =  ________",
        "7)   6,200  -  200  =  ________",
        "8)   1,900  +  100  =  ________",
    ]
    for i, txt in enumerate(retos_cm):
        r, c = divmod(i, 2)
        bx = 70 + c * 905
        by = 345 + r * 155
        d.rounded_rectangle([bx, by, bx + 875, by + 130], radius=18, fill=(255, 255, 255), outline=(148, 163, 184), width=3)
        d.text((bx + 42, by + 36), txt, font=font(46, True), fill=(15, 23, 42))
    catalogo.append({
        "id": "or-08-calculo-mental",
        "title": "8 Desafíos de Cálculo Mental (+100, -100, +1,000, -1,000)",
        "sesion": "Reto Matemático 4 · Lun 07 Dic",
        "campo": "Pensamiento Matemático",
        "pages": [save_slide(im, "08_desafios_calculo_mental.webp")],
    })

    # 9. LEE Sesión 4 · Recortar, Medir, Dividir + tabla de terminaciones -ar, -er, -ir
    im, d = new_slide("LEE Sesión 4 · Mar 08 Dic", "Verbos en Infinitivo: Recortar · Medir · Dividir", "¿Qué tienen en común sus últimas dos letras?", (236, 72, 153))
    tres = [("Recort", "ar", (220, 38, 38)), ("Med", "ir", (16, 185, 129)), ("Divid", "ir", (16, 185, 129))]
    for i, (raiz, term, col) in enumerate(tres):
        bx = 120 + i * 580
        d.rounded_rectangle([bx, 195, bx + 520, 345], radius=22, fill=(255, 255, 255), outline=col, width=5)
        rw = d.textbbox((0, 0), raiz, font=font(70, True))[2]
        tw = d.textbbox((0, 0), term, font=font(70, True))[2]
        sx = bx + (520 - (rw + tw)) // 2
        d.text((sx, 224), raiz, font=font(70, True), fill=(15, 23, 42))
        d.text((sx + rw, 224), term, font=font(70, True), fill=col)

    cols_v = [
        ("Terminación -AR", ["doblar", "cortar", "pegar", "pintar"], (220, 38, 38), (254, 242, 242)),
        ("Terminación -ER", ["poner", "envolver", "extender", "sostener"], (37, 99, 235), (239, 246, 255)),
        ("Terminación -IR", ["medir", "unir", "repartir", "cubrir"], (16, 185, 129), (236, 253, 245)),
    ]
    cw = (W - 140 - 48) // 3
    for i, (tit, vs, col, bg) in enumerate(cols_v):
        x0 = 70 + i * (cw + 24)
        d.rounded_rectangle([x0, 390, x0 + cw, 870], radius=22, fill=bg, outline=col, width=4)
        d.rounded_rectangle([x0, 390, x0 + cw, 470], radius=18, fill=col)
        d.text((x0 + 95, 408), tit, font=font(38, True), fill=(255, 255, 255))
        vy = 510
        for v in vs:
            d.text((x0 + 60, vy), f"•  {v}", font=font(48, True), fill=(15, 23, 42))
            vy += 86

    d.rounded_rectangle([70, 900, W - 70, 995], radius=16, fill=(254, 243, 199), outline=(245, 158, 11), width=3)
    d.text((105, 926), "Cierre: ¿Cuál diferencia notas entre \"Doblar la hoja por la mitad\" y \"Doblé la hoja por la mitad\"?", font=font(33, True), fill=(120, 53, 15))
    catalogo.append({
        "id": "or-09-verbos-infinitivo",
        "title": "Verbos Recortar · Medir · Dividir y Tabla -ar / -er / -ir",
        "sesion": "LEE Sesión 4 · Mar 08 Dic",
        "campo": "LEE · Convenciones",
        "pages": [save_slide(im, "09_verbos_infinitivo_tabla.webp")],
    })

    # 10. Sesión 8 · PP3 — Cuadro grupal de comisiones equitativas de 3° "A" y reglas de seguridad
    im, d = new_slide("Sesión 8 · PP3 · Mié 09 Dic", "Cuadro Grupal de Comisiones de 3° \"A\" y Seguridad", "Llena los nombres en pantalla con el lápiz", (245, 158, 11))
    coms = [
        ("1. Tendedero de instructivos", "Instalar y ordenar los instructivos escritos e ilustrados."),
        ("2. Mesa de juguetes reciclados", "Acomodar figuras de papiroflexia, avioncitos y reglas."),
        ("3. Exhibición de piñatas", "Colgar y cuidar las piñatas terminadas por cada equipo."),
        ("4. Seguridad al quebrar la piñata", "Marcar la distancia en el piso y cuidar el orden de la fila."),
        ("5. Orden y limpieza", "Recoger mesas, barrer restos de papel y dejar limpio el salón."),
    ]
    d.rounded_rectangle([64, 185, W - 64, 825], radius=22, fill=(255, 255, 255), outline=(245, 158, 11), width=4)
    d.rounded_rectangle([64, 185, W - 64, 252], radius=18, fill=(245, 158, 11))
    d.text((96, 200), "COMISIÓN DEL GRUPO", font=font(30, True), fill=(15, 23, 42))
    d.text((1020, 200), "INTEGRANTES RESPONSABLES (ESCRIBIR EN PANTALLA)", font=font(30, True), fill=(15, 23, 42))
    ry = 266
    for idx, (ct, cd) in enumerate(coms):
        if idx > 0:
            d.line([(64, ry - 8), (W - 64, ry - 8)], fill=(203, 213, 225), width=2)
        d.text((96, ry + 6), ct, font=font(33, True), fill=(15, 23, 42))
        d.text((96, ry + 50), cd, font=font(24), fill=(71, 85, 105))
        d.line([(1010, ry - 8), (1010, ry + 102)], fill=(203, 213, 225), width=2)
        ry += 110

    d.rounded_rectangle([64, 852, W - 64, 995], radius=18, fill=(254, 226, 226), outline=(220, 38, 38), width=3)
    d.text((100, 872), "REGLAS DE SEGURIDAD COLECTIVA AL QUEBRAR LA PIÑATA:", font=font(28, True), fill=(185, 28, 28))
    d.text((100, 922), "1) Mantener distancia marcada en el piso     ·     2) Esperar turno en fila     ·     3) Cuidar a todos los compañeros", font=font(31, True), fill=(15, 23, 42))
    catalogo.append({
        "id": "or-10-comisiones-posada",
        "title": "Cuadro Grupal de Comisiones de 3° \"A\" y Reglas de Seguridad",
        "sesion": "Sesión 8 (PP3) · Mié 09 Dic",
        "campo": "Ética · Posada",
        "pages": [save_slide(im, "10_comisiones_y_seguridad.webp")],
    })

    # 11. PM Reto 5 · Modelado de suma 1,465 + 1,285 = 2,750 por colores
    im, d = new_slide("Reto Matemático 5 · Mié 09 Dic", "Modelado de Suma con Agrupamiento: 1,465 + 1,285", "Algoritmo convencional por columnas", (22, 163, 74))
    d.rounded_rectangle([64, 190, 930, 975], radius=22, fill=(255, 255, 255), outline=(148, 163, 184), width=4)
    col_c = [(22, 163, 74), (202, 138, 4), (220, 38, 38), (37, 99, 235)]
    col_bg = [(220, 252, 231), (254, 249, 195), (254, 226, 226), (219, 234, 254)]
    col_l = ["UM", "C", "D", "U"]
    # Columnas
    for ci in range(4):
        x0 = 210 + ci * 165
        d.rounded_rectangle([x0, 225, x0 + 145, 935], radius=16, fill=col_bg[ci], outline=col_c[ci], width=3)
        d.rounded_rectangle([x0, 225, x0 + 145, 295], radius=14, fill=col_c[ci])
        d.text((x0 + 46, 240), col_l[ci], font=font(36, True), fill=(255, 255, 255))

    # Llevadas (arriba)
    llev = ["", "+1", "+1", ""]
    for ci, lv in enumerate(llev):
        if lv:
            x0 = 210 + ci * 165
            d.ellipse([x0 + 36, 320, x0 + 108, 392], fill=(255, 255, 255), outline=col_c[ci], width=4)
            d.text((x0 + 50, 334), lv, font=font(34, True), fill=col_c[ci])

    # Sumandos
    for ci, dig in enumerate(["1", "4", "6", "5"]):
        d.text((255 + ci * 165, 425), dig, font=font(110, True), fill=(15, 23, 42))
    d.text((105, 575), "+", font=font(110, True), fill=(22, 163, 74))
    for ci, dig in enumerate(["1", "2", "8", "5"]):
        d.text((255 + ci * 165, 575), dig, font=font(110, True), fill=(15, 23, 42))

    d.line([(105, 735), (870, 735)], fill=(15, 23, 42), width=8)
    for ci, dig in enumerate(["2", "7", "5", "0"]):
        d.text((255 + ci * 165, 765), dig, font=font(116, True), fill=col_c[ci])

    # Explicación a la derecha
    d.rounded_rectangle([975, 190, W - 64, 975], radius=22, fill=(248, 250, 252), outline=(22, 163, 74), width=4)
    d.text((1015, 224), "PROBLEMA DEL COMITÉ DE PADRES", font=font(32, True), fill=(21, 128, 61))
    draw_wrapped(d, "Compraron $1,465 de fruta para el ponche y aguinaldos, y $1,285 de dulces y colaciones.", 1015, 282, 38, font(32), fill=(15, 23, 42), line_h=44)
    pasos_s = [
        ("1° Unidades (azul):", "5 + 5 = 10 -> escribo 0 y llevo 1 decena roja.", (37, 99, 235)),
        ("2° Decenas (rojo):", "1 + 6 + 8 = 15 -> escribo 5 y llevo 1 centena amarilla.", (220, 38, 38)),
        ("3° Centenas (amarillo):", "1 + 4 + 2 = 7 centenas.", (180, 83, 9)),
        ("4° Millares (verde):", "1 + 1 = 2 unidades de millar -> Total: $2,750.", (22, 163, 74)),
    ]
    sy = 435
    for pt, pd, pc in pasos_s:
        d.rounded_rectangle([1010, sy, W - 100, sy + 114], radius=16, fill=(255, 255, 255), outline=pc, width=3)
        d.text((1036, sy + 14), pt, font=font(30, True), fill=pc)
        d.text((1036, sy + 56), pd, font=font(27, True), fill=(15, 23, 42))
        sy += 130
    catalogo.append({
        "id": "or-11-modelado-suma",
        "title": "Modelado Paso a Paso de Suma (1,465 + 1,285 = 2,750)",
        "sesion": "Reto Matemático 5 · Mié 09 Dic",
        "campo": "Pensamiento Matemático",
        "pages": [save_slide(im, "11_modelado_suma_agrupamiento.webp")],
    })

    # 12. PM Reto 7 · Caso Mamá de Yamileth (1,542 - 368 = 1,174) y Comprobación Inversa
    im, d = new_slide("Reto Matemático 7 · Lun 14 Dic", "Resta con Transformación (1,542 - 368) y Comprobación Inversa", "Caso de la mamá de Yamileth", (22, 163, 74))
    d.rounded_rectangle([64, 185, W - 64, 290], radius=18, fill=(254, 243, 199), outline=(245, 158, 11), width=3)
    draw_wrapped(d, "La mamá de Yamileth llevaba $1,542 para materiales de las piñatas y pagó $368 en la tienda. ¿Cuánto cambio le dieron?", 100, 206, 76, font(32, True), fill=(15, 23, 42), line_h=40)

    # Panel Izquierdo: RESTA
    d.rounded_rectangle([64, 320, 935, 980], radius=22, fill=(255, 255, 255), outline=(220, 38, 38), width=4)
    d.text((110, 344), "1. RESTA CON TRANSFORMACIÓN", font=font(32, True), fill=(185, 28, 28))
    for ci in range(4):
        x0 = 210 + ci * 165
        d.rounded_rectangle([x0, 405, x0 + 145, 940], radius=14, fill=col_bg[ci], outline=col_c[ci], width=3)
        d.text((x0 + 48, 416), col_l[ci], font=font(32, True), fill=col_c[ci])
    # Transformaciones arriba
    trans = ["", "4", "13", "12"]
    for ci, tr in enumerate(trans):
        if tr:
            d.text((252 + ci * 165, 468), tr, font=font(44, True), fill=(185, 28, 28))
    for ci, dig in enumerate(["1", "5", "4", "2"]):
        d.text((255 + ci * 165, 535), dig, font=font(96, True), fill=(15, 23, 42))
    d.text((118, 665), "-", font=font(108, True), fill=(220, 38, 38))
    for ci, dig in enumerate(["", "3", "6", "8"]):
        if dig:
            d.text((255 + ci * 165, 665), dig, font=font(96, True), fill=(15, 23, 42))
    d.line([(115, 795), (870, 795)], fill=(15, 23, 42), width=8)
    for ci, dig in enumerate(["1", "1", "7", "4"]):
        d.text((255 + ci * 165, 815), dig, font=font(104, True), fill=col_c[ci])

    # Panel Derecho: COMPROBACIÓN INVERSA
    d.rounded_rectangle([985, 320, W - 64, 980], radius=22, fill=(255, 255, 255), outline=(22, 163, 74), width=4)
    d.text((1030, 344), "2. COMPROBACIÓN (SUMA INVERSA)", font=font(32, True), fill=(21, 128, 61))
    for ci in range(4):
        x0 = 1130 + ci * 165
        d.rounded_rectangle([x0, 405, x0 + 145, 940], radius=14, fill=col_bg[ci], outline=col_c[ci], width=3)
        d.text((x0 + 48, 416), col_l[ci], font=font(32, True), fill=col_c[ci])
    for ci, lv in enumerate(["", "+1", "+1", ""]):
        if lv:
            d.text((1174 + ci * 165, 468), lv, font=font(40, True), fill=(21, 128, 61))
    for ci, dig in enumerate(["1", "1", "7", "4"]):
        d.text((1175 + ci * 165, 535), dig, font=font(96, True), fill=(15, 23, 42))
    d.text((1038, 665), "+", font=font(108, True), fill=(22, 163, 74))
    for ci, dig in enumerate(["", "3", "6", "8"]):
        if dig:
            d.text((1175 + ci * 165, 665), dig, font=font(96, True), fill=(15, 23, 42))
    d.line([(1035, 795), (1790, 795)], fill=(15, 23, 42), width=8)
    for ci, dig in enumerate(["1", "5", "4", "2"]):
        d.text((1175 + ci * 165, 815), dig, font=font(104, True), fill=col_c[ci])
    catalogo.append({
        "id": "or-12-resta-inversa",
        "title": "Resta con Transformación (1,542 - 368) y Comprobación Inversa",
        "sesion": "Reto Matemático 7 · Lun 14 Dic",
        "campo": "Pensamiento Matemático",
        "pages": [save_slide(im, "12_resta_transformacion_inversa.webp")],
    })

    # 13. LEE Sesión 6 · Versos de piñata en letra gigante para lectura coral y rimas
    im, d = new_slide("LEE Sesión 6 · Mar 15 Dic", "Cantos Tradicionales de Posada y Piñata (Lectura Coral)", "Marca las rimas y signos con el resaltador", (236, 72, 153))
    d.rounded_rectangle([80, 195, W - 80, 965], radius=26, fill=(255, 251, 235), outline=(245, 158, 11), width=5)
    estrofas = [
        [
            "¡Dale, dale, dale,",
            "no pierdas el tino,",
            "porque si lo pierdes,",
            "pierdes el camino!",
        ],
        [
            "¡Ya le diste una,",
            "ya le diste dos,",
            "ya le diste tres,",
            "y tu tiempo se acabó!",
        ],
        [
            "No quiero oro,",
            "ni quiero plata,",
            "yo lo que quiero",
            "es quebrar la piñata.",
        ],
    ]
    cw = (W - 220 - 40) // 3
    for i, lines in enumerate(estrofas):
        x0 = 110 + i * (cw + 20)
        d.rounded_rectangle([x0, 245, x0 + cw, 810], radius=20, fill=(255, 255, 255), outline=(236, 72, 153), width=3)
        d.text((x0 + 30, 270), f"Estrofa {i + 1}", font=font(30, True), fill=(190, 24, 93))
        ly = 355
        for ln in lines:
            d.text((x0 + 30, ly), ln, font=font(44, True), fill=(15, 23, 42))
            ly += 102
    d.text((130, 865), "Observamos en grupo:   tino / camino   ·   plata / piñata   ·   Signos de exclamación (¡ !) y mayúsculas en rojo.", font=font(32, True), fill=(120, 53, 15))
    catalogo.append({
        "id": "or-13-versos-pinata",
        "title": "Versos Tradicionales de Piñata para Lectura Coral y Rimas",
        "sesion": "LEE Sesión 6 · Mar 15 Dic",
        "campo": "LEE · Fluidez",
        "pages": [save_slide(im, "13_versos_pinata_coral.webp")],
    })

    # Actualizar data/proyectos.json añadiendo otrosRecursos a proyecto-4
    proy_path = REPO_ROOT / "data" / "proyectos.json"
    data = json.loads(proy_path.read_text(encoding="utf-8"))
    for p in data.get("proyectos", []):
        if p.get("id") == "proyecto-4":
            p["otrosRecursos"] = catalogo
            p["resumen"] = "Páginas oficiales de Libros SEP, hojas imprimibles y otros recursos proyectables de apoyo docente por sesión."
    proy_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Generados {len(catalogo)} Otros Recursos proyectables ({sum(len(c['pages']) for c in catalogo)} láminas WebP) y registrados en proyectos.json")


if __name__ == "__main__":
    make_all_slides()
