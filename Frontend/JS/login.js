const formulario = document.getElementById("form-login");
const mensaje = document.getElementById("mensaje");

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();               // evita que el navegador recargue la página
    const boton = formulario.querySelector("button");
    boton.disabled = true;
    mensaje.textContent = "";

    const r = await api("/api/auth/login/", {
        method: "POST",
        body: {
        correo: document.getElementById("correo").value,
        password: document.getElementById("password").value,
        },
    });

    if (r.ok) {
        // Guardamos quién entró, para mostrarlo en la barra superior
        sessionStorage.setItem("perfil", JSON.stringify({ nombre: r.datos.nombre_completo, rol: r.datos.rol }));
        // Según el rol, mandamos al usuario a su pantalla
        window.location.href = r.datos.rol === "ADMIN" ? "/panel/" : "/mi/";
    } else {
        mensaje.className = "mensaje error";
        mensaje.textContent = r.status === 401
        ? "Correo o contraseña incorrectos"
        : "No se pudo iniciar sesión";
    }
    boton.disabled = false;
});