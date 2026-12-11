// Lee una cookie por nombre (aquí la usamos para el token CSRF)
function leerCookie(nombre) {
    const par = document.cookie.split("; ").find(c => c.startsWith(nombre + "="));
    return par ? decodeURIComponent(par.split("=")[1]) : "";
}

// Función única para hablar con la API (así no repetimos código en cada pantalla).
// Devuelve { ok, status, datos }.
async function api(ruta, opciones = {}) {
    const respuesta = await fetch(ruta, {
        method: opciones.method || "GET",
        credentials: "same-origin",            // manda la cookie de sesión
        headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": leerCookie("csrftoken"),   // se lee cada vez porque Django la cambia al hacer login
        },
        body: opciones.body ? JSON.stringify(opciones.body) : undefined,
    });
    let datos = null;
    try { datos = await respuesta.json(); } catch (e) { /* respuestas sin cuerpo (204) */ }
    return { ok: respuesta.ok, status: respuesta.status, datos };
}


// Muestra en la barra superior el perfil con el que se inició sesión.
// El nombre y el rol se guardan en el navegador (sessionStorage) al hacer login.
function mostrarPerfil(rolDePagina) {
    const etiqueta = document.getElementById("perfil");
    if (!etiqueta) return;
    let perfil = null;
    try { perfil = JSON.parse(sessionStorage.getItem("perfil")); } catch (e) { /* sin datos guardados */ }
    const rol = perfil ? perfil.rol : rolDePagina;
    const nombreRol = rol === "ADMIN" ? "Administrador" : "Miembro";
    etiqueta.textContent = perfil ? `${perfil.nombre} · ${nombreRol}` : `Perfil: ${nombreRol}`;
    etiqueta.title = "Clic para cerrar sesión";
    prepararSalida();
}

// Al hacer clic en el perfil se abre una ventana que pregunta si se desea salir.
// Cancelar (o Escape, o clic afuera) la cierra; Salir cierra la sesión y regresa al login.
function prepararSalida() {
    const perfil = document.getElementById("perfil");
    const modal = document.getElementById("modal-salir");
    if (!perfil || !modal) return;
    const cerrar = () => modal.classList.add("oculto");

    perfil.addEventListener("click", () => modal.classList.remove("oculto"));
    document.getElementById("salir-cancelar").addEventListener("click", cerrar);
    modal.addEventListener("click", (e) => { if (e.target === modal) cerrar(); });
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") cerrar(); });
    document.getElementById("salir-confirmar").addEventListener("click", async () => {
        await api("/api/auth/logout/", { method: "POST" });
        sessionStorage.removeItem("perfil");
        window.location.href = "/";
    });
}
