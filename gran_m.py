"""Motor algebraico del Método de la Gran M y evaluación financiera para SoundPay Bolivia.

Implementa aritmética simbólica exacta en términos de (constante + coef_M * M)
usando fractions.Fraction de la librería estándar de Python.
"""

from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any


@dataclass(frozen=True)
class BigM:
    """Representa un número de la forma `c + m * M`, con M -> +infinito."""

    c: Fraction = Fraction(0)
    m: Fraction = Fraction(0)

    @classmethod
    def from_number(cls, value: int | float | str | Fraction) -> "BigM":
        if isinstance(value, Fraction):
            return cls(value, Fraction(0))
        return cls(Fraction(str(value)), Fraction(0))

    def __add__(self, other: "BigM") -> "BigM":
        return BigM(self.c + other.c, self.m + other.m)

    def __sub__(self, other: "BigM") -> "BigM":
        return BigM(self.c - other.c, self.m - other.m)

    def __neg__(self) -> "BigM":
        return BigM(-self.c, -self.m)

    def scale(self, factor: Fraction) -> "BigM":
        return BigM(self.c * factor, self.m * factor)

    def is_zero(self) -> bool:
        return self.c == 0 and self.m == 0

    def is_negative(self) -> bool:
        return (self.m, self.c) < (Fraction(0), Fraction(0))

    def sort_key(self) -> tuple[Fraction, Fraction]:
        return (self.m, self.c)

    def to_str(self) -> str:
        """Formatea el valor simbólico de manera legible en español matemático."""
        c_str = _fmt_fraction(self.c)
        if self.m == 0:
            return c_str

        if self.m == 1:
            m_part = "M"
        elif self.m == -1:
            m_part = "-M"
        else:
            m_part = f"{_fmt_fraction(self.m)}M"

        if self.c == 0:
            return m_part

        if self.m < 0:
            return f"{c_str} - {-self.m if abs(self.m) != 1 else ''}M".replace(" - 1M", " - M")
        if self.c > 0:
            return f"{m_part} + {c_str}"
        return f"{m_part} - {_fmt_fraction(-self.c)}"


def _fmt_fraction(val: Fraction) -> str:
    if val == 0:
        return "0"
    if val.denominator == 1:
        return str(val.numerator)
    dec = float(val)
    if abs(dec - round(dec, 4)) < 1e-9:
        formatted = f"{dec:.4f}".rstrip("0").rstrip(".")
        return formatted
    return f"{val.numerator}/{val.denominator}"


def _to_fraction(value: Any, name: str) -> Fraction:
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError(f"Valor inválido para '{name}': {value}") from exc


def default_payload() -> dict[str, Any]:
    """Devuelve los parámetros exactos del caso base documentado en el PDF."""
    return {
        "modo": "min_costo",
        "horas_taller": 250,
        "presupuesto_envio": 7500,
        "costo_envio_unitario": 30,
        "modelos": [
            {
                "id": "x1",
                "nombre": "SoundBox Mini D",
                "costo_base": 290,
                "horas_taller": 0.5,
                "cuota_minima": 100,
                "cobros_mes": 8000,
                "comision_pct": 1.0,
            },
            {
                "id": "x2",
                "nombre": "SoundBox Pro",
                "costo_base": 390,
                "horas_taller": 1.0,
                "cuota_minima": 60,
                "cobros_mes": 18000,
                "comision_pct": 1.0,
            },
            {
                "id": "x3",
                "nombre": "SoundBox Lite",
                "costo_base": 780,
                "horas_taller": 2.0,
                "cuota_minima": 40,
                "cobros_mes": 45000,
                "comision_pct": 1.0,
            },
        ],
    }


