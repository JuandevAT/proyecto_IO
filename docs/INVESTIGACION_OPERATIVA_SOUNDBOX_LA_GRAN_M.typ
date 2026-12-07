#set page(
  paper: "us-letter",
  margin: (top: 2.2cm, bottom: 2.1cm, left: 2.2cm, right: 2.2cm),
  header: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt, fill: rgb("#64748b"))
      #align(right)[UNIVERSIDAD BOLIVIANA DE INFORMÁTICA | INVESTIGACIÓN OPERATIVA]
    ]
  },
  footer: context {
    if counter(page).get().first() > 1 [
      #set text(size: 8.5pt, fill: rgb("#64748b"))
      #align(center)[Optimización de Costos SoundPay Bolivia (Método de la Gran M) — Página #counter(page).display()]
    ]
  }
)

#set text(font: ("Carlito", "Liberation Sans", "DejaVu Sans"), size: 10.5pt, lang: "es", fill: rgb("#1e293b"))
#set par(justify: true, leading: 0.7em)

#let navy = rgb("#0f2a4a")
#let gold = rgb("#b47b11")
#let boxbg = rgb("#eef3f9")

#show heading.where(level: 1): it => {
  v(0.7em)
  text(size: 12.5pt, weight: "bold", fill: navy)[#it]
  v(0.25em)
}

#show heading.where(level: 2): it => {
  v(0.5em)
  text(size: 11pt, weight: "bold", fill: rgb("#1e293b"))[#it]
  v(0.15em)
}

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
    fill: (x, y) => if calc.odd(y) { rgb("#f8fafc") } else { white },
    [*MATERIA:*], [INVESTIGACIÓN OPERATIVA],
    [*DOCENTE:*], [LIC. ERIKA JHANNETH SEGALES LISME],
    [*ESTUDIANTES:*], [BEYMAR GONZALO GARCIA QUIROGA \ JUAN JOSE AÑAGUAYA TICONA],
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
  *Pregunta Central de Investigación Operativa:* \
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
- *Justificación Económica:* La empresa asume una política atractiva pero costosa: enviar los equipos gratis a cualquier rincón de Bolivia (costo promedio de 30 Bs por encomienda). Para que esto sea rentable, los ingresos provenientes del 1% de comisión por cada pago deben cubrir y superar los costos de hardware y transporte. Con este estudio demostramos que la inversión se recupera en menos de tres meses (84 días).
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
  fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { rgb("#f8fafc") } else { white },
  inset: 6pt,
  table.header([*Modelo de Parlante*], [*Var.*], [*Costo Base (Bs)*], [*Tiempo Taller*], [*Meta Mínima Mes*], [*Cobros Mes Est.*], [*Comisión 1% Mes*]),
  [*SoundBox Mini D*], [$x_1$], [390 Bs], [0.5 h (30 min)], [100 unid.], [8.000 Bs], [80 Bs/mes],
  [*SoundBox Pro*], [$x_2$], [780 Bs], [1.0 h (60 min)], [60 unid.], [18.000 Bs], [180 Bs/mes],
  [*SoundBox Lite*], [$x_3$], [290 Bs], [2.0 h (120 min)], [40 unid.], [45.000 Bs], [450 Bs/mes],
)
]

== 6.3. Modelo Canónico de Optimización

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Función Objetivo:* *Min Z = 390 $x_1$ + 780 $x_2$ + 290 $x_3$* \
  Sujeto a las restricciones: \
  1) Cuota mínima Mini D: #h(1.2em) $x_1 ≥ 100$ \
  2) Cuota mínima Pro: #h(2.0em) $x_2 ≥ 60$ \
  3) Cuota mínima Lite: #h(1.9em) $x_3 ≥ 40$ \
  4) Capacidad del taller técnico: #h(0.6em) $0.5 x_1 + 1.0 x_2 + 2.0 x_3 ≤ 250$ \
  5) Presupuesto envíos gratuitos: #h(0.5em) $30 x_1 + 30 x_2 + 30 x_3 ≤ 7.500$ \
  6) No negatividad: #h(2.5em) $x_1, x_2, x_3 ≥ 0$
]

= 7. RESOLUCIÓN ALGEBRAICA PASO A PASO (MÉTODO DE LA GRAN M)

== 7.1. Estandarización del Sistema

Para pasar las desigualdades a ecuaciones exactas, restamos variables de exceso ($s_1, s_2, s_3$) y sumamos variables artificiales ($A_1, A_2, A_3$) en las tres primeras restricciones. En las dos últimas (de tipo $≤$), simplemente sumamos variables de holgura ($s_4, s_5$):

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Min Z = 390 $x_1$ + 780 $x_2$ + 290 $x_3$ + 0 $s_1$ + 0 $s_2$ + 0 $s_3$ + 0 $s_4$ + 0 $s_5$ + M $A_1$ + M $A_2$ + M $A_3$* \
  Despejando variables artificiales: $A_1 = 100 - x_1 + s_1$ ; $A_2 = 60 - x_2 + s_2$ ; $A_3 = 40 - x_3 + s_3$ \
  Sustituyendo en Z, el valor inicial de la columna de solución (RHS) resulta en: *-200M*
]

