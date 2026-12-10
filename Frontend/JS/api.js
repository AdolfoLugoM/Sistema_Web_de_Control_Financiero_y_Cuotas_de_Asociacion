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