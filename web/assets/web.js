// TuEscudo — menú en el móvil, pestañas y carrusel.
(function () {
  document.addEventListener("DOMContentLoaded", function () {
    var boton = document.querySelector(".abrir-menu");
    var menu = document.getElementById("menu");
    if (boton && menu) {
      boton.addEventListener("click", function () {
        var abierto = menu.classList.toggle("abierto");
        boton.setAttribute("aria-expanded", abierto ? "true" : "false");
      });
      menu.addEventListener("click", function (e) {
        if (e.target.closest("a")) { menu.classList.remove("abierto"); boton.setAttribute("aria-expanded", "false"); }
      });
    }

    // Pestañas: un grupo [data-pestanas] con botones role="tab" que muestran su panel.
    document.querySelectorAll("[data-pestanas]").forEach(function (grupo) {
      var tabs = Array.prototype.slice.call(grupo.querySelectorAll('[role="tab"]'));
      function elegir(tab, foco) {
        tabs.forEach(function (t) {
          var activa = t === tab;
          t.setAttribute("aria-selected", activa ? "true" : "false");
          t.tabIndex = activa ? 0 : -1;
          var panel = document.getElementById(t.getAttribute("aria-controls"));
          if (panel) panel.hidden = !activa;
        });
        if (foco) tab.focus();
      }
      tabs.forEach(function (t, n) {
        t.addEventListener("click", function () { elegir(t, false); });
        t.addEventListener("keydown", function (e) {
          var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
          if (e.key === "Home") { e.preventDefault(); elegir(tabs[0], true); }
          else if (e.key === "End") { e.preventDefault(); elegir(tabs[tabs.length - 1], true); }
          else if (d) { e.preventDefault(); elegir(tabs[(n + d + tabs.length) % tabs.length], true); }
        });
      });
    });

    // Carrusel: las flechas mueven el carrusel visible de su misma sección.
    document.querySelectorAll("[data-carrusel]").forEach(function (b) {
      b.addEventListener("click", function () {
        var seccion = b.closest("section");
        var visible = seccion && Array.prototype.slice.call(seccion.querySelectorAll(".carrusel")).filter(function (c) { return !c.hidden; })[0];
        if (visible) visible.scrollBy({ left: Number(b.getAttribute("data-carrusel")) * visible.clientWidth * 0.9, behavior: "smooth" });
      });
    });
  });
})();
