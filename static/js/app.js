/* ==========================================================
   app.js  |  Sistema de tickets
   Ubicación: static/js/app.js
   Se carga DESPUÉS de jquery, bootstrap.bundle y datatables.
   ========================================================== */

(function () {
  "use strict";

  /* ---------- 1. Token CSRF (necesario para fetch POST) ---------- */
  function obtenerCsrf() {
    // Usa el token del formulario si existe ({% csrf_token %} en la página)
    var campo = document.querySelector("[name=csrfmiddlewaretoken]");
    if (campo) return campo.value;

    // Si no, lo lee desde la cookie de Django
    var coincidencia = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
    return coincidencia ? decodeURIComponent(coincidencia[1]) : "";
  }

  /* ---------- 2. DataTables en español ---------- */
  function iniciarTablas() {
    if (!window.jQuery || !jQuery.fn.DataTable) return;

    jQuery("table.tabla-datos").each(function () {
      if (jQuery.fn.DataTable.isDataTable(this)) return;
      jQuery(this).DataTable({
        pageLength: 10,
        lengthMenu: [5, 10, 25, 50],
        language: {
          search: "Buscar:",
          lengthMenu: "Mostrar _MENU_ registros",
          info: "Mostrando _START_ a _END_ de _TOTAL_ registros",
          infoEmpty: "Sin registros para mostrar",
          infoFiltered: "(filtrado de _MAX_ registros)",
          zeroRecords: "No se encontraron resultados",
          emptyTable: "No hay datos disponibles",
          paginate: {
            first: "Primero",
            previous: "Anterior",
            next: "Siguiente",
            last: "Último",
          },
        },
      });
    });
  }

  /* ---------- 3. Habilitar / deshabilitar (eliminado lógico) ----------
     Botón esperado en la plantilla:
       <button class="cambiar-estado"
               data-url="{% url 'cambiar_estado' obj.pk %}"
               data-current="true">Deshabilitar</button>
     Envía habilitado=true/false por POST y recarga la página. */
  function iniciarCambioEstado() {
    document.addEventListener("click", function (evento) {
      var boton = evento.target.closest(".cambiar-estado");
      if (!boton) return;

      var accion = boton.dataset.current === "true" ? "deshabilitar" : "habilitar";
      if (!window.confirm("¿Desea " + accion + " este registro?")) return;

      var datos = new FormData();
      datos.append("habilitado", boton.dataset.current !== "true");

      boton.disabled = true;

      fetch(boton.dataset.url, {
        method: "POST",
        headers: {
          "X-CSRFToken": obtenerCsrf(),
          "X-Requested-With": "XMLHttpRequest",
        },
        body: datos,
      })
        .then(function (respuesta) {
          if (respuesta.ok) {
            window.location.reload();
          } else {
            boton.disabled = false;
            window.alert("No fue posible cambiar el estado del registro.");
          }
        })
        .catch(function (error) {
          boton.disabled = false;
          console.error("Error al cambiar el estado:", error);
          window.alert("Error de conexión. Intente nuevamente.");
        });
    });
  }

  /* ---------- 4. Confirmación para acciones peligrosas ----------
     Uso: <a href="..." data-confirmar="¿Eliminar el ticket?">Eliminar</a> */
  function iniciarConfirmaciones() {
    document.addEventListener("click", function (evento) {
      var elemento = evento.target.closest("[data-confirmar]");
      if (!elemento) return;
      if (!window.confirm(elemento.dataset.confirmar)) {
        evento.preventDefault();
      }
    });
  }

  /* ---------- 5. Cerrar mensajes de Django automáticamente ---------- */
  function iniciarMensajes() {
    var alertas = document.querySelectorAll(".mensajes .alert");
    if (!alertas.length) return;

    setTimeout(function () {
      alertas.forEach(function (alerta) {
        if (window.bootstrap && bootstrap.Alert) {
          bootstrap.Alert.getOrCreateInstance(alerta).close();
        } else {
          alerta.remove();
        }
      });
    }, 5000);
  }

  /* ---------- Arranque ---------- */
  document.addEventListener("DOMContentLoaded", function () {
    iniciarTablas();
    iniciarCambioEstado();
    iniciarConfirmaciones();
    iniciarMensajes();
  });
})();
