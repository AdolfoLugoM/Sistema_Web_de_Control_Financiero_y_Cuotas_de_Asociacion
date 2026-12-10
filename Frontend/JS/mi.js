// Convierte "200.00" en "$200.00" (pesos mexicanos)
function pesos(texto) {
    return new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN" }).format(Number(texto));
}

// Crea una celda <td> con texto (textContent evita que se meta código HTML malicioso)
function celda(texto, clase) {
    const td = document.createElement("td");
    td.textContent = texto;
    if (clase) td.className = clase;
    return td;
}

// Botón Salir: cierra la sesión y regresa al login
document.getElementById("btn-salir").addEventListener("click", async () => {
    await api("/api/auth/logout/", { method: "POST" });
    window.location.href = "/";
});

// Tarjetas de resumen. También sirve de guardia: sin sesión de miembro, vuelve al login.
async function cargarResumen() {
    const r = await api("/api/mi/cargos/resumen/");
    if (r.status === 401 || r.status === 403) {
        window.location.href = "/";
        return;
    }
    document.getElementById("saldo-total").textContent = pesos(r.datos.saldo_pendiente_total);
    document.getElementById("abiertos").textContent = r.datos.cargos_abiertos;
}

// Tabla de mis cargos
async function cargarCargos() {
    const r = await api("/api/mi/cargos/");
    if (!r.ok) return;
    const cuerpo = document.getElementById("tabla-cargos");
    cuerpo.innerHTML = "";
    if (r.datos.length === 0) {
        const fila = document.createElement("tr");
        fila.appendChild(celda("Todavía no tienes cargos"));
        cuerpo.appendChild(fila);
        return;
    }
    r.datos.forEach(c => {
        const fila = document.createElement("tr");
        fila.appendChild(celda(c.concepto));
        fila.appendChild(celda(c.fecha_emision));
        fila.appendChild(celda(c.fecha_vencimiento || "-"));
        fila.appendChild(celda(pesos(c.monto_total), "num"));
        fila.appendChild(celda(pesos(c.monto_pagado), "num"));
        fila.appendChild(celda(pesos(c.saldo_pendiente), "num"));
        const tdEstatus = document.createElement("td");
        const etiqueta = document.createElement("span");
        etiqueta.className = `etiqueta ${c.estatus}`;
        etiqueta.textContent = c.estatus;
        tdEstatus.appendChild(etiqueta);
        fila.appendChild(tdEstatus);
        cuerpo.appendChild(fila);
    });
}

// Tabla de mis pagos
async function cargarPagos() {
    const r = await api("/api/mi/pagos/");
    if (!r.ok) return;
    const cuerpo = document.getElementById("tabla-pagos");
    cuerpo.innerHTML = "";
    if (r.datos.length === 0) {
        const fila = document.createElement("tr");
        fila.appendChild(celda("Todavía no tienes pagos"));
        cuerpo.appendChild(fila);
        return;
    }
    r.datos.forEach(p => {
        const fila = document.createElement("tr");
        fila.appendChild(celda(new Date(p.fecha_pago).toLocaleString("es-MX")));
        fila.appendChild(celda(pesos(p.monto_total_recibido), "num"));
        fila.appendChild(celda(p.metodo_pago));
        fila.appendChild(celda(p.referencia || "-"));
        fila.appendChild(celda(p.cancelado ? "Cancelado" : "Válido"));
        cuerpo.appendChild(fila);
    });
}

cargarResumen();
cargarCargos();
cargarPagos();