// Convierte "200.00" en "$200.00" (pesos mexicanos)
function pesos(texto) {
    return new Intl.NumberFormat("es-MX", { style: "currency", currency: "MXN" }).format(Number(texto));
}

// Muestra la sección elegida en el menú y oculta las demás
document.getElementById("menu").addEventListener("click", (evento) => {
    const boton = evento.target.closest("button");
    if (!boton) return;
    document.querySelectorAll("#menu button").forEach(b => b.classList.remove("activo"));
    document.querySelectorAll(".seccion").forEach(s => s.classList.remove("visible"));
    boton.classList.add("activo");
    document.getElementById(boton.dataset.seccion).classList.add("visible");
});

// Botón Salir: cierra la sesión y regresa al login
document.getElementById("btn-salir").addEventListener("click", async () => {
    await api("/api/auth/logout/", { method: "POST" });
    window.location.href = "/";
});

// Al abrir el panel pedimos el fondo a la API. Esto también sirve de "guardia":
// si no hay sesión o el usuario no es admin, la API contesta 401/403 y lo regresamos al login.
async function cargarResumen() {
    const r = await api("/api/admin/reportes/fondo/");
    if (r.status === 401 || r.status === 403) {
        window.location.href = "/";
        return;
    }
    document.getElementById("recaudado").textContent = pesos(r.datos.total_recaudado);
    document.getElementById("gastado").textContent = pesos(r.datos.total_gastado);
    document.getElementById("saldo").textContent = pesos(r.datos.saldo_disponible);
}
cargarResumen();