== 7.2. Tabla Simplex Inicial (Paso 0)

#block(breakable: false)[
#show table.cell.where(y: 0): set text(fill: white, weight: "bold", size: 8.8pt)
#table(
  columns: (auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto),
  align: center + horizon,
  stroke: 0.6pt + rgb("#94a3b8"),
  fill: (x, y) => if y == 0 { rgb("#0f2a4a") } else if y == 1 { rgb("#e8eff7") } else { white },
  inset: 4.5pt,
  table.header([*Base*], [*x1*], [*x2*], [*x3*], [*s1*], [*s2*], [*s3*], [*s4*], [*s5*], [*A1*], [*A2*], [*A3*], [*Sol.*]),
  [*Z*], [*390 - M*], [*780 - M*], [*290 - M*], [*M*], [*M*], [*M*], [*0*], [*0*], [*0*], [*0*], [*0*], [*-200M*],
  [*A1*], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [0], [100],
  [*A2*], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [60],
  [*A3*], [0], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [40],
  [*s4*], [0.5], [1], [2], [0], [0], [0], [1], [0], [0], [0], [0], [250],
  [*s5*], [30], [30], [30], [0], [0], [0], [0], [1], [0], [0], [0], [7.500],
)
]

- *¿Quién entra?:* Revisamos la fila Z. Como $M$ es un número muy grande, $290 - M$ es el valor más negativo de todos (frente a $390 - M$ y $780 - M$). Por lo tanto, entra *$x_3$* (modelo Lite).
- *¿Quién sale?:* Dividimos la columna de solución entre los valores positivos de $x_3$: para $A_3$ tenemos $40/1 = 40$; para $s_4$ tenemos $250/2 = 125$; y para $s_5$ tenemos $7500/30 = 250$. El menor resultado es 40, así que sale la variable artificial *$A_3$*. El pivote es 1.
- *Operaciones de fila:* `F_x3 = F_A3` | `F_Z = F_Z - (290 - M) F_x3` | `F_s4 = F_s4 - 2 F_x3` | `F_s5 = F_s5 - 30 F_x3`.

== 7.3. Iteración 1: Entrada de $x_3$ y Salida de $A_3$

#block(breakable: false)[
#show table.cell.where(y: 0): set text(fill: white, weight: "bold", size: 8.8pt)
#table(
  columns: (auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto),
  align: center + horizon,
  stroke: 0.6pt + rgb("#94a3b8"),
  fill: (x, y) => if y == 0 { rgb("#0f2a4a") } else if y == 1 { rgb("#e8eff7") } else { white },
  inset: 4.5pt,
  table.header([*Base*], [*x1*], [*x2*], [*x3*], [*s1*], [*s2*], [*s3*], [*s4*], [*s5*], [*A1*], [*A2*], [*A3*], [*Sol.*]),
  [*Z*], [*390 - M*], [*780 - M*], [*0*], [*M*], [*M*], [*290*], [*0*], [*0*], [*0*], [*0*], [*M - 290*], [*-11.600 - 160M*],
  [*A1*], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [0], [100],
  [*A2*], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [60],
  [*x3*], [0], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [40],
  [*s4*], [0.5], [1], [0], [0], [0], [2], [1], [0], [0], [0], [-2], [170],
  [*s5*], [30], [30], [0], [0], [0], [30], [0], [1], [0], [0], [-30], [6.300],
)
]

- *Estado y criterio de selección:* Al ingresar $x_3$ a la base, logramos sacar la variable artificial $A_3$, y el castigo de $M$ en la solución baja de $-200M$ a $-160M$. En la fila Z quedan dos coeficientes negativos: $390 - M$ (en $x_1$) y $780 - M$ (en $x_2$). El más negativo es $390 - M$, por lo que entra *$x_1$*.
- *¿Quién sale?:* Dividimos cocientes en la columna $x_1$: en $A_1$ da $100/1 = 100$ (el menor); en $s_4$ da $170/0.5 = 340$; y en $s_5$ da $6300/30 = 210$. Sale la variable artificial *$A_1$* con pivote 1.
- *Operaciones de fila:* `F_x1 = F_A1` | `F_Z = F_Z - (390 - M) F_x1` | `F_s4 = F_s4 - 0.5 F_x1` | `F_s5 = F_s5 - 30 F_x1`.

== 7.4. Iteración 2: Entrada de $x_1$ y Salida de $A_1$

