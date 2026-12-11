// Tema claro/oscuro.
// Se carga en el <head> para aplicar el tema guardado ANTES de que se pinte la página (evita el parpadeo).
(function () {
    const guardado = localStorage.getItem("tema");
    document.documentElement.dataset.tema = guardado === "oscuro" ? "oscuro" : "claro";
})();

// Alterna entre claro y oscuro y recuerda la elección en el navegador (localStorage)
function cambiarTema() {
    const nuevo = document.documentElement.dataset.tema === "oscuro" ? "claro" : "oscuro";
    document.documentElement.dataset.tema = nuevo;
    localStorage.setItem("tema", nuevo);
}

document.addEventListener("DOMContentLoaded", () => {
    const boton = document.getElementById("btn-tema");
    if (boton) boton.addEventListener("click", cambiarTema);
});