def _validate_and_parse(payload: dict[str, Any]) -> dict[str, Any]:
    modo = payload.get("modo", "min_costo")
    if modo not in ("min_costo", "max_comision"):
        raise ValueError("El modo debe ser 'min_costo' o 'max_comision'.")

    horas_taller = _to_fraction(payload.get("horas_taller", 250), "horas_taller")
    presupuesto_envio = _to_fraction(payload.get("presupuesto_envio", 7500), "presupuesto_envio")
    costo_envio = _to_fraction(payload.get("costo_envio_unitario", 30), "costo_envio_unitario")

    if horas_taller <= 0:
        raise ValueError("Las horas disponibles del taller deben ser mayores a 0.")
    if presupuesto_envio <= 0:
        raise ValueError("El presupuesto de envíos debe ser mayor a 0.")
    if costo_envio < 0:
        raise ValueError("El costo de envío unitario no puede ser negativo.")

    modelos_raw = payload.get("modelos")
    if not isinstance(modelos_raw, list) or len(modelos_raw) != 3:
        raise ValueError("Se requieren exactamente 3 modelos de terminales.")

    modelos = []
    for idx, item in enumerate(modelos_raw, start=1):
        nombre = str(item.get("nombre", f"Modelo {idx}")).strip() or f"Modelo {idx}"
        costo_base = _to_fraction(item.get("costo_base", 0), f"costo_base ({nombre})")
        h_unit = _to_fraction(item.get("horas_taller", 0), f"horas_taller ({nombre})")
        cuota = _to_fraction(item.get("cuota_minima", 0), f"cuota_minima ({nombre})")
        cobros = _to_fraction(item.get("cobros_mes", 0), f"cobros_mes ({nombre})")
        com_pct = _to_fraction(item.get("comision_pct", 1), f"comision_pct ({nombre})")

        if costo_base < 0 or h_unit <= 0 or cuota < 0 or cobros < 0 or com_pct < 0:
            raise ValueError(
                f"Parámetros inválidos en '{nombre}': costos, cuotas y cobros >= 0; tiempo en taller > 0."
            )

        comision_unit = cobros * (com_pct / Fraction(100))
        modelos.append(
            {
                "var": f"x{idx}",
                "nombre": nombre,
                "costo_base": costo_base,
                "horas_taller": h_unit,
                "cuota_minima": cuota,
                "cobros_mes": cobros,
                "comision_pct": com_pct,
                "comision_unit": comision_unit,
            }
        )

    return {
        "modo": modo,
        "horas_taller": horas_taller,
        "presupuesto_envio": presupuesto_envio,
        "costo_envio": costo_envio,
        "modelos": modelos,
    }


