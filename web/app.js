"use strict";

let currentData = null;
let lastResult = null;

const $ = (id) => document.getElementById(id);

function fmtBs(val) {
  return `${Number(val).toLocaleString("es-BO", { maximumFractionDigits: 2 })} Bs`;
}

function fmtNum(val) {
  return Number(val).toLocaleString("es-BO", { maximumFractionDigits: 2 });
}

function showStatus(text, isError = false) {
  const banner = $("status-banner");
  banner.textContent = text;
  banner.className = `mensaje-estado ${isError ? "error" : "ok"}`;
}

function renderModelInputs(modelos) {
  const tbody = $("tbody-modelos");
  tbody.innerHTML = "";
  modelos.forEach((m, idx) => {
    const tr = document.createElement("tr");

    const tdVar = document.createElement("td");
    const strong = document.createElement("strong");
    strong.textContent = m.id;
    tdVar.appendChild(strong);
    tr.appendChild(tdVar);

    const fields = [
      { key: "nombre", type: "text", step: null, min: null },
      { key: "costo_base", type: "number", step: "1", min: "0" },
      { key: "horas_taller", type: "number", step: "0.1", min: "0.1" },
      { key: "cuota_minima", type: "number", step: "1", min: "0" },
      { key: "cobros_mes", type: "number", step: "100", min: "0" },
      { key: "comision_pct", type: "number", step: "0.1", min: "0" },
    ];

    fields.forEach((f) => {
      const td = document.createElement("td");
      const input = document.createElement("input");
      input.type = f.type;
      input.value = m[f.key];
      input.dataset.index = String(idx);
      input.dataset.field = f.key;
      if (f.step) input.step = f.step;
      if (f.min) input.min = f.min;
      td.appendChild(input);
      tr.appendChild(td);
    });

    tbody.appendChild(tr);
  });
}

function readPayloadFromForm() {
  const modelos = currentData.modelos.map((m) => ({ ...m }));
  const inputs = $("tbody-modelos").querySelectorAll("input");
  inputs.forEach((inp) => {
    const idx = Number(inp.dataset.index);
    const field = inp.dataset.field;
    modelos[idx][field] = inp.type === "number" ? Number(inp.value) : inp.value.trim();
  });

  return {
    modo: $("select-modo").value,
    horas_taller: Number($("input-horas").value),
    presupuesto_envio: Number($("input-presupuesto").value),
    costo_envio_unitario: Number($("input-envio").value),
    modelos,
  };
}

function renderKPIs(res) {
  const r = res.resumen;
  const esMin = res.modo === "min_costo";
  const items = [
    {
      label: esMin ? "Costo mínimo (Z*)" : "Comisión máxima (W*)",
      value: fmtBs(r.valor_objetivo),
      sub: `${fmtNum(r.total_equipos)} equipos en total`,
    },
    {
      label: "Cantidades (x₁, x₂, x₃)",
      value: `${fmtNum(r.cantidades.x1)} / ${fmtNum(r.cantidades.x2)} / ${fmtNum(r.cantidades.x3)}`,
      sub: "Mini D / Pro / Lite",
    },
    {
      label: "Inversión total (con envíos)",
      value: fmtBs(r.inversion_total),
      sub: `Solo envíos: ${fmtBs(r.costo_envios)}`,
    },
    {
      label: "Comisión mensual estimada",
      value: fmtBs(r.ingreso_mensual),
      sub: "Ingreso por mes",
    },
    {
      label: "Tiempo de recuperación (Payback)",
      value: r.payback_meses !== null ? `${r.payback_meses} meses` : "N/A",
      sub: r.payback_dias !== null ? `Unos ${r.payback_dias} días aprox.` : "Sin comisiones",
    },
    {
      label: "Recursos sobrantes (holgura)",
      value: `${fmtNum(r.holgura_taller)} h | ${fmtBs(r.holgura_envios)}`,
      sub: `Taller usado: ${fmtNum(r.horas_usadas)} de ${fmtNum(r.horas_disponibles)} h`,
    },
  ];

  const grid = $("kpi-grid");
  grid.innerHTML = "";
  items.forEach((c) => {
    const div = document.createElement("div");
    div.className = "resumen-item";

    const lbl = document.createElement("div");
    lbl.className = "resumen-titulo";
    lbl.textContent = c.label;

    const val = document.createElement("div");
    val.className = "resumen-dato";
    val.textContent = c.value;

    const sub = document.createElement("div");
    sub.className = "resumen-detalle";
    sub.textContent = c.sub;

    div.append(lbl, val, sub);
    grid.appendChild(div);
  });
}

