// Crea una celda <td> con texto (textContent evita que se meta código HTML malicioso)
function celdaUsuario(texto, clase) {
    const td = document.createElement("td");
    td.textContent = texto;
    if (clase) td.className = clase;
    return td;
}

// Tabla de usuarios (GET /api/admin/usuarios/)
async function cargarUsuarios() {
    const r = await api("/api/admin/usuarios/");
    if (!r.ok) return;
    const cuerpo = document.getElementById("tabla-usuarios");
    cuerpo.innerHTML = "";
    r.datos.forEach(u => {
        const fila = document.createElement("tr");
        if (!u.activo) fila.className = "inactivo";
        fila.appendChild(celdaUsuario(u.id_usuario));
        fila.appendChild(celdaUsuario(u.numero_socio || "-"));
        fila.appendChild(celdaUsuario(u.nombre_completo));
        fila.appendChild(celdaUsuario(u.correo));
        fila.appendChild(celdaUsuario(u.rol));
        fila.appendChild(celdaUsuario(pesos(u.cuota_mensual_base), "num"));
        fila.appendChild(celdaUsuario(u.activo ? "Activo" : "De baja"));

        // Botón de baja/reactivar. A los administradores no se les muestra para no quedarnos sin acceso.
        const tdAccion = document.createElement("td");
        if (u.rol !== "ADMIN") {
        const boton = document.createElement("button");
        boton.className = u.activo ? "btn-chico" : "btn-chico verde";
        boton.textContent = u.activo ? "Dar de baja" : "Reactivar";
        boton.addEventListener("click", () => cambiarEstado(u.id_usuario, !u.activo));
        tdAccion.appendChild(boton);
        }
        fila.appendChild(tdAccion);
        cuerpo.appendChild(fila);
    });
}

// Refresca las listas de socios de las otras pestañas (Cargos y Pagos)
function refrescarListasDeSocios() {
    if (typeof cargarSocios === "function") cargarSocios();
    if (typeof cargarSociosPagos === "function") cargarSociosPagos().then(() => {
        if (typeof cargarCargosDelSocio === "function") cargarCargosDelSocio();
    });
}

// Dar de baja o reactivar: PATCH /api/admin/usuarios/<id>/ con {"activo": true/false}
async function cambiarEstado(id, activo) {
    const mensaje = document.getElementById("u-mensaje");
    const r = await api(`/api/admin/usuarios/${id}/`, { method: "PATCH", body: { activo } });
    if (r.ok) {
        mensaje.className = "mensaje ok";
        mensaje.textContent = activo ? "Usuario reactivado" : "Usuario dado de baja";
        cargarUsuarios();
        refrescarListasDeSocios();
    } else {
        mensaje.className = "mensaje error";
        mensaje.textContent = textoError(r.datos);     // textoError viene de cargos.js
    }
}

// Crear usuario: POST /api/admin/usuarios/
document.getElementById("form-usuario").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const mensaje = document.getElementById("u-mensaje");
    const valor = (id) => document.getElementById(id).value;

    const cuerpo = {
        nombre_completo: valor("u-nombre"),
        correo: valor("u-correo"),
        password: valor("u-password"),
        rol: valor("u-rol"),
    };
    // Los opcionales solo se mandan si se escribieron
    if (valor("u-numero")) cuerpo.numero_socio = valor("u-numero");
    if (valor("u-cuota")) cuerpo.cuota_mensual_base = valor("u-cuota");

    const r = await api("/api/admin/usuarios/", { method: "POST", body: cuerpo });
    if (r.ok) {
        mensaje.className = "mensaje ok";
        mensaje.textContent = `Usuario creado (#${r.datos.id_usuario})`;
        document.getElementById("form-usuario").reset();
        cargarUsuarios();
        refrescarListasDeSocios();
    } else {
        mensaje.className = "mensaje error";
        mensaje.textContent = textoError(r.datos);
    }
});

cargarUsuarios();