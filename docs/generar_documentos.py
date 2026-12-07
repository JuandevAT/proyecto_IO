"""Genera el documento académico actualizado (PDF vía Typst y DOCX vía python-docx)
con los nuevos precios: Mini D = 390 Bs, Pro = 780 Bs, Lite = 290 Bs.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DOCS_DIR = ROOT_DIR / "docs"
ASSETS_DIR = DOCS_DIR / "assets"

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from gran_m import default_payload, resolver_gran_m


def _fmt_miles(val: float | int) -> str:
    n = int(round(val))
    return f"{n:,}".replace(",", ".")


def _fmt_big_m_doc(s: str) -> str:
    """Formatea números con separador de miles estilo español sin alterar expresiones con M."""
    if "M" in s:
        return s.replace("-11600", "-11.600").replace("-50600", "-50.600")
    try:
        f = float(s)
        if f.is_integer():
            return _fmt_miles(int(f))
        return s
    except ValueError:
        return s


def build_svg_payback(res: dict) -> str:
    inv = res["resumen"]["inversion_total"]
    ing = res["resumen"]["ingreso_mensual"]
    pb = res["resumen"]["payback_meses"]
    dias = res["resumen"]["payback_dias"]
    flujo = res["flujo_12_meses"]

    w, h = 760, 420
    pad_l, pad_r, pad_t, pad_b = 85, 30, 50, 55
    pw = w - pad_l - pad_r
    ph = h - pad_t - pad_b

    y_min = -120000.0
    y_max = 360000.0

    def x_px(mes: float) -> float:
        return pad_l + (mes / 12.0) * pw

    def y_px(val: float) -> float:
        return pad_t + ((y_max - val) / (y_max - y_min)) * ph

    y_ticks = [-100000, 0, 100000, 200000, 300000]
    grid_lines = []
    for yt in y_ticks:
        yp = y_px(yt)
        grid_lines.append(
            f'<line x1="{pad_l}" y1="{yp:.1f}" x2="{w - pad_r}" y2="{yp:.1f}" '
            f'stroke="#d9e2ec" stroke-dasharray="3,3" stroke-width="1"/>'
        )
        grid_lines.append(
            f'<text x="{pad_l - 10}" y="{yp + 4:.1f}" text-anchor="end" '
            f'font-size="12" fill="#334155">{_fmt_miles(yt)}</text>'
        )

    for xm in range(0, 13, 2):
        xp = x_px(xm)
        grid_lines.append(
            f'<line x1="{xp:.1f}" y1="{pad_t}" x2="{xp:.1f}" y2="{h - pad_b}" '
            f'stroke="#e2e8f0" stroke-dasharray="3,3" stroke-width="1"/>'
        )
        grid_lines.append(
            f'<text x="{xp:.1f}" y="{h - pad_b + 20}" text-anchor="middle" '
            f'font-size="12" fill="#334155">{xm}</text>'
        )

    pts_str = " ".join(f"{x_px(p['mes']):.1f},{y_px(p['flujo_neto']):.1f}" for p in flujo)
    y0 = y_px(0)
    x_pb = x_px(pb)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Carlito, Liberation Sans, DejaVu Sans, sans-serif">
  <rect width="{w}" height="{h}" fill="#ffffff"/>
  <text x="{w/2}" y="22" text-anchor="middle" font-size="15" font-weight="bold" fill="#0f2a4a">
    Análisis de Retorno de Inversión (Payback) por Comisiones Transaccionales (1%)
  </text>
  <text x="{w/2}" y="40" text-anchor="middle" font-size="13" fill="#334155">
    Modelo de Terminales Parlantes SoundPay Bolivia
  </text>

  <rect x="{pad_l}" y="{pad_t}" width="{pw}" height="{ph}" fill="none" stroke="#94a3b8" stroke-width="1"/>
  {''.join(grid_lines)}

  <!-- Línea de Equilibrio y vertical Payback -->
  <line x1="{pad_l}" y1="{y0:.1f}" x2="{w - pad_r}" y2="{y0:.1f}" stroke="#c0392b" stroke-dasharray="6,4" stroke-width="1.8"/>
  <line x1="{x_pb:.1f}" y1="{pad_t}" x2="{x_pb:.1f}" y2="{h - pad_b}" stroke="#16a34a" stroke-dasharray="3,4" stroke-width="2"/>

  <!-- Curva de flujo -->
  <polyline fill="none" stroke="#1d4ed8" stroke-width="3" points="{pts_str}"/>

  <!-- Punto de equilibrio -->
  <circle cx="{x_pb:.1f}" cy="{y0:.1f}" r="6" fill="#16a34a" stroke="#064e3b" stroke-width="1.5"/>

  <!-- Leyenda superior izquierda -->
  <rect x="{pad_l + 12}" y="{pad_t + 10}" width="285" height="68" rx="5" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>
  <line x1="{pad_l + 24}" y1="{pad_t + 26}" x2="{pad_l + 50}" y2="{pad_t + 26}" stroke="#1d4ed8" stroke-width="3"/>
  <text x="{pad_l + 58}" y="{pad_t + 30}" font-size="11.5" fill="#1e293b">Flujo de Caja Neto Acumulado (Bs)</text>
  <line x1="{pad_l + 24}" y1="{pad_t + 45}" x2="{pad_l + 50}" y2="{pad_t + 45}" stroke="#c0392b" stroke-dasharray="6,4" stroke-width="1.8"/>
  <text x="{pad_l + 58}" y="{pad_t + 49}" font-size="11.5" fill="#1e293b">Punto de Equilibrio (Breakeven = 0 Bs)</text>
  <line x1="{pad_l + 24}" y1="{pad_t + 64}" x2="{pad_l + 50}" y2="{pad_t + 64}" stroke="#16a34a" stroke-dasharray="3,4" stroke-width="2"/>
  <text x="{pad_l + 58}" y="{pad_t + 68}" font-size="11.5" fill="#1e293b">Retorno de Inversión ({str(pb).replace('.', ',')} meses / ~{dias} días)</text>

  <!-- Caja callout de equilibrio -->
  <rect x="{x_pb + 42:.1f}" y="{y0 + 18:.1f}" width="230" height="58" rx="6" fill="#ecfdf5" stroke="#16a34a" stroke-width="1.5"/>
  <line x1="{x_pb + 42:.1f}" y1="{y0 + 38:.1f}" x2="{x_pb + 8:.1f}" y2="{y0 + 5:.1f}" stroke="#064e3b" stroke-width="2"/>
  <text x="{x_pb + 54:.1f}" y="{y0 + 36:.1f}" font-size="11.5" font-weight="bold" fill="#064e3b">Punto de Equilibrio:</text>
  <text x="{x_pb + 54:.1f}" y="{y0 + 51:.1f}" font-size="11.5" fill="#064e3b">{str(pb).replace('.', ',')} meses ({dias} días)</text>
  <text x="{x_pb + 54:.1f}" y="{y0 + 66:.1f}" font-size="11.5" fill="#064e3b">Inversión recuperada: {_fmt_miles(inv)} Bs</text>

  <!-- Etiquetas de ejes -->
  <text x="{w/2}" y="{h - 10}" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1e293b">Meses de Operación Nacional</text>
  <text x="20" y="{h/2}" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1e293b" transform="rotate(-90 20 {h/2})">Beneficio Neto Acumulado (Bolivianos - Bs)</text>
</svg>"""