function renderCanonical(modelo) {
  const box = $("canonical-box");
  box.innerHTML = "";

  const pObj = document.createElement("p");
  const strong = document.createElement("strong");
  strong.textContent = modelo.objetivo;
  pObj.appendChild(strong);
  box.appendChild(pObj);

  modelo.restricciones.forEach((line) => {
    const p = document.createElement("p");
    p.textContent = line;
    box.appendChild(p);
  });
}

function renderPlanAndShadow(res) {
  const r = res.resumen;
  const tbodyPlan = $("tbody-plan");
  tbodyPlan.innerHTML = "";

  const rows = [
    ...res.comparativa_unitaria.map((m) => [
      `${m.nombre} (${m.var}*)`,
      `${fmtNum(m.cantidad)} unid.`,
      `Comisión: ${fmtBs(m.ingreso_total_modelo)}/mes`,
    ]),
    [
      "Uso de Taller Técnico",
      `${fmtNum(r.horas_usadas)} h / ${fmtNum(r.horas_disponibles)} h`,
      `Holgura libre (s4): ${fmtNum(r.holgura_taller)} h`,
    ],
    [
      "Presupuesto de Envíos",
      `${fmtBs(r.costo_envios)} / ${fmtBs(r.presupuesto_envios)}`,
      `Holgura sin gastar (s5): ${fmtBs(r.holgura_envios)}`,
    ],
  ];

  rows.forEach((cols) => {
    const tr = document.createElement("tr");
    cols.forEach((text, i) => {
      const td = document.createElement("td");
      td.textContent = text;
      if (i === 1) td.style.fontWeight = "700";
      tr.appendChild(td);
    });
    tbodyPlan.appendChild(tr);
  });

  const tbodySombra = $("tbody-sombra");
  tbodySombra.innerHTML = "";
  res.precios_sombra.forEach((ps) => {
    const tr = document.createElement("tr");
    [ps.recurso, ps.valor, ps.interpretacion].forEach((txt, i) => {
      const td = document.createElement("td");
      td.textContent = txt;
      if (i === 1) td.style.fontWeight = "700";
      tr.appendChild(td);
    });
    tbodySombra.appendChild(tr);
  });
}