def _build_tableau(data: dict[str, Any]) -> dict[str, Any]:
    modelos = data["modelos"]
    modo = data["modo"]

    # Columnas: x1, x2, x3, s1..s3 (solo si cuota > 0), s4, s5, A1..Ak
    x_vars = [m["var"] for m in modelos]
    excess_vars: list[tuple[int, str]] = []
    artificial_vars: list[tuple[int, str]] = []

    for idx, m in enumerate(modelos):
        if m["cuota_minima"] > 0:
            excess_vars.append((idx, f"s{idx + 1}"))
            artificial_vars.append((idx, f"A{idx + 1}"))

    slack_vars = ["s4", "s5"]
    cols = x_vars + [v for _, v in excess_vars] + slack_vars + [v for _, v in artificial_vars]
    col_index = {name: i for i, name in enumerate(cols)}

    rows: list[list[Fraction]] = []
    rhs: list[Fraction] = []
    basis: list[str] = []
    constraint_labels: list[str] = []

    # Restricciones >= de cuota mínima
    for idx, art_name in artificial_vars:
        row = [Fraction(0)] * len(cols)
        row[col_index[f"x{idx + 1}"]] = Fraction(1)
        row[col_index[f"s{idx + 1}"]] = Fraction(-1)
        row[col_index[art_name]] = Fraction(1)
        rows.append(row)
        rhs.append(modelos[idx]["cuota_minima"])
        basis.append(art_name)
        constraint_labels.append(f"Cuota mínima {modelos[idx]['nombre']}")

    # Restricción 4: Capacidad del taller (<=)
    row_taller = [Fraction(0)] * len(cols)
    for idx, m in enumerate(modelos):
        row_taller[col_index[m["var"]]] = m["horas_taller"]
    row_taller[col_index["s4"]] = Fraction(1)
    rows.append(row_taller)
    rhs.append(data["horas_taller"])
    basis.append("s4")
    constraint_labels.append("Capacidad del taller técnico")

    # Restricción 5: Presupuesto de envíos (<=)
    row_envio = [Fraction(0)] * len(cols)
    for idx, m in enumerate(modelos):
        row_envio[col_index[m["var"]]] = data["costo_envio"]
    row_envio[col_index["s5"]] = Fraction(1)
    rows.append(row_envio)
    rhs.append(data["presupuesto_envio"])
    basis.append("s5")
    constraint_labels.append("Presupuesto de envíos gratuitos")

    # Fila Z inicial usando convención del documento:
    # Minimización: -Z + sum(c_j x_j) + M sum(A_k) = 0  (RHS = -Z)
    # Maximización:  W - sum(r_j x_j) + M sum(A_k) = 0  (RHS = +W)
    z_row = [BigM() for _ in cols]
    for idx, m in enumerate(modelos):
        coef = m["costo_base"] if modo == "min_costo" else -m["comision_unit"]
        z_row[col_index[m["var"]]] = BigM.from_number(coef)
    for _, art_name in artificial_vars:
        z_row[col_index[art_name]] = BigM(Fraction(0), Fraction(1))

    z_rhs = BigM()

    # Eliminar variables artificiales de la fila Z (despejando A_k = b_k - ...)
    for r_idx, b_var in enumerate(basis):
        if b_var.startswith("A"):
            factor = z_row[col_index[b_var]]  # +M
            for c_idx in range(len(cols)):
                z_row[c_idx] = z_row[c_idx] - factor.scale(rows[r_idx][c_idx])
            z_rhs = z_rhs - factor.scale(rhs[r_idx])

    return {
        "cols": cols,
        "col_index": col_index,
        "rows": rows,
        "rhs": rhs,
        "basis": basis,
        "z_row": z_row,
        "z_rhs": z_rhs,
        "constraint_labels": constraint_labels,
        "excess_vars": [v for _, v in excess_vars],
        "artificial_vars": [v for _, v in artificial_vars],
    }


def _snapshot_tableau(
    paso: int,
    titulo: str,
    cols: list[str],
    basis: list[str],
    rows: list[list[Fraction]],
    rhs: list[Fraction],
    z_row: list[BigM],
    z_rhs: BigM,
    entering: str | None = None,
    leaving: str | None = None,
    pivot_val: Fraction | None = None,
    ratios: list[dict[str, Any]] | None = None,
    operaciones: list[str] | None = None,
    nota: str = "",
) -> dict[str, Any]:
    fila_z = [cell.to_str() for cell in z_row] + [z_rhs.to_str()]
    filas = []
    for b_var, r_vals, b_val in zip(basis, rows, rhs):
        filas.append(
            {
                "base": b_var,
                "valores": [_fmt_fraction(v) for v in r_vals] + [_fmt_fraction(b_val)],
            }
        )

    return {
        "paso": paso,
        "titulo": titulo,
        "columnas": cols + ["Sol."],
        "fila_z": fila_z,
        "filas": filas,
        "entra": entering,
        "sale": leaving,
        "pivote": _fmt_fraction(pivot_val) if pivot_val is not None else None,
        "cocientes": ratios or [],
        "operaciones": operaciones or [],
        "nota": nota,
    }