#block(breakable: false)[
#show table.cell.where(y: 0): set text(fill: white, weight: "bold", size: 8.8pt)
#table(
  columns: (auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto),
  align: center + horizon,
  stroke: 0.6pt + rgb("#94a3b8"),
  fill: (x, y) => if y == 0 { rgb("#0f2a4a") } else if y == 1 { rgb("#e8eff7") } else { white },
  inset: 4.5pt,
  table.header([*Base*], [*x1*], [*x2*], [*x3*], [*s1*], [*s2*], [*s3*], [*s4*], [*s5*], [*A1*], [*A2*], [*A3*], [*Sol.*]),
  [*Z*], [*0*], [*780 - M*], [*0*], [*390*], [*M*], [*290*], [*0*], [*0*], [*M - 390*], [*0*], [*M - 290*], [*-50.600 - 60M*],
  [*x1*], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [0], [100],
  [*A2*], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [60],
  [*x3*], [0], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [40],
  [*s4*], [0], [1], [0], [0.5], [0], [2], [1], [0], [-0.5], [0], [-2], [120],
  [*s5*], [0], [30], [0], [30], [0], [30], [0], [1], [-30], [0], [-30], [3.300],
)
]

- *Criterio de selección:* Entra *$x_2$* (único valor negativo en Z: $780 - M$). Dividimos cocientes en la columna $x_2$: en $A_2$ da $60/1 = 60$ (el menor); en $s_4$ da $120/1 = 120$; y en $s_5$ da $3300/30 = 110$. Sale la última variable artificial *$A_2$* con pivote 1.
- *Operaciones de fila:* `F_x2 = F_A2` | `F_Z = F_Z - (780 - M) F_x2` | `F_s4 = F_s4 - 1 F_x2` | `F_s5 = F_s5 - 30 F_x2`.

== 7.5. Iteración 3: Entrada de $x_2$ y Salida de $A_2$ (Tabla Óptima Final)

#block(breakable: false)[
#show table.cell.where(y: 0): set text(fill: white, weight: "bold", size: 8.8pt)
#table(
  columns: (auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto, auto),
  align: center + horizon,
  stroke: 0.6pt + rgb("#94a3b8"),
  fill: (x, y) => if y == 0 { rgb("#0f2a4a") } else if y == 1 { rgb("#e8eff7") } else { white },
  inset: 4.5pt,
  table.header([*Base*], [*x1*], [*x2*], [*x3*], [*s1*], [*s2*], [*s3*], [*s4*], [*s5*], [*A1*], [*A2*], [*A3*], [*Sol.*]),
  [*Z*], [*0*], [*0*], [*0*], [*390*], [*780*], [*290*], [*0*], [*0*], [*M - 390*], [*M - 780*], [*M - 290*], [*-97.400*],
  [*x1*], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [0], [100],
  [*x2*], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [0], [60],
  [*x3*], [0], [0], [1], [0], [0], [-1], [0], [0], [0], [0], [1], [40],
  [*s4*], [0], [0], [0], [0.5], [1], [2], [1], [0], [-0.5], [-1], [-2], [60],
  [*s5*], [0], [0], [0], [30], [30], [30], [0], [1], [-30], [-30], [-30], [1.500],
)
]

- *Verificación de Optimalidad:* Si revisamos la fila Z, todos los coeficientes de las variables reales y de holgura son positivos o cero ($s_1 = 390, s_2 = 780, s_3 = 290, s_4 = 0, s_5 = 0$). Además, las columnas artificiales también son positivas para cualquier $M > 780$ ($M - 390, M - 780, M - 290$). Como ya no hay números negativos y todas las variables artificiales salieron de la base (valen cero), hemos alcanzado la solución óptima del problema.

= 8. ANÁLISIS DE RESULTADOS

== 8.1. Plan Óptimo de Distribución Mensual

Leyendo directamente la columna de solución de la tabla final, la empresa debe preparar y distribuir mensualmente:

- *SoundBox Mini D ($x_1^*$):* 100 equipos al mes a nivel nacional.
- *SoundBox Pro ($x_2^*$):* 60 equipos al mes a nivel nacional.
- *SoundBox Lite ($x_3^*$):* 40 equipos al mes a nivel nacional.
- *Total de parlantes distribuidos en el país:* Exactamente 200 equipos al mes.

== 8.2. Costo Total de Aprovisionamiento

El costo mínimo mensual para adquirir este lote de 200 equipos es de *Z\* = 97.400 Bs*:

#block(fill: boxbg, stroke: (left: 3pt + navy), inset: 10pt, width: 100%)[
  *Z\* = 390(100) + 780(60) + 290(40) = 39.000 + 46.800 + 11.600 = 97.400 Bs*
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
  *Ingreso mensual total por comisiones: 36.800 Bs/mes* \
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