function renderIteraciones(iteraciones) {
  const container = $("iteraciones-container");
  container.innerHTML = "";

  iteraciones.forEach((it) => {
    const card = document.createElement("article");
    card.className = "iteracion-card";

    const h3 = document.createElement("h3");
    h3.textContent = it.titulo;
    card.appendChild(h3);

    const pNota = document.createElement("p");
    pNota.className = "iteracion-nota";
    pNota.textContent = it.nota;
    card.appendChild(pNota);

    const enterColIdx = it.entra ? it.columnas.indexOf(it.entra) : -1;

    const wrap = document.createElement("div");
    wrap.className = "table-wrap";
    const table = document.createElement("table");
    table.className = "simplex-table";

    const thead = document.createElement("thead");
    const trHead = document.createElement("tr");
    const thBase = document.createElement("th");
    thBase.textContent = "Base";
    trHead.appendChild(thBase);

    it.columnas.forEach((col, cIdx) => {
      const th = document.createElement("th");
      th.textContent = col;
      if (cIdx === enterColIdx) th.classList.add("col-enter");
      trHead.appendChild(th);
    });
    thead.appendChild(trHead);
    table.appendChild(thead);

    const tbody = document.createElement("tbody");

    // Fila Z
    const trZ = document.createElement("tr");
    trZ.className = "z-row";
    const tdZBase = document.createElement("td");
    tdZBase.className = "base-col";
    tdZBase.textContent = "Z";
    trZ.appendChild(tdZBase);
    it.fila_z.forEach((val, cIdx) => {
      const td = document.createElement("td");
      td.textContent = val;
      if (cIdx === enterColIdx) td.classList.add("col-enter");
      trZ.appendChild(td);
    });
    tbody.appendChild(trZ);

    // Filas de restricciones
    it.filas.forEach((f) => {
      const tr = document.createElement("tr");
      const isLeave = it.sale && f.base === it.sale;
      if (isLeave) tr.classList.add("row-leave");

      const tdB = document.createElement("td");
      tdB.className = "base-col";
      tdB.textContent = f.base;
      tr.appendChild(tdB);

      f.valores.forEach((val, cIdx) => {
        const td = document.createElement("td");
        td.textContent = val;
        if (cIdx === enterColIdx) td.classList.add("col-enter");
        if (isLeave && cIdx === enterColIdx) td.classList.add("cell-pivot");
        tr.appendChild(td);
      });
      tbody.appendChild(tr);
    });

    table.appendChild(tbody);
    wrap.appendChild(table);
    card.appendChild(wrap);

    if (it.cocientes.length > 0 || it.operaciones.length > 0) {
      const meta = document.createElement("div");
      meta.className = "iter-meta";

      if (it.cocientes.length > 0) {
        const divCoc = document.createElement("div");
        const titleC = document.createElement("strong");
        titleC.textContent = "Prueba de cocientes (θ = Sol. / a_ij):";
        divCoc.appendChild(titleC);
        const ul = document.createElement("ul");
        it.cocientes.forEach((c) => {
          const li = document.createElement("li");
          li.textContent = `${c.fila}: ${c.rhs} / ${c.a_ij} = ${c.theta}`;
          ul.appendChild(li);
        });
        divCoc.appendChild(ul);
        meta.appendChild(divCoc);
      }

      if (it.operaciones.length > 0) {
        const divOps = document.createElement("div");
        const titleO = document.createElement("strong");
        titleO.textContent = "Operaciones de fila:";
        divOps.appendChild(titleO);
        const ul = document.createElement("ul");
        it.operaciones.forEach((op) => {
          const li = document.createElement("li");
          li.textContent = op;
          ul.appendChild(li);
        });
        divOps.appendChild(ul);
        meta.appendChild(divOps);
      }

      card.appendChild(meta);
    }

    container.appendChild(card);
  });
}