def build_svg_comparativa(res: dict) -> str:
    items = res["comparativa_unitaria"]
    w, h = 760, 420
    pad_l, pad_r, pad_t, pad_b = 70, 30, 56, 55
    pw = w - pad_l - pad_r
    ph = h - pad_t - pad_b
    y_max = 900.0

    def y_px(val: float) -> float:
        return pad_t + ((y_max - val) / y_max) * ph

    grid = []
    for yt in range(0, 901, 100):
        yp = y_px(yt)
        grid.append(
            f'<line x1="{pad_l}" y1="{yp:.1f}" x2="{w - pad_r}" y2="{yp:.1f}" '
            f'stroke="#e2e8f0" stroke-dasharray="3,3" stroke-width="1"/>'
        )
        grid.append(
            f'<text x="{pad_l - 10}" y="{yp + 4:.1f}" text-anchor="end" font-size="12" fill="#334155">{yt}</text>'
        )

    series = [
        ("costo_hardware", "Costo de Hardware (Bs)", "#0f2a4a"),
        ("costo_envio", "Envío Gratuito Absorbido (Bs)", "#b91c1c"),
        ("comision_mensual", "Comisión Mensual 1% (Bs/mes)", "#1b8a78"),
    ]

    bars = []
    group_w = pw / len(items)
    bar_w = 56
    gap = 6
    for idx, item in enumerate(items):
        cx = pad_l + group_w * idx + group_w / 2
        start_x = cx - (3 * bar_w + 2 * gap) / 2
        for s_idx, (key, _, color) in enumerate(series):
            val = item[key]
            bx = start_x + s_idx * (bar_w + gap)
            by = y_px(val)
            bh = pad_t + ph - by
            bars.append(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" fill="{color}"/>')
            bars.append(
                f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" '
                f'font-size="11.5" font-weight="bold" fill="#1e293b">{int(val)} Bs</text>'
            )
        bars.append(
            f'<text x="{cx:.1f}" y="{h - pad_b + 22}" text-anchor="middle" '
            f'font-size="12.5" font-weight="bold" fill="#0f2a4a">{item["nombre"]}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Carlito, Liberation Sans, DejaVu Sans, sans-serif">
  <rect width="{w}" height="{h}" fill="#ffffff"/>
  <text x="{w/2}" y="22" text-anchor="middle" font-size="15" font-weight="bold" fill="#0f2a4a">
    Comparativa de Costos Unitarios vs. Recaudación Transaccional Mensual (1%)
  </text>
  <text x="{w/2}" y="40" text-anchor="middle" font-size="13" fill="#334155">
    por Dispositivo Parlante
  </text>

  <rect x="{pad_l}" y="{pad_t}" width="{pw}" height="{ph}" fill="none" stroke="#94a3b8" stroke-width="1"/>
  {''.join(grid)}
  {''.join(bars)}

  <!-- Leyenda superior izquierda -->
  <rect x="{pad_l + 12}" y="{pad_t + 10}" width="225" height="68" rx="5" fill="#ffffff" fill-opacity="0.95" stroke="#cbd5e1"/>
  <rect x="{pad_l + 22}" y="{pad_t + 20}" width="18" height="10" fill="#0f2a4a"/>
  <text x="{pad_l + 48}" y="{pad_t + 29}" font-size="11.5" fill="#1e293b">Costo de Hardware (Bs)</text>
  <rect x="{pad_l + 22}" y="{pad_t + 39}" width="18" height="10" fill="#b91c1c"/>
  <text x="{pad_l + 48}" y="{pad_t + 48}" font-size="11.5" fill="#1e293b">Envío Gratuito Absorbido (Bs)</text>
  <rect x="{pad_l + 22}" y="{pad_t + 58}" width="18" height="10" fill="#1b8a78"/>
  <text x="{pad_l + 48}" y="{pad_t + 67}" font-size="11.5" fill="#1e293b">Comisión Mensual 1% (Bs/mes)</text>

  <text x="20" y="{h/2}" text-anchor="middle" font-size="12.5" font-weight="bold" fill="#1e293b" transform="rotate(-90 20 {h/2})">Monto en Bolivianos (Bs)</text>
</svg>"""


def build_typst_source(res: dict) -> str:
    iters = res["iteraciones"]
    r = res["resumen"]

    def render_typst_tableau(it: dict) -> str:
        cols = ["Base"] + it["columnas"]
        header = ", ".join(f"[*{c}*]" for c in cols)
        z_cells = ["[*Z*]"] + [f"[*{_fmt_big_m_doc(v)}*]" for v in it["fila_z"]]
        rows_str = [f"  {', '.join(z_cells)},"]
        for f in it["filas"]:
            row_cells = [f"[*{f['base']}*]"] + [f"[{_fmt_big_m_doc(v)}]" for v in f["valores"]]
            rows_str.append(f"  {', '.join(row_cells)},")

        return (
            "#block(breakable: false)[\n"
            "#show table.cell.where(y: 0): set text(fill: white, weight: \"bold\", size: 8.8pt)\n"
            "#table(\n"
            f"  columns: ({', '.join(['auto'] * len(cols))}),\n"
            "  align: center + horizon,\n"
            "  stroke: 0.6pt + rgb(\"#94a3b8\"),\n"
            "  fill: (x, y) => if y == 0 { rgb(\"#0f2a4a\") } else if y == 1 { rgb(\"#e8eff7\") } else { white },\n"
            "  inset: 4.5pt,\n"
            f"  table.header({header}),\n"
            + "\n".join(rows_str)
            + "\n)\n"
            "]"
        )

    t0 = render_typst_tableau(iters[0])
    t1 = render_typst_tableau(iters[1])
    t2 = render_typst_tableau(iters[2])
    t3 = render_typst_tableau(iters[3])

    return f"""#set page(
  paper: "us-letter",
  margin: (top: 2.2cm, bottom: 2.1cm, left: 2.2cm, right: 2.2cm),
  header: context {{
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt, fill: rgb("#64748b"))
      #align(right)[UNIVERSIDAD BOLIVIANA DE INFORMÁTICA | INVESTIGACIÓN OPERATIVA]
    ]
  }},
  footer: context {{
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt, fill: rgb("#64748b"))
      #align(center)[Optimización de Costos SoundPay Bolivia (Método de la Gran M) — Página #counter(page).display()]
    ]
  }}
)

