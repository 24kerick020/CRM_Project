"use strict";

document.addEventListener("DOMContentLoaded", () => {

    const fuente = document.getElementById("crm-datos-dashboard");

    const barras = document.getElementById("crm-grafico-barras");

    const circular = document.getElementById("crm-grafico-casos");

    const mensaje = document.getElementById("crm-graficos-aviso");

    if (!fuente || !barras || !circular) {
        return;
    }

    if (typeof Chart === "undefined") {

        mensaje.textContent =
            "No se pudo cargar Chart.js. Consulte las tarjetas de indicadores.";

        return;
    }

    const datos = JSON.parse(fuente.textContent);

    const registros = datos.filter(item =>
        Array.isArray(item) &&
        typeof item[1] === "number" &&
        Number.isFinite(item[1])
    );

    if (!registros.length) {

        mensaje.textContent =
            "No existen indicadores numericos disponibles.";

        return;
    }

    const valores = new Map(registros);

    const colores = [
        "#102747",
        "#173557",
        "#527DAB",
        "#82B3D8",
        "#B9DCF2"
    ];

    Chart.defaults.font.family =
        "'Segoe UI', Arial, sans-serif";

    Chart.defaults.color = "#102747";


    // GRAFICO GENERAL

    new Chart(barras, {

        type: "bar",

        data: {

            labels: registros.map(item => item[0]),

            datasets: [{

                label: "Cantidad de registros",

                data: registros.map(item => item[1]),

                backgroundColor: registros.map(
                    (_, i) => colores[i % colores.length]
                ),

                borderRadius: 5,

            }],

        },

        options: {

            indexAxis: "y",

            responsive: true,

            maintainAspectRatio: false,

            plugins: {

                legend: {
                    display: false
                },

            },

            scales: {

                x: {

                    beginAtZero: true,

                    ticks: {
                        precision: 0
                    },

                },

            },

        },

    });


    // DISTRIBUCION DE CASOS SIN DUPLICAR DERIVACIONES

    if (
        valores.has("Casos activos") &&
        valores.has("Casos derivados") &&
        valores.has("Casos cerrados")
    ) {

        const activos = valores.get("Casos activos");

        const derivados = valores.get("Casos derivados");

        const cerrados = valores.get("Casos cerrados");

        const otrosActivos = Math.max(
            0, activos - derivados
        );

        const cantidades = [
            otrosActivos,
            derivados,
            cerrados
        ];

        if (cantidades.some(valor => valor > 0)) {

            new Chart(circular, {

                type: "doughnut",

                data: {

                    labels: [
                        "Activos no derivados",
                        "Derivados",
                        "Cerrados"
                    ],

                    datasets: [{

                        data: cantidades,

                        backgroundColor: [
                            "#173557",
                            "#B9DCF2",
                            "#527DAB"
                        ],

                        borderColor: "#FFFFFF",

                        borderWidth: 3,

                    }],

                },

                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    cutout: "65%",

                    plugins: {

                        legend: {
                            position: "bottom"
                        },

                    },

                },

            });

        } else {

            document.getElementById(
                "crm-casos-aviso"
            ).textContent = "No hay casos registrados.";

        }

    } else {

        document.getElementById(
            "crm-casos-aviso"
        ).textContent =
            "Indicador no disponible para su rol.";

    }

});