function drawPaybackChart(res) {
  const canvas = $("chart-payback");
  const ctx = canvas.getContext("2d");
  const w = canvas.width;
  const h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  const pts = res.flujo_12_meses;
  const vals = pts.map((p) => p.flujo_neto);
  const minVal = Math.min(...vals, 0);
  const maxVal = Math.max(...vals, 1000);
  const pad = { top: 28, right: 26, bottom: 42, left: 74 };
  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;

  const xPos = (mes) => pad.left + (mes / 12) * plotW;
  const yPos = (val) => pad.top + ((maxVal - val) / (maxVal - minVal || 1)) * plotH;

  // Grilla horizontal
  ctx.strokeStyle = "#dddddd";
  ctx.fillStyle = "#444444";
  ctx.font = "12px Arial, sans-serif";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 4; i++) {
    const v = minVal + ((maxVal - minVal) * i) / 4;
    const y = yPos(v);
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(w - pad.right, y);
    ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillText(Math.round(v).toLocaleString("es-BO"), pad.left - 8, y + 4);
  }

  // Ejes simples
  ctx.strokeStyle = "#666666";
  ctx.beginPath();
  ctx.moveTo(pad.left, pad.top);
  ctx.lineTo(pad.left, h - pad.bottom);
  ctx.lineTo(w - pad.right, h - pad.bottom);
  ctx.stroke();

  // Eje X (meses 0..12)
  ctx.fillStyle = "#333333";
  ctx.textAlign = "center";
  for (let m = 0; m <= 12; m += 2) {
    const x = xPos(m);
    ctx.fillText(`Mes ${m}`, x, h - 16);
  }

  // Línea de equilibrio (0 Bs)
  const yZero = yPos(0);
  ctx.save();
  ctx.setLineDash([5, 4]);
  ctx.strokeStyle = "#b22222";
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(pad.left, yZero);
  ctx.lineTo(w - pad.right, yZero);
  ctx.stroke();
  ctx.restore();

  // Curva de flujo neto acumulado
  ctx.strokeStyle = "#2b5b84";
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  pts.forEach((p, idx) => {
    const x = xPos(p.mes);
    const y = yPos(p.flujo_neto);
    if (idx === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();

  // Punto de equilibrio (Payback)
  const pb = res.resumen.payback_meses;
  if (pb !== null && pb >= 0 && pb <= 12) {
    const xPb = xPos(pb);
    ctx.fillStyle = "#2e7d32";
    ctx.beginPath();
    ctx.arc(xPb, yZero, 5, 0, Math.PI * 2);
    ctx.fill();

    ctx.fillStyle = "#1b5e20";
    ctx.font = "bold 12px Arial, sans-serif";
    ctx.textAlign = pb > 8 ? "right" : "left";
    ctx.fillText(
      `Equilibrio: ${pb} meses (${res.resumen.payback_dias} días)`,
      xPb + (pb > 8 ? -10 : 10),
      yZero - 12
    );
  }
}

function drawComparativaChart(res) {
  const canvas = $("chart-comparativa");
  const ctx = canvas.getContext("2d");
  const w = canvas.width;
  const h = canvas.height;
  ctx.clearRect(0, 0, w, h);

  const items = res.comparativa_unitaria;
  const maxVal = Math.max(
    ...items.flatMap((i) => [i.costo_hardware, i.costo_envio, i.comision_mensual]),
    100
  ) * 1.15;

  const pad = { top: 36, right: 20, bottom: 52, left: 60 };
  const plotW = w - pad.left - pad.right;
  const plotH = h - pad.top - pad.bottom;
  const yPos = (val) => pad.top + ((maxVal - val) / maxVal) * plotH;

  // Grilla
  ctx.strokeStyle = "#dddddd";
  ctx.fillStyle = "#444444";
  ctx.font = "12px Arial, sans-serif";
  for (let i = 0; i <= 4; i++) {
    const v = (maxVal * i) / 4;
    const y = yPos(v);
    ctx.beginPath();
    ctx.moveTo(pad.left, y);
    ctx.lineTo(w - pad.right, y);
    ctx.stroke();
    ctx.textAlign = "right";
    ctx.fillText(Math.round(v), pad.left - 8, y + 4);
  }

  // Ejes simples
  ctx.strokeStyle = "#666666";
  ctx.beginPath();
  ctx.moveTo(pad.left, pad.top);
  ctx.lineTo(pad.left, h - pad.bottom);
  ctx.lineTo(w - pad.right, h - pad.bottom);
  ctx.stroke();

  // Leyenda
  const series = [
    { key: "costo_hardware", label: "Hardware (Bs)", color: "#2b5b84" },
    { key: "costo_envio", label: "Envío (Bs)", color: "#c0392b" },
    { key: "comision_mensual", label: "Comisión 1%/mes", color: "#2e7d32" },
  ];

  let legX = pad.left;
  series.forEach((s) => {
    ctx.fillStyle = s.color;
    ctx.fillRect(legX, 10, 12, 12);
    ctx.fillStyle = "#222222";
    ctx.textAlign = "left";
    ctx.fillText(s.label, legX + 16, 20);
    legX += 135;
  });

  // Barras agrupadas
  const groupW = plotW / items.length;
  const barW = Math.min(36, (groupW - 28) / 3);

  items.forEach((item, idx) => {
    const center = pad.left + groupW * idx + groupW / 2;
    const startX = center - (barW * 3 + 8) / 2;

    series.forEach((s, sIdx) => {
      const val = item[s.key];
      const bx = startX + sIdx * (barW + 4);
      const by = yPos(val);
      const bh = pad.top + plotH - by;

      ctx.fillStyle = s.color;
      ctx.fillRect(bx, by, barW, bh);

      ctx.fillStyle = "#222222";
      ctx.font = "bold 11px Arial, sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(`${Math.round(val)}`, bx + barW / 2, by - 5);
    });

    ctx.fillStyle = "#1f3f5c";
    ctx.font = "bold 12px Arial, sans-serif";
    ctx.textAlign = "center";
    ctx.fillText(item.nombre, center, h - 20);
  });
}

function renderAll(res) {
  lastResult = res;
  const isError = res.estado !== "optimo";
  showStatus(res.mensaje_estado, isError);
  renderKPIs(res);
  renderCanonical(res.modelo_canonico);
  renderPlanAndShadow(res);
  renderIteraciones(res.iteraciones);
  drawPaybackChart(res);
  drawComparativaChart(res);
}

async function solveCurrentModel() {
  try {
    const payload = readPayloadFromForm();
    const resp = await fetch("/api/resolver", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok) {
      showStatus(data.error || "No se pudo resolver el modelo.", true);
      return;
    }
    renderAll(data);
  } catch (err) {
    showStatus(`Error de conexión con el servidor Python: ${err.message}`, true);
  }
}

async function loadDefaultCase() {
  const resp = await fetch("/api/default");
  currentData = await resp.json();
  $("select-modo").value = currentData.modo;
  $("input-horas").value = currentData.horas_taller;
  $("input-presupuesto").value = currentData.presupuesto_envio;
  $("input-envio").value = currentData.costo_envio_unitario;
  renderModelInputs(currentData.modelos);
  await solveCurrentModel();
}

function exportCsv() {
  if (!lastResult) return;
  const r = lastResult.resumen;
  const lines = [
    ["SoundPay Bolivia - Reporte de Optimización (Método de la Gran M)"],
    ["Estado", lastResult.mensaje_estado],
    ["Modo", lastResult.modo],
    [],
    ["Modelo", "Cantidad Optima", "Costo Hardware (Bs)", "Envio Unitario (Bs)", "Comision Mensual Unit (Bs)", "Ingreso Mensual Total (Bs)"],
    ...lastResult.comparativa_unitaria.map((m) => [
      m.nombre,
      m.cantidad,
      m.costo_hardware,
      m.costo_envio,
      m.comision_mensual,
      m.ingreso_total_modelo,
    ]),
    [],
    ["Resumen Financiero y Recursos", "Valor"],
    ["Total Equipos", r.total_equipos],
    ["Costo Adquisicion (Bs)", r.costo_adquisicion],
    ["Costo Envios (Bs)", r.costo_envios],
    ["Inversion Total (Bs)", r.inversion_total],
    ["Horas Taller Usadas", r.horas_usadas],
    ["Holgura Taller (s4)", r.holgura_taller],
    ["Holgura Envios (s5)", r.holgura_envios],
    ["Ingreso Mensual Comisiones (Bs)", r.ingreso_mensual],
    ["Payback (meses)", r.payback_meses ?? "N/A"],
    ["Payback (dias)", r.payback_dias ?? "N/A"],
  ];

  const csvContent = "\uFEFF" + lines.map((row) => row.join(";")).join("\n");
  const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "SoundPay_Optimizacion_GranM.csv";
  link.click();
  URL.revokeObjectURL(url);
}

function initTabs() {
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      $(`tab-${btn.dataset.tab}`).classList.add("active");
      if (btn.dataset.tab === "graficos" && lastResult) {
        drawPaybackChart(lastResult);
        drawComparativaChart(lastResult);
      }
    });
  });
}

document.addEventListener("DOMContentLoaded", () => {
  initTabs();
  $("btn-resolver").addEventListener("click", solveCurrentModel);
  $("btn-reset").addEventListener("click", loadDefaultCase);
  $("btn-csv").addEventListener("click", exportCsv);
  $("btn-print").addEventListener("click", () => window.print());
  $("select-modo").addEventListener("change", solveCurrentModel);
  loadDefaultCase();
});