#set text(font: ("Carlito", "Liberation Sans", "DejaVu Sans"), size: 10.5pt, lang: "es", fill: rgb("#1e293b"))
#set par(justify: true, leading: 0.7em)

#let navy = rgb("#0f2a4a")
#let gold = rgb("#b47b11")
#let boxbg = rgb("#eef3f9")

#show heading.where(level: 1): it => {{
  v(0.7em)
  text(size: 12.5pt, weight: "bold", fill: navy)[#it]
  v(0.25em)
}}

#show heading.where(level: 2): it => {{
  v(0.5em)
  text(size: 11pt, weight: "bold", fill: rgb("#1e293b"))[#it]
  v(0.15em)
}}

// ======================== PORTADA ========================
#align(center)[
  #v(0.4cm)
  #text(size: 16pt, weight: "bold", fill: navy)[UNIVERSIDAD BOLIVIANA DE INFORMÁTICA]
  #v(0.2cm)
  #text(size: 13pt, weight: "bold", fill: gold)[CARRERA DE INGENIERÍA DE SISTEMAS]
  #v(0.5cm)
  #image("assets/ubi-000.png", width: 7.2cm)
  #v(0.6cm)
  #block(fill: navy, inset: (x: 16pt, y: 14pt), width: 100%)[
    #set align(center)
    #text(size: 10.5pt, weight: "bold", fill: rgb("#f3c14b"))[PROYECTO ACADÉMICO DE INVESTIGACIÓN OPERATIVA]
    #v(0.25cm)
    #text(size: 12.5pt, weight: "bold", fill: white)[
      OPTIMIZACIÓN DE COSTOS DE APROVISIONAMIENTO Y DISTRIBUCIÓN NACIONAL DE TERMINALES DE PAGO AUDIBLE UTILIZANDO EL MÉTODO DE LA GRAN M
    ]
  ]
  #v(0.9cm)
  #table(
    columns: (32%, 68%),
    align: (left, left),
    stroke: 0.6pt + rgb("#cbd5e1"),
    inset: 7pt,
    fill: (x, y) => if calc.odd(y) {{ rgb("#f8fafc") }} else {{ white }},
    [*MATERIA:*], [INVESTIGACIÓN OPERATIVA],
    [*DOCENTE:*], [LIC. ERIKA JHANNETH SEGALES LISME],
    [*ESTUDIANTES:*], [BEYMAR GONZALO GARCIA QUIROGA \\ JUAN JOSE AÑAGUAYA TICONA],
    [*GESTIÓN:*], [2026],
  )
]

#pagebreak()

// ======================== ÍNDICE GENERAL ========================
#align(center)[
  #text(size: 13pt, weight: "bold", fill: navy)[ÍNDICE GENERAL]
]
#v(0.3cm)
#outline(title: none, indent: 1.4em, depth: 2)

#pagebreak()

// ======================== 1. INTRODUCCIÓN ========================
= 1. INTRODUCCIÓN

En los últimos años, el cobro mediante códigos QR (a través del sistema SIMPLE regulado por el Banco Central de Bolivia y la ASFI) se ha vuelto una costumbre diaria en casi cualquier negocio del país. Hoy en día es normal pagar con el celular en supermercados, farmacias, tiendas de barrio, puestos de comida e incluso en el transporte público. Sin embargo, junto con esta facilidad apareció un problema bastante serio para los comerciantes: las estafas con comprobantes falsos o capturas de pantalla editadas. En horas de mucho movimiento, quien atiende la caja no siempre puede frenar la fila para entrar a su aplicación bancaria y confirmar si el dinero realmente ingresó a su cuenta, lo que termina provocando pérdidas económicas y desconfianza.

Para resolver este problema en el día a día del comerciante, la empresa boliviana 'SoundPay Bolivia' ofrece una solución práctica basada en terminales parlantes inteligentes (conocidas como 'Soundbox'). Estos dispositivos llevan un chip 4G y conexión WiFi, y emiten una confirmación en voz alta y en español (por ejemplo: '¡Pago recibido: 50 bolivianos!') en el mismo segundo en que la pasarela verifica la transacción. De este modo, el vendedor escucha el aviso sin soltar la mercadería y sin perder tiempo revisando el teléfono del cliente.

La empresa cuenta con tres modelos de parlantes: Mini D (a 390 Bs), Pro (a 780 Bs) y Lite (a 290 Bs). Su modelo de negocio se basa en cobrar una comisión del 1% por cada pago que se procesa a través del dispositivo, y además realiza los envíos a los 9 departamentos de Bolivia sin ningún costo adicional para el comerciante. Como la empresa debe cumplir con contratos de entrega en todo el país sin exceder las horas de trabajo de su taller técnico ni su presupuesto de envíos, el presente proyecto utiliza la Investigación Operativa y el Método de la Gran M para determinar exactamente cuántos equipos de cada modelo deben prepararse y enviarse al mes, minimizando los costos de aprovisionamiento de manera eficiente.

= 2. PLANTEAMIENTO DEL PROBLEMA

== 2.1. Identificación y Descripción de la Problemática

El crecimiento acelerado de los pagos digitales en Bolivia ha generado una alta demanda de terminales de confirmación audible por parte de comercios minoristas, restaurantes y cadenas comerciales. Para captar mercado rápidamente, la empresa SoundPay Bolivia opera bajo una estrategia comercial agresiva: asume el 100% del costo de envío nacional (30 Bs por unidad a cualquiera de los 9 departamentos) y recupera su inversión mediante una comisión transaccional del 1% sobre las ventas cobradas por cada dispositivo.

No obstante, la gestión empírica del aprovisionamiento y despacho mensual presenta un conflicto operativo y financiero crítico:

