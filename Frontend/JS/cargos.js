// Aquí guardamos id -> nombre de cada usuario, para mostrar nombres en la tabla
const nombresSocios = {};

// Convierte un error de la API (por ejemplo {"monto_total": ["..."]}) en texto legible
function textoError(datos) {
    if (!datos) return "Error desconocido";
    if (typeof datos === "string") return datos;
    if (datos.detail) return datos.detail;
    return Object.entries(datos)
        .map(([campo, msg]) => `${campo}: ${Array.isArray(msg) ? msg.join(" ") : msg}`)
        .join(" | ");
}

// Llena la lista desplegable de socios y el diccionario de nombres
async function cargarSocios() {
    const r = await api("/api/admin/usuarios/");
    if (!r.ok) return;
    const lista = document.getElementById("c-socio");
    lista.innerHTML = "";
        // Primera opción: el cargo se asigna a todos los miembros activos
    const todos = document.createElement("option");
    todos.value = "TODOS";
    todos.textContent = "Todo el padrón (solo extraordinario)";
    lista.appendChild(todos);
    r.datos.forEach(u => {
        nombresSocios[u.id_usuario] = u.nombre_completo;
        if (u.rol === "MIEMBRO" && u.activo) {
        const opcion = document.createElement("option");
        opcion.value = u.id_usuario;
        opcion.textContent = `${u.numero_socio || "s/n"} - ${u.nombre_completo}`;
        lista.appendChild(opcion);
        }
    });
}

// Crea una celda <td> con texto (textContent evita que se meta código HTML malicioso)
function celda(texto, clase) {
    const td = document.createElement("td");
    td.textContent = texto;
    if (clase) td.className = clase;
    return td;
}

// Pide los cargos a la API y arma las filas de la tabla
async function cargarCargos() {
    const r = await api("/api/admin/cargos/");
    if (!r.ok) return;
    const cuerpo = document.getElementById("tabla-cargos");
    cuerpo.innerHTML = "";
    r.datos.forEach(c => {
        const fila = document.createElement("tr");
        fila.appendChild(celda(c.id_cargo));
        fila.appendChild(celda(nombresSocios[c.usuario] || `Usuario ${c.usuario}`));
        fila.appendChild(celda(c.concepto));
        fila.appendChild(celda(c.fecha_emision));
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

// Fecha de hoy en formato AAAA-MM-DD (hora local) para precargar el formulario
function hoy() {
    const d = new Date();
    const mes = String(d.getMonth() + 1).padStart(2, "0");
    const dia = String(d.getDate()).padStart(2, "0");
    return `${d.getFullYear()}-${mes}-${dia}`;
}
document.getElementById("c-emision").value = hoy();

// Envío del formulario: crea el cargo con POST /api/admin/cargos/
document.getElementById("form-cargo").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const mensaje = document.getElementById("c-mensaje");
    const valor = (id) => document.getElementById(id).value;
    const paraTodos = valor("c-socio") === "TODOS";

    const r = await api("/api/admin/cargos/", {
        method: "POST",
        body: {
        id_usuario: paraTodos ? null : Number(valor("c-socio")),
        todo_el_padron: paraTodos,
        tipo_cargo: valor("c-tipo"),
        concepto: valor("c-concepto"),
        monto_total: valor("c-monto"),
        periodo_mes: valor("c-mes") ? Number(valor("c-mes")) : null,
        periodo_anio: valor("c-anio") ? Number(valor("c-anio")) : null,
        fecha_emision: valor("c-emision"),
        fecha_vencimiento: valor("c-vence") || null,
        },
    });

    if (r.ok) {
        mensaje.className = "mensaje ok";
        // En el padrón la API devuelve una lista: decimos cuántos cargos se crearon
        mensaje.textContent = paraTodos
            ? `Cargo creado para ${r.datos.length} miembros`
            : "Cargo creado";
        document.getElementById("c-concepto").value = "";
        document.getElementById("c-monto").value = "";
        cargarCargos();                      // refresca la tabla
    } else {
        mensaje.className = "mensaje error";
        mensaje.textContent = textoError(r.datos);
    }
});

// Al abrir el panel: primero los nombres de socios y luego la tabla
cargarSocios().then(cargarCargos);