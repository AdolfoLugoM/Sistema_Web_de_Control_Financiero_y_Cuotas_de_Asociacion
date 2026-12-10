// Crea una celda <td> con texto (textContent evita que se meta código HTML malicioso)
function celdaEgreso(texto, clase) {
    const td = document.createElement("td");
    td.textContent = texto;
    if (clase) td.className = clase;
    return td;
}

// Tabla de egresos (GET /api/admin/egresos/)
async function cargarEgresos() {
    const r = await api("/api/admin/egresos/");
    if (!r.ok) return;
    const cuerpo = document.getElementById("tabla-egresos");
    cuerpo.innerHTML = "";
    r.datos.forEach(e => {
        const fila = document.createElement("tr");
        fila.appendChild(celdaEgreso(e.id_egreso));
        fila.appendChild(celdaEgreso(new Date(e.fecha_egreso).toLocaleString("es-MX")));
        fila.appendChild(celdaEgreso(e.concepto));
        fila.appendChild(celdaEgreso(e.categoria));
        fila.appendChild(celdaEgreso(pesos(e.monto), "num"));
        fila.appendChild(celdaEgreso(e.comprobante_ref || "-"));
        // nombresPagos (de pagos.js) tiene id -> nombre de cada usuario
        fila.appendChild(celdaEgreso(nombresPagos[e.registrado_por] || `Usuario ${e.registrado_por}`));
        cuerpo.appendChild(fila);
    });
}

// Registrar un egreso (POST /api/admin/egresos/). No mandamos fecha: el servidor pone la de ahora.
document.getElementById("form-egreso").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const mensaje = document.getElementById("e-mensaje");
    const r = await api("/api/admin/egresos/", {
        method: "POST",
        body: {
        concepto: document.getElementById("e-concepto").value,
        categoria: document.getElementById("e-categoria").value,
        monto: document.getElementById("e-monto").value,
        comprobante_ref: document.getElementById("e-comprobante").value || null,
        },
    });

    if (r.ok) {
        mensaje.className = "mensaje ok";
        mensaje.textContent = `Egreso registrado (#${r.datos.id_egreso})`;
        document.getElementById("form-egreso").reset();
        cargarEgresos();
        if (typeof cargarResumen === "function") cargarResumen();   // actualiza el saldo del Resumen
    } else {
        mensaje.className = "mensaje error";
        mensaje.textContent = textoError(r.datos);                   // textoError viene de cargos.js
    }
});

// Al abrir el panel: primero los nombres de usuarios (para "Registró") y luego la tabla
cargarSociosPagos().then(cargarEgresos);