- *Compromisos comerciales mínimos:* La empresa tiene contratos vigentes que le exigen abastecer mensualmente una cuota mínima de cada línea de producto (100 unidades Mini D, 60 Pro y 40 Lite) para no perder presencia de marca frente a la competencia.
- *Limitación de capacidad técnica:* Cada equipo requiere un proceso previo de flasheo de voz en español, vinculación de chip 4G y pruebas de calidad en el taller técnico, el cual cuenta con un límite estricto de 250 horas mensuales de mano de obra.
- *Restricción presupuestaria de logística:* Al ofrecer envío gratuito a nivel nacional, el departamento financiero ha establecido un techo máximo de 7.500 Bs mensuales destinados exclusivamente a encomiendas y transporte interdepartamental.

Si la empresa adquiere y configura lotes de equipos sin un criterio matemático de optimización, corre el riesgo de incurrir en sobrecostos de adquisición, saturar la capacidad de su taller técnico o agotar el presupuesto de envíos antes de cumplir con las entregas pactadas en los nueve departamentos.

== 2.2. Formulación del Problema

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Pregunta Central de Investigación Operativa:* \\
  ¿Cuál es la cantidad óptima de terminales de pago audible (SoundBox Mini D, Pro y Lite) que debe aprovisionar, configurar y distribuir mensualmente la empresa SoundPay Bolivia, de manera que se minimicen los costos totales de adquisición, cumpliendo estrictamente con las cuotas mínimas de demanda nacional y respetando las restricciones de capacidad del taller técnico y presupuesto de envíos gratuitos?
]

= 3. OBJETIVOS DEL PROYECTO

== 3.1. Objetivo General

Determinar el plan óptimo de aprovisionamiento, configuración técnica y distribución mensual de terminales de pago audible (Soundbox) para la empresa SoundPay Bolivia, minimizando los costos totales de adquisición y logística mediante el Método de la Gran M en programación lineal, asegurando el cumplimiento de las metas comerciales a nivel nacional y respetando la capacidad técnica disponible.

== 3.2. Objetivos Específicos

- *1. Caracterización de los Equipos:* Detallar las características técnicas y los costos de los tres modelos de parlantes (Mini D a 390 Bs, Pro a 780 Bs y Lite a 290 Bs), identificando a qué tipo de comerciante va dirigido cada uno y cuánto tiempo toma configurarlos en taller.
- *2. Formulación Matemática:* Plantear el modelo matemático con su función objetivo y sus restricciones operativas: cuotas mínimas de entrega a nivel nacional, horas de mano de obra en laboratorio y presupuesto para absorber los envíos gratuitos a todo el país.
- *3. Resolución Simplex Gran M:* Resolver el problema paso a paso aplicando el algoritmo Simplex con el Método de la Gran M, explicando de forma clara cada tabla, el porqué de las variables que entran y salen, y las operaciones entre filas.
- *4. Análisis Financiero de la Comisión:* Evaluar la rentabilidad del negocio a partir del cobro de la comisión del 1% sobre los cobros procesados, calculando el tiempo exacto en que la empresa recupera el dinero invertido en equipos y envíos.

= 4. JUSTIFICACIÓN Y ALCANCE

== 4.1. Justificación del Proyecto

El desarrollo de este proyecto se justifica por razones prácticas, metodológicas, económicas y sociales directamente ligadas a la realidad del comercio boliviano:

- *Justificación Práctica y Operativa:* Comprar y enviar equipos tecnológicos sin una planificación matemática suele terminar en dos errores clásicos: quedarse sin stock del modelo más pedido o gastar de más en envíos desordenados al interior del país. Aplicar programación lineal permite a la empresa saber con números exactos cuánto pedir y cuánto armar cada mes, cuidando el capital de trabajo.
- *Justificación Metodológica:* En la materia de Investigación Operativa estudiamos que cuando un problema tiene metas mínimas que cumplir (restricciones de mayor o igual, $≥$), no se puede comenzar el Simplex de forma directa porque el origen no es factible. El Método de la Gran M es la técnica adecuada para introducir variables artificiales penalizadas ($+M$) y encontrar la solución óptima sin complicaciones.
- *Justificación Económica:* La empresa asume una política atractiva pero costosa: enviar los equipos gratis a cualquier rincón de Bolivia (costo promedio de 30 Bs por encomienda). Para que esto sea rentable, los ingresos provenientes del 1% de comisión por cada pago deben cubrir y superar los costos de hardware y transporte. Con este estudio demostramos que la inversión se recupera en menos de tres meses ({r['payback_dias']} días).
- *Justificación Social:* En mercados como el Rodríguez o la Uyustus en La Paz, ferias de El Alto o negocios en Santa Cruz y Cochabamba, la gente trabaja a ritmo acelerado. El parlante le da al comerciante la tranquilidad de escuchar 'pago confirmado' sin tener que desatender su puesto ni arriesgarse a que le muestren una captura adulterada.

== 4.2. Alcance y Modelos de Parlantes (Soundbox)

El proyecto contempla la distribución mensual a los nueve departamentos del país (La Paz, Santa Cruz, Cochabamba, Oruro, Potosí, Tarija, Chuquisaca, Beni y Pando), trabajando con tres modelos diseñados para distintas necesidades:

- *Línea Mini D ($x_1$):* Equipo compacto con batería de larga duración (hasta 3 días continuos de trabajo) y chip 4G. Pensado para puestos de comida rápida, quioscos, comerciantes gremiales y transporte urbano. Costo unitario: *390 Bs*.
- *Línea Pro ($x_2$):* Parlante de mostrador con pantalla LCD frontal (muestra el monto cobrado y el código QR dinámico), parlante reforzado de 5W y conexión dual 4G/WiFi. Pensado para pensiones, restaurantes, farmacias y tiendas de barrio. Costo unitario: *780 Bs*.
- *Línea Lite ($x_3$):* Dispositivo de alta rotación para negocios con atención continua y múltiples cajas, equipado con procesador rápido, pantalla a color y parlante estéreo de 8W con cancelación de ruido ambiental. Pensado para minimarkets, ferreterías grandes y cadenas de tiendas. Costo unitario: *290 Bs*.

= 5. MARCO METODOLÓGICO (MÉTODO DE LA GRAN M)

== 5.1. Fundamentos de la Programación Lineal y el Algoritmo Simplex

