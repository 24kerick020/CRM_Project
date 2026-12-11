"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const boton = document.getElementById("crm-menu-boton");

    const sidebar = document.getElementById("crm-sidebar");

    if (boton && sidebar) {

        const cerrar = () => {

            sidebar.classList.remove("crm-menu-abierto");

            boton.setAttribute("aria-expanded", "false");

        };

        boton.addEventListener("click", () => {

            const abierto = sidebar.classList.toggle(
                "crm-menu-abierto"
            );

            boton.setAttribute(
                "aria-expanded",
                String(abierto)
            );

        });

        document.addEventListener("keydown", evento => {

            if (evento.key === "Escape") {

                cerrar();

                if (window.innerWidth <= 800) {
                    boton.focus();
                }

            }

        });

    }

    const actual = window.location.pathname;

    document.querySelectorAll(".sidebar nav a").forEach(enlace => {

        if (enlace.pathname === actual) {

            enlace.classList.add("crm-enlace-activo");

            enlace.setAttribute("aria-current", "page");

        }

    });

});