def _build_canonical_text(data: dict[str, Any]) -> dict[str, Any]:
    modelos = data["modelos"]
    modo = data["modo"]
    if modo == "min_costo":
        terms = [f"{_fmt_fraction(m['costo_base'])} {m['var']}" for m in modelos]
        obj = f"Min Z = {' + '.join(terms)}"
    else:
        terms = [f"{_fmt_fraction(m['comision_unit'])} {m['var']}" for m in modelos]
        obj = f"Max W = {' + '.join(terms)}"

    restricciones = []
    for idx, m in enumerate(modelos, start=1):
        restricciones.append(
            f"{idx}) Cuota mínima {m['nombre']}: {m['var']} >= {_fmt_fraction(m['cuota_minima'])}"
        )

    taller_terms = [f"{_fmt_fraction(m['horas_taller'])} {m['var']}" for m in modelos]
    restricciones.append(
        f"4) Capacidad taller técnico: {' + '.join(taller_terms)} <= {_fmt_fraction(data['horas_taller'])}"
    )

    env_str = _fmt_fraction(data["costo_envio"])
    env_terms = [f"{env_str} {m['var']}" for m in modelos]
    restricciones.append(
        f"5) Presupuesto envíos gratuitos: {' + '.join(env_terms)} <= {_fmt_fraction(data['presupuesto_envio'])}"
    )
    restricciones.append("6) No negatividad: x1, x2, x3 >= 0")

    return {"objetivo": obj, "restricciones": restricciones}