La Programación Lineal es un método matemático que permite encontrar la mejor manera de repartir recursos limitados entre distintas actividades que compiten entre sí. El Algoritmo Simplex, creado por George Dantzig en 1947, resuelve estos modelos analizando de forma ordenada los vértices de la región de soluciones posibles hasta dar con el punto exacto donde se logra la máxima ganancia o el menor costo posible.

== 5.2. Tratamiento de Restricciones Mixtas y Variables Artificiales

En los problemas donde buscamos minimizar costos y tenemos cuotas mínimas obligatorias (restricciones con signo $≥$), el punto de partida común (hacer todas las variables cero) no nos sirve porque violaría las metas mínimas. Para arrancar el algoritmo de todas formas, se utiliza el Método de la Gran M (desarrollado por Charnes en 1952), que funciona mediante tres conceptos clave:

- *1. Variables de exceso ($s_i$):* Se restan en cada restricción de tipo $≥$ para medir cuánto se supera la cuota mínima establecida.
- *2. Variables artificiales ($A_i$):* Variables ficticias que se suman temporalmente a las restricciones de tipo $≥$ para construir una matriz identidad inicial que permita iniciar la tabla Simplex.
- *3. Penalización con la Gran M ($+M$):* Para que estas variables ficticias no aparezcan en la respuesta final, se les asigna un costo castigo exageradamente alto ($+M$) en la función objetivo. Como el algoritmo busca minimizar costos, se ve obligado a eliminar estas variables artificiales en las primeras vueltas, logrando que valgan cero al final.

== 5.3. Criterio de Selección de Filas y Columnas en Minimización

Para pasar de una tabla a la siguiente, se siguen dos reglas sencillas:

- *¿Quién entra?* Entra la variable que tenga el número más negativo en la fila Z (la que más ayuda a bajar el costo total).
- *¿Quién sale?* Se divide cada valor de la columna de solución (RHS) entre los números positivos de la columna que entra ($θ_i = b_i / a_(i j)$). La fila que dé el resultado más pequeño nos indica qué variable debe salir de la base, evitando que alguna variable se vuelva negativa.

= 6. FORMULACIÓN DEL MODELO MATEMÁTICO

== 6.1. Variables de Decisión

- *$x_1$:* Cantidad de parlantes modelo Mini D a preparar y distribuir en el mes a nivel nacional.
- *$x_2$:* Cantidad de parlantes modelo Pro a preparar y distribuir en el mes a nivel nacional.
- *$x_3$:* Cantidad de parlantes modelo Lite a preparar y distribuir en el mes a nivel nacional.

== 6.2. Parámetros Técnicos y Económicos (Equipos, Comisión y Logística)

A partir de los acuerdos comerciales de la empresa, el tiempo real de flasheo de audio en taller y los costos de envío, se resumen los siguientes datos de trabajo:

#block(breakable: false)[
#show table.cell.where(y: 0): set text(fill: white, weight: "bold", size: 9pt)
#table(
  columns: (20%, 8%, 14%, 17%, 14%, 14%, 13%),
  align: center + horizon,
  stroke: 0.6pt + rgb("#94a3b8"),
  fill: (x, y) => if y == 0 {{ navy }} else if calc.odd(y) {{ rgb("#f8fafc") }} else {{ white }},
  inset: 6pt,
  table.header([*Modelo de Parlante*], [*Var.*], [*Costo Base (Bs)*], [*Tiempo Taller*], [*Meta Mínima Mes*], [*Cobros Mes Est.*], [*Comisión 1% Mes*]),
  [*SoundBox Mini D*], [$x_1$], [390 Bs], [0.5 h (30 min)], [100 unid.], [8.000 Bs], [80 Bs/mes],
  [*SoundBox Pro*], [$x_2$], [780 Bs], [1.0 h (60 min)], [60 unid.], [18.000 Bs], [180 Bs/mes],
  [*SoundBox Lite*], [$x_3$], [290 Bs], [2.0 h (120 min)], [40 unid.], [45.000 Bs], [450 Bs/mes],
)
]

== 6.3. Modelo Canónico de Optimización

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Función Objetivo:* *Min Z = 390 $x_1$ + 780 $x_2$ + 290 $x_3$* \\
  Sujeto a las restricciones: \\
  1) Cuota mínima Mini D: #h(1.2em) $x_1 ≥ 100$ \\
  2) Cuota mínima Pro: #h(2.0em) $x_2 ≥ 60$ \\
  3) Cuota mínima Lite: #h(1.9em) $x_3 ≥ 40$ \\
  4) Capacidad del taller técnico: #h(0.6em) $0.5 x_1 + 1.0 x_2 + 2.0 x_3 ≤ 250$ \\
  5) Presupuesto envíos gratuitos: #h(0.5em) $30 x_1 + 30 x_2 + 30 x_3 ≤ 7.500$ \\
  6) No negatividad: #h(2.5em) $x_1, x_2, x_3 ≥ 0$
]

= 7. RESOLUCIÓN ALGEBRAICA PASO A PASO (MÉTODO DE LA GRAN M)

== 7.1. Estandarización del Sistema

Para pasar las desigualdades a ecuaciones exactas, restamos variables de exceso ($s_1, s_2, s_3$) y sumamos variables artificiales ($A_1, A_2, A_3$) en las tres primeras restricciones. En las dos últimas (de tipo $≤$), simplemente sumamos variables de holgura ($s_4, s_5$):

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Min Z = 390 $x_1$ + 780 $x_2$ + 290 $x_3$ + 0 $s_1$ + 0 $s_2$ + 0 $s_3$ + 0 $s_4$ + 0 $s_5$ + M $A_1$ + M $A_2$ + M $A_3$* \\
  Despejando variables artificiales: $A_1 = 100 - x_1 + s_1$ ; $A_2 = 60 - x_2 + s_2$ ; $A_3 = 40 - x_3 + s_3$ \\
  Sustituyendo en Z, el valor inicial de la columna de solución (RHS) resulta en: *-200M*
]

== 7.2. Tabla Simplex Inicial (Paso 0)

{t0}

- *¿Quién entra?:* Revisamos la fila Z. Como $M$ es un número muy grande, $290 - M$ es el valor más negativo de todos (frente a $390 - M$ y $780 - M$). Por lo tanto, entra *$x_3$* (modelo Lite).
- *¿Quién sale?:* Dividimos la columna de solución entre los valores positivos de $x_3$: para $A_3$ tenemos $40/1 = 40$; para $s_4$ tenemos $250/2 = 125$; y para $s_5$ tenemos $7500/30 = 250$. El menor resultado es 40, así que sale la variable artificial *$A_3$*. El pivote es 1.
- *Operaciones de fila:* `F_x3 = F_A3` | `F_Z = F_Z - (290 - M) F_x3` | `F_s4 = F_s4 - 2 F_x3` | `F_s5 = F_s5 - 30 F_x3`.

