# SoundPay Bolivia — Sistema Web de Optimización (Método de la Gran M)

## 1. Requerimientos del Sistema

### 1.1. Requerimientos de Software
* **Python:** Versión **3.8 o superior** (probado en Python 3.14.10).
* **Dependencias externas:** **Ninguna.** El proyecto utiliza exclusivamente módulos estándar de Python (`http.server`, `json`, `fractions`, `dataclasses`, `pathlib`, `unittest`) y tecnologías web nativas (**HTML5, CSS3 y JavaScript**). No requiere `pip install` ni `npm install`.
* **Navegador Web:** Cualquier navegador moderno con soporte para HTML5 y `<canvas>` (Google Chrome, Mozilla Firefox, Microsoft Edge, Brave o Safari).

### 1.2. Requerimientos de Hardware y Red
* **Sistema Operativo:** Linux, Windows o macOS.
* **Memoria RAM y Disco:** Mínimo 512 MB de RAM disponibles y menos de 5 MB de espacio en disco.
* **Conectividad:** Funciona **100% sin conexión a internet** (offline). Utiliza el puerto local `8000` (`http://127.0.0.1:8000`).

---

## 2. Manual de Usuario

### 2.1. Inicio y Cierre del Sistema
1. Abre una terminal en la carpeta del proyecto:
   ```bash
   cd "/home/juan/Documentos/ubi/5semestre/Investigacion operativa/Proyecto de semestre"
   ```
2. Ejecuta el servidor web con Python:
   ```bash
   python3 server.py
   ```
3. Abre tu navegador e ingresa a `http://127.0.0.1:8000`. Al cargar, el sistema calcula automáticamente el caso base del proyecto académico.
4. Para detener el servidor, presiona `Ctrl + C` en la terminal.

### 2.2. Descripción de Cada Función del Sistema

#### A. Barra Superior (Acciones Rápidas)
* **Restaurar Caso Base PDF:** Restablece todos los valores originales del proyecto SoundPay Bolivia (`Mini D`, `Pro`, `Lite`, `250 h` de taller, `7.500 Bs` de presupuesto de envíos y `30 Bs` de envío unitario) y vuelve a resolver el modelo.
* **Exportar CSV (Excel):** Descarga el archivo `SoundPay_Optimizacion_GranM.csv` (codificado en UTF-8 con separador `;`) con las cantidades óptimas, costos, holguras e ingreso mensual listo para abrir en Microsoft Excel o LibreOffice Calc.
* **Imprimir / PDF:** Activa la vista de impresión limpia del navegador (ocultando botones y mostrando las secciones de resultados) para guardar un reporte en PDF.

#### B. Panel de Parámetros Técnicos, Comerciales y Restricciones
* **Selector "Objetivo del Modelo":**
  * *Modo Académico (PDF) — Minimizar Costo de Adquisición:* Busca la combinación más económica que cumple las cuotas mínimas y los límites operativos ($Z = 390x_1 + 780x_2 + 290x_3$).
  * *Modo Gerencial — Maximizar Comisiones Mensuales (1%):* Aprovecha las horas libres del taller y el presupuesto sobrante para maximizar el ingreso recurrente mensual por comisiones ($W$).
* **Restricciones Globales:** Permite modificar las horas disponibles del taller técnico (`h/mes`), el presupuesto máximo destinado a envíos gratuitos (`Bs/mes`) y el costo unitario de envío (`Bs/equipo`).
* **Tabla de Modelos (`x1`, `x2`, `x3`):** Permite editar nombre, costo base (`Bs`), tiempo de configuración en taller (`h`), meta mínima mensual (`unidades`), cobros mensuales estimados (`Bs`) y porcentaje de comisión (`%`) de cada línea de terminales.
* **Botón "Resolver con Método de la Gran M":** Envía los parámetros actuales al motor algebraico en Python (`POST /api/resolver`) y actualiza todas las vistas.

#### C. Pestaña "Resumen y Sensibilidad"
* **Tarjetas KPI:** Muestran de forma inmediata el valor óptimo ($Z^*$ o $W^*$), las cantidades óptimas ($x_1^*, x_2^*, x_3^*$), la inversión total (hardware + envíos), el ingreso mensual por comisiones, el tiempo de recuperación (*Payback* en meses y días) y las holguras libres.
* **Modelo Canónico Formulado:** Construye automáticamente las ecuaciones de función objetivo y restricciones ($\ge$, $\le$ y no negatividad) según los datos ingresados.
* **Plan Óptimo y Uso de Recursos:** Detalla la cantidad de equipos por modelo, horas consumidas frente a la capacidad total ($s_4$) y presupuesto ejecutado frente al techo de envíos ($s_5$).
* **Análisis de Sensibilidad y Precios Sombra:** Muestra el impacto marginal leído desde la fila $Z$ final para cada variable de exceso/holgura ($s_1$ a $s_5$). Si el usuario ingresa metas imposibles de cumplir con los recursos disponibles, el sistema muestra una alerta de **problema infactible** indicando qué variables artificiales quedaron activas.

#### D. Pestaña "Tablas Gran M Paso a Paso"
* Despliega cada iteración del algoritmo Simplex desde el **Paso 0 (Tabla Inicial)** hasta la **Tabla Óptima Final** utilizando aritmética simbólica exacta en términos de $M$ (sin errores de redondeo decimal).
* **Resaltado visual:** La columna que entra aparece en azul, la fila que sale en amarillo y el elemento pivote en dorado.
* **Detalle algebraico:** Debajo de cada tabla se muestran los cocientes $\theta_i = \text{Sol.} / a_{ij}$ y la lista exacta de operaciones entre filas realizadas.

#### E. Pestaña "Gráficos Financieros"
* **Curva de Recuperación de la Inversión (Payback):** Grafica el flujo de caja neto acumulado desde el mes 0 hasta el mes 12, trazando la línea de equilibrio (`0 Bs`) y marcando el punto exacto de recuperación.
* **Comparativa Unitaria por Dispositivo:** Gráfico de barras agrupadas que compara por cada modelo el costo del hardware, el envío gratuito asumido y la comisión mensual generada.