def resolver_gran_m(payload: dict[str, Any]) -> dict[str, Any]:
    """Resuelve el problema de optimización paso a paso mediante el Método de la Gran M."""
    data = _validate_and_parse(payload)
    tab = _build_tableau(data)

    cols: list[str] = tab["cols"]
    rows: list[list[Fraction]] = tab["rows"]
    rhs: list[Fraction] = tab["rhs"]
    basis: list[str] = tab["basis"]
    z_row: list[BigM] = tab["z_row"]
    z_rhs: BigM = tab["z_rhs"]

    iteraciones: list[dict[str, Any]] = []
    max_iter = 40
    estado = "optimo"
    mensaje_estado = "Solución óptima factible alcanzada."

    for step in range(max_iter):
        # Buscar variable entrante (coeficiente más negativo en fila Z)
        neg_candidates = [
            (idx, val) for idx, val in enumerate(z_row) if val.is_negative()
        ]
        if not neg_candidates:
            titulo = (
                "Tabla Simplex Inicial (Paso 0 - Ya óptima)"
                if step == 0
                else f"Iteración {step}: Tabla Óptima Final"
            )
            iteraciones.append(
                _snapshot_tableau(
                    paso=step,
                    titulo=titulo,
                    cols=cols,
                    basis=basis,
                    rows=rows,
                    rhs=rhs,
                    z_row=z_row,
                    z_rhs=z_rhs,
                    nota="Todos los coeficientes de la fila Z son >= 0. Criterio de optimalidad cumplido.",
                )
            )
            break

        enter_idx, enter_val = min(neg_candidates, key=lambda item: (item[1].sort_key(), item[0]))
        enter_var = cols[enter_idx]

        # Calcular cocientes theta_i = b_i / a_ij para a_ij > 0
        ratios: list[dict[str, Any]] = []
        valid_rows: list[tuple[Fraction, int]] = []
        for r_idx, (b_var, r_vals, b_val) in enumerate(zip(basis, rows, rhs)):
            a_ij = r_vals[enter_idx]
            if a_ij > 0:
                theta = b_val / a_ij
                ratios.append(
                    {
                        "fila": b_var,
                        "rhs": _fmt_fraction(b_val),
                        "a_ij": _fmt_fraction(a_ij),
                        "theta": _fmt_fraction(theta),
                    }
                )
                valid_rows.append((theta, r_idx))

        if not valid_rows:
            iteraciones.append(
                _snapshot_tableau(
                    paso=step,
                    titulo=f"Paso {step}: Problema no acotado",
                    cols=cols,
                    basis=basis,
                    rows=rows,
                    rhs=rhs,
                    z_row=z_row,
                    z_rhs=z_rhs,
                    entering=enter_var,
                    nota=f"Entra {enter_var} ({enter_val.to_str()}), pero no existen coeficientes positivos en su columna.",
                )
            )
            estado = "no_acotado"
            mensaje_estado = "El problema no está acotado; verifique los límites de taller o envíos."
            break

        # Regla de mínimo cociente (prioriza sacar artificiales ante empate si aplica)
        _, leave_idx = min(
            valid_rows,
            key=lambda item: (item[0], 0 if basis[item[1]].startswith("A") else 1, item[1]),
        )
        leave_var = basis[leave_idx]
        pivot_val = rows[leave_idx][enter_idx]

        # Operaciones de fila legibles
        ops: list[str] = []
        if pivot_val == 1:
            ops.append(f"F_{enter_var} = F_{leave_var}")
        else:
            ops.append(f"F_{enter_var} = F_{leave_var} / {_fmt_fraction(pivot_val)}")

        ops.append(f"F_Z = F_Z - ({enter_val.to_str()}) · F_{enter_var}")
        for r_idx, b_var in enumerate(basis):
            if r_idx != leave_idx and rows[r_idx][enter_idx] != 0:
                factor_str = _fmt_fraction(rows[r_idx][enter_idx])
                ops.append(f"F_{b_var} = F_{b_var} - ({factor_str}) · F_{enter_var}")

        nota_paso = (
            f"Entra {enter_var} (valor más negativo en Z: {enter_val.to_str()}). "
            f"Sale {leave_var} con pivote {_fmt_fraction(pivot_val)}."
        )
        titulo_paso = (
            "Tabla Simplex Inicial (Paso 0)"
            if step == 0
            else f"Iteración {step}: Base previa al pivoteo de {enter_var}"
        )
        if step > 0:
            prev_enter = iteraciones[-1]["entra"]
            prev_leave = iteraciones[-1]["sale"]
            titulo_paso = f"Iteración {step}: Entró {prev_enter} y salió {prev_leave}"

        iteraciones.append(
            _snapshot_tableau(
                paso=step,
                titulo=titulo_paso,
                cols=cols,
                basis=basis,
                rows=rows,
                rhs=rhs,
                z_row=z_row,
                z_rhs=z_rhs,
                entering=enter_var,
                leaving=leave_var,
                pivot_val=pivot_val,
                ratios=ratios,
                operaciones=ops,
                nota=nota_paso,
            )
        )

        # Ejecutar pivoteo
        new_pivot_row = [v / pivot_val for v in rows[leave_idx]]
        new_pivot_rhs = rhs[leave_idx] / pivot_val
        rows[leave_idx] = new_pivot_row
        rhs[leave_idx] = new_pivot_rhs
        basis[leave_idx] = enter_var

        for r_idx in range(len(rows)):
            if r_idx == leave_idx:
                continue
            factor = rows[r_idx][enter_idx]
            if factor != 0:
                rows[r_idx] = [
                    rows[r_idx][c] - factor * new_pivot_row[c] for c in range(len(cols))
                ]
                rhs[r_idx] = rhs[r_idx] - factor * new_pivot_rhs

        z_factor = z_row[enter_idx]
        if not z_factor.is_zero():
            z_row = [
                z_row[c] - z_factor.scale(new_pivot_row[c]) for c in range(len(cols))
            ]
            z_rhs = z_rhs - z_factor.scale(new_pivot_rhs)
    else:
        estado = "max_iter"
        mensaje_estado = "Se alcanzó el máximo de iteraciones permitido."

    # Verificar factibilidad (variables artificiales en base > 0)
    valores_base: dict[str, Fraction] = {c: Fraction(0) for c in cols}
    for b_var, b_val in zip(basis, rhs):
        valores_base[b_var] = b_val

    art_activas = [
        f"{a} = {_fmt_fraction(valores_base[a])}"
        for a in tab["artificial_vars"]
        if valores_base[a] > 0
    ]
    if art_activas and estado == "optimo":
        estado = "infactible"
        mensaje_estado = (
            "Problema infactible: las cuotas mínimas exceden la capacidad del taller o el presupuesto de envíos "
            f"(variables artificiales activas: {', '.join(art_activas)})."
        )

    # Extraer resultados reales
    cantidades = {m["var"]: valores_base[m["var"]] for m in data["modelos"]}
    total_equipos = sum(cantidades.values())
    costo_adquisicion = sum(m["costo_base"] * cantidades[m["var"]] for m in data["modelos"])
    costo_envios = total_equipos * data["costo_envio"]
    inversion_total = costo_adquisicion + costo_envios
    horas_usadas = sum(m["horas_taller"] * cantidades[m["var"]] for m in data["modelos"])
    ingreso_mensual = sum(m["comision_unit"] * cantidades[m["var"]] for m in data["modelos"])

    holgura_taller = valores_base.get("s4", Fraction(0))
    holgura_envios = valores_base.get("s5", Fraction(0))

    if ingreso_mensual > 0:
        payback_meses = float(inversion_total / ingreso_mensual)
        payback_dias = round(payback_meses * 30)
    else:
        payback_meses = None
        payback_dias = None

    # Precios sombra desde fila Z final
    col_idx_map = tab["col_index"]
    precios_sombra = []
    for idx, m in enumerate(data["modelos"], start=1):
        s_var = f"s{idx}"
        if s_var in col_idx_map:
            val_z = z_row[col_idx_map[s_var]]
            precios_sombra.append(
                {
                    "recurso": f"Cuota mínima {m['nombre']} ({s_var})",
                    "valor": val_z.to_str(),
                    "interpretacion": (
                        f"Aumentar en 1 unidad la cuota de {m['nombre']} cambia Z en {val_z.to_str()} Bs."
                        if data["modo"] == "min_costo"
                        else f"Reducir la cuota mínima o liberar 1 unidad cambia W en {val_z.to_str()} Bs."
                    ),
                }
            )
    for s_var, nombre_rec in (
        ("s4", "Capacidad del taller técnico (h)"),
        ("s5", "Presupuesto de envíos gratuitos (Bs)"),
    ):
        val_z = z_row[col_idx_map[s_var]]
        precios_sombra.append(
            {
                "recurso": f"{nombre_rec} ({s_var})",
                "valor": val_z.to_str(),
                "interpretacion": (
                    "Recurso con holgura disponible (precio sombra 0)."
                    if val_z.is_zero()
                    else f"Cada unidad adicional de este recurso mejora el objetivo en {val_z.to_str()} Bs."
                ),
            }
        )

    # Curva de recuperación 0..12 meses
    flujo_12_meses = [
        {
            "mes": mes,
            "flujo_neto": round(float(-inversion_total + ingreso_mensual * mes), 2),
        }
        for mes in range(13)
    ]

    comparativa_unitaria = [
        {
            "nombre": m["nombre"],
            "var": m["var"],
            "cantidad": float(cantidades[m["var"]]),
            "costo_hardware": float(m["costo_base"]),
            "costo_envio": float(data["costo_envio"]),
            "comision_mensual": float(m["comision_unit"]),
            "ingreso_total_modelo": float(m["comision_unit"] * cantidades[m["var"]]),
        }
        for m in data["modelos"]
    ]

    valor_objetivo = costo_adquisicion if data["modo"] == "min_costo" else ingreso_mensual

    return {
        "estado": estado,
        "mensaje_estado": mensaje_estado,
        "modo": data["modo"],
        "modelo_canonico": _build_canonical_text(data),
        "iteraciones": iteraciones,
        "resumen": {
            "cantidades": {k: float(v) for k, v in cantidades.items()},
            "total_equipos": float(total_equipos),
            "valor_objetivo": float(valor_objetivo),
            "costo_adquisicion": float(costo_adquisicion),
            "costo_envios": float(costo_envios),
            "inversion_total": float(inversion_total),
            "horas_usadas": float(horas_usadas),
            "horas_disponibles": float(data["horas_taller"]),
            "holgura_taller": float(holgura_taller),
            "presupuesto_envios": float(data["presupuesto_envio"]),
            "holgura_envios": float(holgura_envios),
            "ingreso_mensual": float(ingreso_mensual),
            "payback_meses": round(payback_meses, 2) if payback_meses is not None else None,
            "payback_dias": payback_dias,
        },
        "precios_sombra": precios_sombra,
        "flujo_12_meses": flujo_12_meses,
        "comparativa_unitaria": comparativa_unitaria,
    }