== 7.3. Iteración 1: Entrada de $x_3$ y Salida de $A_3$

{t1}

- *Estado y criterio de selección:* Al ingresar $x_3$ a la base, logramos sacar la variable artificial $A_3$, y el castigo de $M$ en la solución baja de $-200M$ a $-160M$. En la fila Z quedan dos coeficientes negativos: $390 - M$ (en $x_1$) y $780 - M$ (en $x_2$). El más negativo es $390 - M$, por lo que entra *$x_1$*.
- *¿Quién sale?:* Dividimos cocientes en la columna $x_1$: en $A_1$ da $100/1 = 100$ (el menor); en $s_4$ da $170/0.5 = 340$; y en $s_5$ da $6300/30 = 210$. Sale la variable artificial *$A_1$* con pivote 1.
- *Operaciones de fila:* `F_x1 = F_A1` | `F_Z = F_Z - (390 - M) F_x1` | `F_s4 = F_s4 - 0.5 F_x1` | `F_s5 = F_s5 - 30 F_x1`.

== 7.4. Iteración 2: Entrada de $x_1$ y Salida de $A_1$

{t2}

- *Criterio de selección:* Entra *$x_2$* (único valor negativo en Z: $780 - M$). Dividimos cocientes en la columna $x_2$: en $A_2$ da $60/1 = 60$ (el menor); en $s_4$ da $120/1 = 120$; y en $s_5$ da $3300/30 = 110$. Sale la última variable artificial *$A_2$* con pivote 1.
- *Operaciones de fila:* `F_x2 = F_A2` | `F_Z = F_Z - (780 - M) F_x2` | `F_s4 = F_s4 - 1 F_x2` | `F_s5 = F_s5 - 30 F_x2`.

== 7.5. Iteración 3: Entrada de $x_2$ y Salida de $A_2$ (Tabla Óptima Final)

{t3}

- *Verificación de Optimalidad:* Si revisamos la fila Z, todos los coeficientes de las variables reales y de holgura son positivos o cero ($s_1 = 390, s_2 = 780, s_3 = 290, s_4 = 0, s_5 = 0$). Además, las columnas artificiales también son positivas para cualquier $M > 780$ ($M - 390, M - 780, M - 290$). Como ya no hay números negativos y todas las variables artificiales salieron de la base (valen cero), hemos alcanzado la solución óptima del problema.

= 8. ANÁLISIS DE RESULTADOS

== 8.1. Plan Óptimo de Distribución Mensual

Leyendo directamente la columna de solución de la tabla final, la empresa debe preparar y distribuir mensualmente:

- *SoundBox Mini D ($x_1^*$):* 100 equipos al mes a nivel nacional.
- *SoundBox Pro ($x_2^*$):* 60 equipos al mes a nivel nacional.
- *SoundBox Lite ($x_3^*$):* 40 equipos al mes a nivel nacional.
- *Total de parlantes distribuidos en el país:* Exactamente 200 equipos al mes.

== 8.2. Costo Total de Aprovisionamiento

El costo mínimo mensual para adquirir este lote de 200 equipos es de *Z\\* = 97.400 Bs*:

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Z\\* = 390(100) + 780(60) + 290(40) = 39.000 + 46.800 + 11.600 = 97.400 Bs*
]

== 8.3. Capacidad del Taller y Presupuesto Sobrante (Holguras)

- *Horas libres en taller ($s_4$):* Configurar los 200 equipos toma $0.5(100) + 1.0(60) + 2.0(40) = 190$ horas de trabajo. Como el taller dispone de 250 horas al mes, sobra una holgura de *$s_4 = 60$ horas libres*, ideales para dar soporte técnico, atender garantías o realizar mantenimiento.
- *Presupuesto de envíos no gastado ($s_5$):* Enviar los 200 equipos a todo el país cuesta 30 Bs por unidad, sumando 6.000 Bs. Frente al presupuesto asignado de 7.500 Bs, sobra una holgura de *$s_5 = 1.500$ Bs* sin gastar, lo que sirve como colchón ante cualquier variación en la tarifa del courier.

== 8.4. Análisis de Sensibilidad y Precios Sombra

Los valores que quedaron en la fila Z para las variables de exceso ($s_1, s_2, s_3$) nos muestran el costo marginal:

- Si la empresa decide entregar 1 Mini D adicional, el costo sube exactamente en *390 Bs*.
- Si se decide entregar 1 Pro adicional, el costo sube en *780 Bs*.
- Si se decide entregar 1 Lite adicional, el costo sube en *290 Bs*.

== 8.5. Evaluación Financiera y Retorno por el 1% de Comisión

Al sumar la compra de equipos (97.400 Bs) y el costo de enviarlos gratis a todo el país (6.000 Bs), la inversión inicial totaliza *103.400 Bs*. Por otro lado, cada modelo genera ingresos mensuales recurrentes gracias al cobro del 1% de comisión sobre los pagos procesados:

- 100 Mini D $×$ (8.000 Bs en cobros $×$ 1%) = *8.000 Bs al mes*.
- 60 Pro $×$ (18.000 Bs en cobros $×$ 1%) = *10.800 Bs al mes*.
- 40 Lite $×$ (45.000 Bs en cobros $×$ 1%) = *18.000 Bs al mes*.

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Ingreso mensual total por comisiones: 36.800 Bs/mes* \\
  *Tiempo de recuperación (Payback):* 103.400 Bs / 36.800 Bs/mes = *2,81 meses (≈ 84 días)*
]

En menos de tres meses, la empresa recupera todo lo invertido en hardware y fletes, y a partir del cuarto mes genera un flujo neto acumulado positivo de 36.800 Bs mensuales por comisiones.

#pagebreak()

= ANEXO GRÁFICO: CURVAS DE RECUPERACIÓN Y COMPARATIVA DE COSTOS

#align(center)[
  #image("assets/figura1_payback.svg", width: 92%)
  #text(size: 9.5pt, style: "italic", fill: rgb("#475569"))[
    Figura 1: Curva de Recuperación de la Inversión (Punto de Equilibrio a los 2,81 meses).
  ]
  #v(0.5cm)
  #image("assets/figura2_comparativa.svg", width: 92%)
  #text(size: 9.5pt, style: "italic", fill: rgb("#475569"))[
    Figura 2: Comparativa entre Costo del Equipo y Ganancia Mensual por el 1% de Comisión.
  ]
]

