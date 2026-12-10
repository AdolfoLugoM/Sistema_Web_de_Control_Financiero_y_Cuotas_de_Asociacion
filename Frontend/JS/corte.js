// Crea una celda <td> con texto (textContent evita que se meta código HTML malicioso)
function celdaCorte(texto, clase) {
    const td = document.createElement("td");
    td.textContent = texto;
    if (clase) td.className = clase;
    return td;
}

// Llena una tabla con filas (lista de listas). La última columna se alinea a la derecha (es el dinero).
function llenarTabla(idCuerpo, filas) {
    const cuerpo = document.getElementById(idCuerpo);
    cuerpo.innerHTML = "";
    if (filas.length === 0) {
        const tr = document.createElement("tr");
        tr.appendChild(celdaCorte("Sin movimientos"));
        cuerpo.appendChild(tr);
        return;
    }
    filas.forEach(fila => {
        const tr = document.createElement("tr");
        fila.forEach((texto, i) => tr.appendChild(celdaCorte(texto, i === fila.length - 1 ? "num" : "")));
        cuerpo.appendChild(tr);
    });
}

// Fechas por defecto: del día 1 del mes actual a hoy (hoy() viene de cargos.js)
document.getElementById("k-hasta").value = hoy();
document.getElementById("k-desde").value = hoy().slice(0, 8) + "01";

// Ver corte: GET /api/admin/reportes/corte-caja/?desde=...&hasta=...
document.getElementById("form-corte").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const mensaje = document.getElementById("k-mensaje");
    const desde = document.getElementById("k-desde").value;
    const hasta = document.getElementById("k-hasta").value;
    mensaje.textContent = "";

    if (hasta < desde) {                      // las fechas AAAA-MM-DD se pueden comparar como texto
        mensaje.className = "mensaje error";
        mensaje.textContent = "La fecha final no puede ser menor a la inicial";
        return;
    }

    const r = await api(`/api/admin/reportes/corte-caja/?desde=${desde}&hasta=${hasta}`);
    if (!r.ok) {
        mensaje.className = "mensaje error";
        mensaje.textContent = textoError(r.datos);       // textoError viene de cargos.js
        return;
    }
    const c = r.datos;
    document.getElementById("k-inicial").textContent = pesos(c.saldo_inicial);
    document.getElementById("k-ingresos").textContent = pesos(c.total_ingresos);
    document.getElementById("k-egresos").textContent = pesos(c.total_egresos);
    document.getElementById("k-neto").textContent = pesos(c.flujo_neto);
    document.getElementById("k-final").textContent = pesos(c.saldo_final);

    llenarTabla("t-metodo", c.ingresos_por_metodo.map(f => [f.metodo_pago, pesos(f.total)]));
    llenarTabla("t-miembro", c.ingresos_por_miembro.map(f =>
        [f.usuario__numero_socio || "s/n", f.usuario__nombre_completo, pesos(f.total)]));
    llenarTabla("t-concepto", c.ingresos_por_concepto.map(f =>
        [f.cargo__tipo_cargo, f.cargo__concepto, pesos(f.total)]));
    llenarTabla("t-categoria", c.egresos_por_categoria.map(f => [f.categoria, pesos(f.total)]));

    // Enlace de descarga: el navegador manda la cookie de sesión y baja el archivo CSV
    const enlace = document.getElementById("k-csv");
    enlace.href = `/api/admin/reportes/corte-caja/csv/?desde=${desde}&hasta=${hasta}`;
    enlace.classList.remove("oculto");
});