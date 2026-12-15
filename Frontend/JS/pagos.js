// id -> nombre de cada usuario (para mostrar nombres en la tabla de pagos)
const nombresPagos = {};

// Crea una celda <td> con texto (textContent evita que se meta código HTML malicioso)
function celdaPago(texto, clase) {
    const td = document.createElement("td");
    td.textContent = texto;
    if (clase) td.className = clase;
    return td;
}

// Llena la lista de socios (solo miembros activos) y el diccionario de nombres
async function cargarSociosPagos() {
    const r = await api("/api/admin/usuarios/");
    if (!r.ok) return;
    const lista = document.getElementById("p-socio");
    lista.innerHTML = "";
    r.datos.forEach(u => {
        nombresPagos[u.id_usuario] = u.nombre_completo;
        if (u.rol === "MIEMBRO" && u.activo) {
        const opcion = document.createElement("option");
        opcion.value = u.id_usuario;
        opcion.textContent = `${u.numero_socio || "s/n"} - ${u.nombre_completo}`;
        lista.appendChild(opcion);
        }
    });
}

// Muestra los cargos NO liquidados del socio elegido, cada uno con una casilla para el monto a abonar
async function cargarCargosDelSocio() {
    const contenedor = document.getElementById("p-cargos");
    contenedor.innerHTML = "";
    const id = document.getElementById("p-socio").value;
    if (!id) return;

    const r = await api(`/api/admin/cargos/?id_usuario=${id}`);
    if (!r.ok) return;
    const pendientes = r.datos.filter(c => c.estatus !== "LIQUIDADO");
    if (pendientes.length === 0) {
        contenedor.textContent = "Este socio no tiene cargos pendientes.";
        return;
    }
    // Dos columnas lado a lado: cuotas mensuales y cargos extraordinarios
    const grupos = [
        { titulo: "Cuotas mensuales", tipo: "CUOTA_MENSUAL" },
        { titulo: "Cargos extraordinarios", tipo: "EXTRAORDINARIO" },
    ];
    const columnas = document.createElement("div");
    columnas.className = "columnas-cargos";
    grupos.forEach(g => {
        const columna = document.createElement("div");
        const titulo = document.createElement("div");
        titulo.className = "grupo-cargos";
        titulo.textContent = g.titulo;
        columna.appendChild(titulo);
        const delGrupo = pendientes.filter(c => c.tipo_cargo === g.tipo);
        if (delGrupo.length === 0) {
            const vacio = document.createElement("p");
            vacio.className = "sin-cargos";
            vacio.textContent = "Sin cargos pendientes";
            columna.appendChild(vacio);
        }
        delGrupo.forEach(c => agregarFilaCargo(columna, c));
        columnas.appendChild(columna);
    });
    contenedor.innerHTML = "";
    contenedor.appendChild(columnas);
}

// Una fila de cargo: texto con el saldo y la casilla para el monto a abonar
function agregarFilaCargo(contenedor, c) {
    const fila = document.createElement("div");
    fila.className = "fila-cargo";
    const texto = document.createElement("span");
    texto.textContent = `#${c.id_cargo} ${c.concepto} - saldo ${pesos(c.saldo_pendiente)}`;
    const entrada = document.createElement("input");
    entrada.type = "number";
    entrada.step = "0.01";
    entrada.min = "0";
    entrada.max = c.saldo_pendiente;     // no deja escribir más que el saldo
    entrada.placeholder = "Monto";
    entrada.dataset.idCargo = c.id_cargo;
    fila.appendChild(texto);
    fila.appendChild(entrada);
    contenedor.appendChild(fila);
}

// Tabla de pagos con botón Cancelar
async function cargarPagos() {
    const r = await api("/api/admin/pagos/");
    if (!r.ok) return;
    const cuerpo = document.getElementById("tabla-pagos");
    cuerpo.innerHTML = "";
    r.datos.forEach(p => {
        const fila = document.createElement("tr");
        if (p.cancelado) fila.className = "cancelado";
        fila.appendChild(celdaPago(p.id_pago));
        fila.appendChild(celdaPago(nombresPagos[p.usuario] || `Usuario ${p.usuario}`));
        fila.appendChild(celdaPago(new Date(p.fecha_pago).toLocaleString("es-MX")));
        fila.appendChild(celdaPago(pesos(p.monto_total_recibido), "num"));
        fila.appendChild(celdaPago(p.metodo_pago));
        fila.appendChild(celdaPago(p.cancelado ? "Cancelado" : "Válido"));

        const tdAccion = document.createElement("td");
        if (!p.cancelado) {
        const boton = document.createElement("button");
        boton.className = "btn-chico";
        boton.textContent = "Cancelar";
        boton.addEventListener("click", () => cancelarPago(p.id_pago));
        tdAccion.appendChild(boton);
        }
        fila.appendChild(tdAccion);
        cuerpo.appendChild(fila);
    });
}

// Después de registrar o cancelar, refrescamos todo lo que cambió
function refrescarTodo() {
    cargarCargosDelSocio();
    cargarPagos();
    if (typeof cargarCargos === "function") cargarCargos();      // tabla de la pestaña Cargos
    if (typeof cargarResumen === "function") cargarResumen();    // tarjetas del Resumen
}

// Cancelar un pago: pide el motivo y llama a POST /api/admin/pagos/<id>/cancelar/
async function cancelarPago(id) {
    const motivo = window.prompt("Motivo de la cancelación:");
    if (!motivo) return;
    const mensaje = document.getElementById("p-mensaje");
    const r = await api(`/api/admin/pagos/${id}/cancelar/`, { method: "POST", body: { motivo } });
    if (r.ok) {
        mensaje.className = "mensaje ok";
        mensaje.textContent = `Pago #${id} cancelado`;
        refrescarTodo();
    } else {
        mensaje.className = "mensaje error";
        mensaje.textContent = textoError(r.datos);     // textoError viene de cargos.js
    }
}

// Al cambiar de socio, se recargan sus cargos pendientes
document.getElementById("p-socio").addEventListener("change", cargarCargosDelSocio);

// Registrar el pago: POST /api/admin/pagos/
document.getElementById("form-pago").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const mensaje = document.getElementById("p-mensaje");

    // Solo los cargos donde se escribió un monto mayor a 0
    const aplicaciones = [...document.querySelectorAll("#p-cargos input")]
        .filter(i => Number(i.value) > 0)
        .map(i => ({ id_cargo: Number(i.dataset.idCargo), monto: i.value }));

    if (aplicaciones.length === 0) {
        mensaje.className = "mensaje error";
        mensaje.textContent = "Escribe un monto en al menos un cargo";
        return;
    }

    const r = await api("/api/admin/pagos/", {
        method: "POST",
        body: {
        id_usuario: Number(document.getElementById("p-socio").value),
        metodo_pago: document.getElementById("p-metodo").value,
        referencia: document.getElementById("p-referencia").value || null,
        aplicaciones: aplicaciones,
        },
    });

    if (r.ok) {
        mensaje.className = "mensaje ok";
        mensaje.textContent = `Pago registrado (recibo #${r.datos.id_pago})`;
        document.getElementById("p-referencia").value = "";
        refrescarTodo();
    } else {
        mensaje.className = "mensaje error";
        mensaje.textContent = textoError(r.datos);
    }
});

// Al abrir el panel: primero los socios, luego sus cargos pendientes y la tabla de pagos
cargarSociosPagos().then(() => { cargarCargosDelSocio(); cargarPagos(); });