#pagebreak()

= 9. CONCLUSIONES Y RECOMENDACIONES

== 9.1. Conclusiones

- *1. Eficacia del Método Matemático:* El Método de la Gran M funcionó con total precisión, eliminando las tres variables artificiales ($A_1 = A_2 = A_3 = 0$) en tres iteraciones (ingresando primero $x_3$, luego $x_1$ y finalmente $x_2$), lo que confirma que el plan propuesto es matemáticamente factible y óptimo.
- *2. Plan de Entrega Balanceado:* Distribuir exactamente 100 Mini D, 60 Pro y 40 Lite le permite a la empresa gastar lo estrictamente necesario (97.400 Bs en equipos), cumpliendo con todas las entregas comprometidas sin saturar el almacén con mercadería parada.
- *3. Viabilidad de los Envíos Gratis:* Ofrecer envíos sin costo a los nueve departamentos resulta totalmente viable para el negocio, ya que solo demanda 6.000 Bs de los 7.500 Bs que se tenían presupuestados, dejando 1.500 Bs libres de margen.
- *4. Gran Rentabilidad del 1%:* Cobrar el 1% de comisión es el verdadero motor del proyecto: permite recuperar toda la inversión inicial (103.400 Bs) en 84 días (2,81 meses), generando a partir de ahí un ingreso mensual recurrente de 36.800 Bs.

== 9.2. Recomendaciones

- *1. Impulsar el Modelo Lite en Comercios Grandes:* Conviene impulsar con fuerza el modelo Lite ($x_3$) en farmacias grandes, cadenas y supermercados, ya que cuesta solo 290 Bs, deja 450 Bs al mes en comisiones y se paga solo en menos de un mes.
- *2. Aprovechar el Tiempo Libre en Taller:* Se sugiere aprovechar las 60 horas que sobran en el taller técnico para dar soporte posventa a los clientes y mantener actualizados los sistemas de los parlantes.
- *3. Convenios de Encomiendas:* Gestionar convenios por volumen con empresas de transporte o courier para abaratar aún más el costo de envío a ciudades intermedias y provincias.
- *4. Seguimiento Periódico:* Revisar cada tres meses los números reales de cobros que pasan por los parlantes para ir ajustando las metas del modelo según crezca el negocio.

= 10. BIBLIOGRAFÍA

