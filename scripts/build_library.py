#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_library.py
----------------
Convierte los 7 Libros de Texto Gratuitos de 3° Grado (SEP) a páginas WebP
ligeras y nítidas para GitHub Pages + Service Worker, y empaqueta también
las hojas imprimibles proyectables del Proyecto 4 (sin exámenes).
"""

import json
import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import pymupdf
from PIL import Image

REPO_ROOT = Path(r"a:\Antigravity\biblioteca-ltg-3")
BOOKS_SRC = Path(r"A:\Escuela\Libros SEP\3°")
P4_IMPRIMIBLES_SRC = Path(r"a:\Antigravity\Planeación\Proyecto 4\imprimibles")

TARGET_HEIGHT = 1600
WEBP_QUALITY = 76
WEBP_METHOD = 4

BOOKS_CONFIG = [
    {
        "id": "nuestros-saberes",
        "title": "Nuestros saberes",
        "subtitle": "Libro para alumnos, maestros y familia · 3°",
        "filename": "Nuestros saberes Libro para alumnos, maestros y familia.pdf",
        "offset": 1,  # pdf_page = book_page + offset
        "accent": "#8b5cf6",
        "badge": "Consulta y Conceptos",
        "description": "Referencia teórica ilustrada de Lenguajes, Saberes, Ética y De lo Humano.",
    },
    {
        "id": "proyectos-aula",
        "title": "Proyectos de Aula",
        "subtitle": "Tercer grado · Escenario de Aula",
        "filename": "Proyectos de Aula.pdf",
        "offset": 3,
        "accent": "#0ea5e9",
        "badge": "Escenario Aula",
        "description": "Proyectos integradores para el trabajo cotidiano dentro del salón.",
    },
    {
        "id": "proyectos-escolares",
        "title": "Proyectos Escolares",
        "subtitle": "Tercer grado · Escenario Escolar",
        "filename": "Proyectos Escolares.pdf",
        "offset": 3,
        "accent": "#10b981",
        "badge": "Escenario Escolar",
        "description": "Proyectos colaborativos para toda la comunidad escolar.",
    },
    {
        "id": "proyectos-comunitarios",
        "title": "Proyectos Comunitarios",
        "subtitle": "Tercer grado · Escenario Comunitario",
        "filename": "Proyectos Comunitarios.pdf",
        "offset": 3,
        "accent": "#f59e0b",
        "badge": "Escenario Comunitario",
        "description": "Proyectos vinculados con las familias, el barrio y la comunidad.",
    },
    {
        "id": "multiples-lenguajes",
        "title": "Múltiples Lenguajes",
        "subtitle": "Tercer grado · Lecturas, arte y retos",
        "filename": "Múltiples lenguajes.pdf",
        "offset": 1,
        "accent": "#ec4899",
        "badge": "Lecturas y Retos",
        "description": "Textos literarios, informativos, artísticos y acertijos ilustrados.",
    },
    {
        "id": "cartografia",
        "title": "Cartografía de México y el mundo",
        "subtitle": "Mapas, regiones y territorios",
        "filename": "Cartografía de México y el mundo.pdf",
        "offset": 1,
        "accent": "#ef4444",
        "badge": "Atlas y Mapas",
        "description": "Atlas geográfico con mapas de México, entidades, climas y culturas.",
    },
    {
        "id": "mexico-grandeza",
        "title": "México, grandeza y diversidad",
        "subtitle": "Nuestros saberes · Historia y cultura",
        "filename": "Nuestros saberes México, grandeza y diversidad.pdf",
        "offset": 1,
        "accent": "#14b8a6",
        "badge": "Historia y Cultura",
        "description": "Recorrido histórico, arqueológico y cultural de México.",
    },
]


def render_page_batch(args):
    pdf_path, out_dir, start_idx, end_idx, target_h, quality = args
    doc = pymupdf.open(pdf_path)
    total_bytes = 0
    for idx in range(start_idx, end_idx):
        out_file = Path(out_dir) / f"p{idx + 1:03d}.webp"
        if out_file.exists() and out_file.stat().st_size > 1000:
            total_bytes += out_file.stat().st_size
            continue
        page = doc[idx]
        zoom = target_h / page.rect.height
        # For very wide pages (like landscape spreads), clamp max width to 2200
        if page.rect.width * zoom > 2200:
            zoom = 2200.0 / page.rect.width
        pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False)
        im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        im.save(out_file, format="WEBP", quality=quality, method=WEBP_METHOD)
        total_bytes += out_file.stat().st_size
    doc.close()
    return total_bytes


def build_books():
    books_meta = []
    grand_bytes = 0
    grand_pages = 0
    workers = max(2, min(8, (os.cpu_count() or 4)))

    for cfg in BOOKS_CONFIG:
        t0 = time.time()
        pdf_path = BOOKS_SRC / cfg["filename"]
        out_dir = REPO_ROOT / "books" / cfg["id"]
        out_dir.mkdir(parents=True, exist_ok=True)

        doc = pymupdf.open(str(pdf_path))
        total_pages = len(doc)
        # Render crisp cover thumbnail from PDF page 1
        cover_path = out_dir / "cover.webp"
        p0 = doc[0]
        czoom = 560.0 / p0.rect.height
        cpix = p0.get_pixmap(matrix=pymupdf.Matrix(czoom, czoom), alpha=False)
        cim = Image.frombytes("RGB", [cpix.width, cpix.height], cpix.samples)
        cim.save(cover_path, format="WEBP", quality=82, method=4)
        # Record aspect ratio of a typical content page (page 30)
        sample_p = doc[min(30, total_pages - 1)]
        aspect = round(sample_p.rect.width / sample_p.rect.height, 4)
        doc.close()

        # Split into batches across workers
        batch_size = max(12, (total_pages + workers - 1) // workers)
        batches = []
        for s in range(0, total_pages, batch_size):
            e = min(total_pages, s + batch_size)
            batches.append((str(pdf_path), str(out_dir), s, e, TARGET_HEIGHT, WEBP_QUALITY))

        book_bytes = 0
        with ProcessPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(render_page_batch, b) for b in batches]
            for f in as_completed(futs):
                book_bytes += f.result()

        grand_bytes += book_bytes
        grand_pages += total_pages
        mb = book_bytes / (1024 * 1024)
        print(f"[OK] {cfg['id']:24s} | {total_pages:3d} págs | {mb:5.1f} MB | {time.time() - t0:4.1f}s", flush=True)

        books_meta.append({
            "id": cfg["id"],
            "title": cfg["title"],
            "subtitle": cfg["subtitle"],
            "badge": cfg["badge"],
            "accent": cfg["accent"],
            "description": cfg["description"],
            "totalPdfPages": total_pages,
            "offset": cfg["offset"],
            "maxBookPage": total_pages - cfg["offset"],
            "aspectRatio": aspect,
            "sizeMB": round(mb, 1),
            "cover": f"books/{cfg['id']}/cover.webp",
            "pagePattern": f"books/{cfg['id']}/p{{num}}.webp",
        })

    print(f"\n=== TOTAL LTG: {grand_pages} páginas | {grand_bytes / (1024*1024):.1f} MB ===", flush=True)
    return books_meta


def build_imprimibles_p4():
    """Convierte las hojas imprimibles de aula del Proyecto 4 (sin exámenes) a WebP proyectable."""
    out_dir = REPO_ROOT / "imprimibles" / "proyecto-4"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Catálogo ordenado cronológicamente con título docente y sesión
    grupos = [
        {
            "id": "baraja-situaciones",
            "title": "Baraja de Situaciones (10 casos)",
            "sesion": "Sesión 1 · Lun 30 Nov",
            "campo": "Lanzamiento",
            "files": [
                "baraja_situaciones_juguetes_posadas_pagina1.png",
                "baraja_situaciones_juguetes_posadas_pagina2.png",
            ],
        },
        {
            "id": "tablero-posicional",
            "title": "Tablero Posicional UM-C-D-U y Precios",
            "sesion": "Retos Matemáticos 1 y 3 · Lun 30 Nov y Jue 03 Dic",
            "campo": "Pensamiento Matemático",
            "files": [
                "tablero_posicional_um_cdu_imprimible_pagina1.png",
                "tablero_posicional_um_cdu_imprimible_pagina2.png",
            ],
        },
        {
            "id": "instructivos-plantilla",
            "title": "Instructivos Desordenados y Plantilla",
            "sesion": "Sesiones 2 y 3 (PP1) · Mar 01 y Mié 02 Dic",
            "campo": "Lenguajes · PP1",
            "files": [
                "instructivos_desordenados_y_plantilla_pagina1.png",
                "instructivos_desordenados_y_plantilla_pagina2.png",
            ],
        },
        {
            "id": "lectura-sesion1",
            "title": "Lectura 1: El taller de juguetes de papel y madera",
            "sesion": "LEE Sesión 1 · Mar 01 Dic",
            "campo": "LEE · Comprensión",
            "files": [
                "lectura_sesion1_imprimible_pagina1.png",
                "lectura_sesion1_imprimible_pagina2.png",
                "lectura_sesion1_imprimible_pagina3.png",
                "lectura_sesion1_imprimible_pagina4.png",
                "lectura_sesion1_imprimible_pagina5.png",
            ],
        },
        {
            "id": "listas-verbos-lee",
            "title": "Listas de Materiales (Comas) y Banco de Verbos",
            "sesion": "LEE Sesiones 2 y 4 · Mié 02 y Mar 08 Dic",
            "campo": "LEE · Convenciones",
            "files": [
                "listas_materiales_y_verbos_lee_imprimible_pagina1.png",
                "listas_materiales_y_verbos_lee_imprimible_pagina2.png",
            ],
        },
        {
            "id": "esquema-papiroflexia",
            "title": "Esquema de Papiroflexia y Medición en cm",
            "sesion": "Sesión 4 (PP2) · Jue 03 Dic",
            "campo": "Saberes · PP2",
            "files": [
                "esquema_papiroflexia_y_medicion_pagina1.png",
            ],
        },
        {
            "id": "inclusion-discapacidad",
            "title": "Situaciones Escolares de Inclusión y Discapacidad",
            "sesion": "Fecha Cívica · Jue 03 Dic",
            "campo": "Ética · Inclusión",
            "files": [
                "inclusion_y_discapacidad_imprimible_pagina1.png",
            ],
        },
        {
            "id": "lectura-sesion3",
            "title": "Lectura 3: La historia de la piñata de siete picos",
            "sesion": "LEE Sesión 3 · Jue 03 / Vie 04 Dic",
            "campo": "LEE · Comprensión",
            "files": [
                "lectura_sesion3_imprimible_pagina1.png",
                "lectura_sesion3_imprimible_pagina2.png",
                "lectura_sesion3_imprimible_pagina3.png",
                "lectura_sesion3_imprimible_pagina4.png",
                "lectura_sesion3_imprimible_pagina5.png",
            ],
        },
        {
            "id": "medicion-pinata-comisiones",
            "title": "Medición de Piñata, Masa y Comisiones de Posada",
            "sesion": "Sesiones 6 y 8 (PP3) · Lun 07 y Mié 09 Dic",
            "campo": "Saberes y Ética · PP3",
            "files": [
                "medicion_pinata_y_comisiones_imprimible_pagina1.png",
                "medicion_pinata_y_comisiones_imprimible_pagina2.png",
            ],
        },
        {
            "id": "lectura-sesion5",
            "title": "Lectura 5: Las posadas en el barrio y el trabajo en equipo",
            "sesion": "LEE Sesión 5 · Mié 09 Dic",
            "campo": "LEE · Comprensión",
            "files": [
                "lectura_sesion5_imprimible_pagina1.png",
                "lectura_sesion5_imprimible_pagina2.png",
                "lectura_sesion5_imprimible_pagina3.png",
                "lectura_sesion5_imprimible_pagina4.png",
                "lectura_sesion5_imprimible_pagina5.png",
            ],
        },
        {
            "id": "problemas-suma-resta",
            "title": "Problemas Razonados de Suma, Resta y Presupuesto",
            "sesion": "Retos Matemáticos 5 y 6 · Mié 09 y Vie 11 Dic",
            "campo": "Pensamiento Matemático",
            "files": [
                "problemas_suma_resta_posada_imprimible_pagina1.png",
                "problemas_suma_resta_posada_imprimible_pagina2.png",
            ],
        },
        {
            "id": "cancionero-posada",
            "title": "Cancionero Tradicional de Posada y Piñata",
            "sesion": "LEE Sesión 6 · Mar 15 Dic",
            "campo": "LEE · Fluidez",
            "files": [
                "cancionero_posada_imprimible_pagina1.png",
            ],
        },
    ]

    result = []
    total_b = 0
    for g in grupos:
        pages = []
        for idx, fname in enumerate(g["files"], 1):
            src = P4_IMPRIMIBLES_SRC / fname
            if not src.exists():
                continue
            out_name = f"{g['id']}_p{idx}.webp"
            out_path = out_dir / out_name
            with Image.open(src) as im:
                im = im.convert("RGB")
                im.save(out_path, format="WEBP", quality=82, method=4)
            total_b += out_path.stat().st_size
            pages.append(f"imprimibles/proyecto-4/{out_name}")
        if pages:
            result.append({
                "id": g["id"],
                "title": g["title"],
                "sesion": g["sesion"],
                "campo": g["campo"],
                "pages": pages,
            })

    print(f"[OK] Imprimibles Proyecto 4: {sum(len(r['pages']) for r in result)} hojas | {total_b / (1024*1024):.1f} MB", flush=True)
    return result


def write_catalogs(books_meta, imprimibles_p4):
    data_dir = REPO_ROOT / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    (data_dir / "books.json").write_text(
        json.dumps({"grade": "3° Grado · Fase 4 (NEM)", "books": books_meta}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    proyectos = {
        "proyectos": [
            {
                "id": "proyecto-4",
                "numero": 4,
                "nombre": "Proyecto 4: Instructivos, juguetes reciclados y piñatas",
                "mes": "Diciembre 2026",
                "icono": "🪅",
                "color": "#f59e0b",
                "resumen": "Páginas oficiales preseleccionadas por sesión + hojas imprimibles proyectables del salón.",
                "selecciones": [
                    {
                        "sesion": "Sesión 2 · PP1 (Mar 01 Dic)",
                        "bloque": "PP1 · Instructivos",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 30,
                        "endPage": 35,
                        "tema": "Textos instructivos, tipos (Un gato de papel, Títere de calcetín, Lotería mexicana), verbos imperativo/infinitivo y Maraquitas"
                    },
                    {
                        "sesion": "Sesión 3 · PP1 (Mié 02 Dic)",
                        "bloque": "PP1 · Instructivos",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 33,
                        "endPage": 35,
                        "tema": "Importancia de los signos de puntuación y modelo gráfico Maraquitas"
                    },
                    {
                        "sesion": "LEE Sesión 2 (Mié 02 Dic)",
                        "bloque": "LEE · Convenciones",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 20,
                        "endPage": 21,
                        "tema": "Uso de la coma en enumeraciones (y pág. 29: El punto y aparte)"
                    },
                    {
                        "sesion": "Sesión 4 · PP2 (Jue 03 Dic)",
                        "bloque": "PP2 · Juguetes y Regla",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 109,
                        "endPage": 109,
                        "tema": "Longitud: largo, altura, regla graduada y flexómetro"
                    },
                    {
                        "sesion": "Sesión 4 · PP2 (Jue 03 Dic)",
                        "bloque": "PP2 · Juguetes y Regla",
                        "bookId": "proyectos-escolares",
                        "bookTitle": "Proyectos Escolares",
                        "startPage": 150,
                        "endPage": 151,
                        "tema": "Infografía de la regla graduada en cm y mm (Construyamos un carro para la escuela)"
                    },
                    {
                        "sesion": "PM Reto 3 (Jue 03 Dic)",
                        "bloque": "Pensamiento Matemático",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 155,
                        "endPage": 156,
                        "tema": "Conteo y Relación de orden: Unidad de millar, Centena, Decena y Unidad"
                    },
                    {
                        "sesion": "Fecha Cívica (Jue 03 Dic)",
                        "bloque": "Inclusión y Discapacidad",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 204,
                        "endPage": 205,
                        "tema": "Inclusión (y págs. 64-67: Tableros de comunicación)"
                    },
                    {
                        "sesion": "Fecha Cívica (Jue 03 Dic)",
                        "bloque": "Inclusión y Discapacidad",
                        "bookId": "multiples-lenguajes",
                        "bookTitle": "Múltiples Lenguajes",
                        "startPage": 172,
                        "endPage": 175,
                        "tema": "Diferentes, pero con actitud (inclusión en la escuela)"
                    },
                    {
                        "sesion": "Sesión 5 · PP2 (Vie 04 Dic)",
                        "bloque": "PP2 · Descripción Cronológica",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 16,
                        "endPage": 21,
                        "tema": "Descripción de hechos, Textos en orden cronológico y Uso de la coma"
                    },
                    {
                        "sesion": "Sesión 5 · PP2 (Vie 04 Dic)",
                        "bloque": "PP2 · Papel Reciclado",
                        "bookId": "multiples-lenguajes",
                        "bookTitle": "Múltiples Lenguajes",
                        "startPage": 18,
                        "endPage": 21,
                        "tema": "¿Hacemos papel reciclado en casa?"
                    },
                    {
                        "sesion": "Sesión 6 · PP3 (Lun 07 Dic)",
                        "bloque": "PP3 · Metro y Acuerdos",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 130,
                        "endPage": 130,
                        "tema": "Longitud (metro, centímetro, cinta métrica) y Masa (kilogramo, gramo)"
                    },
                    {
                        "sesion": "Sesión 6 · PP3 (Lun 07 Dic)",
                        "bloque": "PP3 · Metro y Acuerdos",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 202,
                        "endPage": 203,
                        "tema": "Colaboración (y pág. 212: Formas de organización)"
                    },
                    {
                        "sesion": "LEE Sesión 4 (Mar 08 Dic)",
                        "bloque": "LEE · Verbos",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 32,
                        "endPage": 33,
                        "tema": "Uso de los verbos en instructivos (imperativo e infinitivo -ar, -er, -ir)"
                    },
                    {
                        "sesion": "Sesión 8 · PP3 (Mié 09 Dic)",
                        "bloque": "PP3 · Masa y Balanza",
                        "bookId": "nuestros-saberes",
                        "bookTitle": "Nuestros saberes",
                        "startPage": 129,
                        "endPage": 130,
                        "tema": "Propiedades extensivas de los materiales y Masa (kg, g y balanza)"
                    },
                    {
                        "sesion": "Sesión 8 · PP3 (Mié 09 Dic)",
                        "bloque": "PP3 · Masa y Balanza",
                        "bookId": "multiples-lenguajes",
                        "bookTitle": "Múltiples Lenguajes",
                        "startPage": 37,
                        "endPage": 37,
                        "tema": "Reto visual: Balanza de platillos en equilibrio con kilogramos"
                    },
                    {
                        "sesion": "Sesión 8 · PP3 (Mié 09 Dic)",
                        "bloque": "PP3 · Organización Comunitaria",
                        "bookId": "proyectos-comunitarios",
                        "bookTitle": "Proyectos Comunitarios",
                        "startPage": 208,
                        "endPage": 217,
                        "tema": "La asamblea escolar (organización participativa)"
                    },
                    {
                        "sesion": "Sesión 8 · PP3 (Mié 09 Dic)",
                        "bloque": "PP3 · Organización Comunitaria",
                        "bookId": "proyectos-comunitarios",
                        "bookTitle": "Proyectos Comunitarios",
                        "startPage": 246,
                        "endPage": 259,
                        "tema": "Participamos por el bienestar (organización y colaboración comunitaria)"
                    },
                    {
                        "sesion": "PM Reto 5 (Mié 09 Dic)",
                        "bloque": "Pensamiento Matemático",
                        "bookId": "proyectos-comunitarios",
                        "bookTitle": "Proyectos Comunitarios",
                        "startPage": 109,
                        "endPage": 109,
                        "tema": "Cálculo de compras y gastos (proyecto ¡Ganar, ganar!)"
                    }
                ],
                "imprimibles": imprimibles_p4,
            }
        ]
    }

    (data_dir / "proyectos.json").write_text(
        json.dumps(proyectos, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print("[OK] Catálogos data/books.json y data/proyectos.json escritos.", flush=True)


if __name__ == "__main__":
    t_start = time.time()
    books_meta = build_books()
    imprimibles_p4 = build_imprimibles_p4()
    write_catalogs(books_meta, imprimibles_p4)
    print(f"\n[COMPLETADO] Todo listo en {time.time() - t_start:.1f}s")