- Bazaraa, M. S., Jarvis, J. J., & Sherali, H. D. (2010). *Programación lineal y flujo en redes* (4.ª ed.). John Wiley & Sons.
- Chase, R. B., & Jacobs, F. R. (2018). *Administración de operaciones: Producción y cadena de suministros* (15.ª ed.). McGraw-Hill Education.
- Heizer, J., Render, B., & Munson, C. (2020). *Principios de administración de operaciones* (11.ª ed.). Pearson Educación.
- Hillier, F. S., & Lieberman, G. J. (2015). *Introducción a la investigación de operaciones* (10.ª ed.). McGraw-Hill Interamericana.
- Render, B., Stair, R. M., & Hanna, M. E. (2016). *Métodos cuantitativos para los negocios* (12.ª ed.). Pearson Educación.
- Taha, H. A. (2017). *Investigación de operaciones* (10.ª ed.). Pearson Educación.
- Winston, W. L. (2004). *Investigación de operaciones: Aplicaciones y algoritmos* (4.ª ed.). Thomson Learning.
"""


def svg_to_png(svg_path: Path, png_prefix: Path) -> Path:
    """Convierte un SVG a PNG de alta resolución usando Typst + pdftoppm."""
    tmp_typ = svg_path.with_suffix(".tmp.typ")
    tmp_pdf = svg_path.with_suffix(".tmp.pdf")
    tmp_typ.write_text(
        f'#set page(width: auto, height: auto, margin: 4pt)\n#image("{svg_path.name}")\n',
        encoding="utf-8",
    )
    subprocess.run(["typst", "compile", str(tmp_typ), str(tmp_pdf)], check=True)
    subprocess.run(
        ["pdftoppm", "-png", "-r", "220", "-singlefile", str(tmp_pdf), str(png_prefix)],
        check=True,
    )
    tmp_typ.unlink(missing_ok=True)
    tmp_pdf.unlink(missing_ok=True)
    return png_prefix.with_suffix(".png")


def build_docx(res: dict, fig1_png: Path, fig2_png: Path, out_docx: Path) -> None:
    """Genera versión editable en Word (.docx) usando python-docx."""
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement, parse_xml
    from docx.oxml.ns import nsdecls, qn
    from docx.shared import Inches, Pt, RGBColor

    doc = Document()
    for section in doc.sections:
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)

    navy = RGBColor(0x0F, 0x2A, 0x4A)
    gold = RGBColor(0xB4, 0x7B, 0x11)

    def add_heading_p(text: str, size: int = 13, color: RGBColor = navy) -> None:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        run.bold = True
        run.font.size = Pt(size)
        run.font.color.rgb = color

    def style_table_header(row, bg_hex: str = "0F2A4A") -> None:
        for cell in row.cells:
            shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{bg_hex}"/>')
            cell._tc.get_or_add_tcPr().append(shading)
            for p in cell.paragraphs:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                for run in p.runs:
                    run.bold = True
                    run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
                    run.font.size = Pt(9)

    # Carátula
    for txt, sz, col in [
        ("UNIVERSIDAD BOLIVIANA DE INFORMÁTICA", 16, navy),
        ("CARRERA DE INGENIERÍA DE SISTEMAS", 13, gold),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(txt)
        r.bold = True
        r.font.size = Pt(sz)
        r.font.color.rgb = col

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(str(ASSETS_DIR / "ubi-000.png"), width=Inches(2.8))

    p_tit = doc.add_paragraph()
    p_tit.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rt = p_tit.add_run(
        "PROYECTO ACADÉMICO DE INVESTIGACIÓN OPERATIVA\n"
        "OPTIMIZACIÓN DE COSTOS DE APROVISIONAMIENTO Y DISTRIBUCIÓN NACIONAL "
        "DE TERMINALES DE PAGO AUDIBLE UTILIZANDO EL MÉTODO DE LA GRAN M"
    )
    rt.bold = True
    rt.font.size = Pt(12)
    rt.font.color.rgb = navy

    meta = doc.add_table(rows=4, cols=2)
    meta.style = "Table Grid"
    for idx, (k, v) in enumerate(
        [
            ("MATERIA", "INVESTIGACIÓN OPERATIVA"),
            ("DOCENTE", "LIC. ERIKA JHANNETH SEGALES LISME"),
            ("ESTUDIANTES", "BEYMAR GONZALO GARCIA QUIROGA\nJUAN JOSE AÑAGUAYA TICONA"),
            ("GESTIÓN", "2026"),
        ]
    ):
        meta.cell(idx, 0).text = k
        meta.cell(idx, 1).text = v

    doc.add_page_break()

    add_heading_p("1. INTRODUCCIÓN")
    doc.add_paragraph(
        "La empresa boliviana 'SoundPay Bolivia' ofrece terminales parlantes inteligentes (Soundbox) "
        "con tres modelos: Mini D (a 390 Bs), Pro (a 780 Bs) y Lite (a 290 Bs), cobrando una comisión "
        "del 1% por transacción y asumiendo envíos gratuitos a los 9 departamentos de Bolivia."
    )

    add_heading_p("2. PLANTEAMIENTO DEL PROBLEMA")
    doc.add_paragraph(
        "La empresa debe cumplir cuotas mínimas mensuales (100 Mini D, 60 Pro, 40 Lite) respetando "
        "250 horas mensuales del taller técnico y un presupuesto máximo de 7.500 Bs para envíos (30 Bs/u)."
    )

    add_heading_p("6. FORMULACIÓN DEL MODELO MATEMÁTICO")
    t_param = doc.add_table(rows=4, cols=7)
    t_param.style = "Table Grid"
    headers_p = ["Modelo", "Var.", "Costo Base", "Tiempo Taller", "Meta Mínima", "Cobros Est.", "Comisión 1%"]
    for i, h in enumerate(headers_p):
        t_param.cell(0, i).text = h
    style_table_header(t_param.rows[0])
    for r_i, row_vals in enumerate(
        [
            ["SoundBox Mini D", "x1", "390 Bs", "0.5 h", "100 unid.", "8.000 Bs", "80 Bs/mes"],
            ["SoundBox Pro", "x2", "780 Bs", "1.0 h", "60 unid.", "18.000 Bs", "180 Bs/mes"],
            ["SoundBox Lite", "x3", "290 Bs", "2.0 h", "40 unid.", "45.000 Bs", "450 Bs/mes"],
        ],
        start=1,
    ):
        for c_i, val in enumerate(row_vals):
            t_param.cell(r_i, c_i).text = val

    doc.add_paragraph("Función Objetivo: Min Z = 390 x1 + 780 x2 + 290 x3")
    doc.add_paragraph("Sujeto a: x1 >= 100; x2 >= 60; x3 >= 40; 0.5x1 + 1.0x2 + 2.0x3 <= 250; 30x1 + 30x2 + 30x3 <= 7.500.")

    add_heading_p("7. RESOLUCIÓN ALGEBRAICA PASO A PASO (MÉTODO DE LA GRAN M)")
    for it in res["iteraciones"]:
        add_heading_p(it["titulo"], size=11)
        doc.add_paragraph(it["nota"])
        cols = ["Base"] + it["columnas"]
        tb = doc.add_table(rows=len(it["filas"]) + 2, cols=len(cols))
        tb.style = "Table Grid"
        for c_i, h in enumerate(cols):
            tb.cell(0, c_i).text = h
        style_table_header(tb.rows[0])
        tb.cell(1, 0).text = "Z"
        for c_i, v in enumerate(it["fila_z"], start=1):
            tb.cell(1, c_i).text = _fmt_big_m_doc(v)
        for r_i, f in enumerate(it["filas"], start=2):
            tb.cell(r_i, 0).text = f["base"]
            for c_i, v in enumerate(f["valores"], start=1):
                tb.cell(r_i, c_i).text = _fmt_big_m_doc(v)
        for row in tb.rows[1:]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    for run in p.runs:
                        run.font.size = Pt(8)

    add_heading_p("8. ANÁLISIS DE RESULTADOS")
    doc.add_paragraph(
        f"Plan Óptimo: x1* = 100 Mini D, x2* = 60 Pro, x3* = 40 Lite (200 equipos). "
        f"Costo Total Z* = 97.400 Bs. Holguras: s4 = 60 horas libres, s5 = 1.500 Bs. "
        f"Precios sombra: s1 = 390 Bs, s2 = 780 Bs, s3 = 290 Bs."
    )
    doc.add_paragraph(
        f"Inversión Total (equipos + envíos): 103.400 Bs. Ingreso mensual por comisiones: 36.800 Bs/mes. "
        f"Payback: 2,81 meses (aprox. 84 días)."
    )

    add_heading_p("ANEXO GRÁFICO")
    for img_path, caption in [
        (fig1_png, "Figura 1: Curva de Recuperación de la Inversión (2,81 meses)."),
        (fig2_png, "Figura 2: Comparativa Unitaria Hardware vs. Envío vs. Comisión."),
    ]:
        p_fig = doc.add_paragraph()
        p_fig.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_fig.add_run().add_picture(str(img_path), width=Inches(6.2))
        p_cap = doc.add_paragraph(caption)
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

    out_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(out_docx))


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    res = resolver_gran_m(default_payload())

    svg1 = ASSETS_DIR / "figura1_payback.svg"
    svg2 = ASSETS_DIR / "figura2_comparativa.svg"
    svg1.write_text(build_svg_payback(res), encoding="utf-8")
    svg2.write_text(build_svg_comparativa(res), encoding="utf-8")

    png1 = svg_to_png(svg1, ASSETS_DIR / "figura1_payback")
    png2 = svg_to_png(svg2, ASSETS_DIR / "figura2_comparativa")

    typ_path = DOCS_DIR / "INVESTIGACION_OPERATIVA_SOUNDBOX_LA_GRAN_M.typ"
    pdf_path = DOCS_DIR / "INVESTIGACION_OPERATIVA_SOUNDBOX_LA_GRAN_M.pdf"
    docx_path = DOCS_DIR / "INVESTIGACION_OPERATIVA_SOUNDBOX_LA_GRAN_M.docx"

    typ_path.write_text(build_typst_source(res), encoding="utf-8")
    subprocess.run(["typst", "compile", str(typ_path), str(pdf_path)], check=True)
    build_docx(res, png1, png2, docx_path)

    print(f"PDF generado:  {pdf_path}")
    print(f"DOCX generado: {docx_path}")


if __name__ == "__main__":
    main()
