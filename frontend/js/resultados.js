export function pintarResultados(datos) {
  const resumen = document.getElementById('resumen');
  const lista = document.getElementById('resultados');

  resumen.textContent = `${datos.total} cartas encontradas`;
  lista.replaceChildren();

  for (const carta of datos.resultados) {
    const fila = document.createElement('div');
    fila.className = 'list-group-item d-flex justify-content-between';

    const nombre = document.createElement('strong');
    nombre.textContent = carta.nombre;

    const detalle = document.createElement('span');
    const fuerzaResistencia =
      carta.power !== null ? `${carta.power}/${carta.toughness}` : '';
    detalle.textContent = [carta.mana_cost, fuerzaResistencia]
      .filter(Boolean)
      .join('  ');

    fila.append(nombre, detalle);
    lista.append(fila);
  }
}
export function pintarPaginacion(datos, alCambiarPagina) {
  const contenedor = document.getElementById('paginacion');
  contenedor.replaceChildren();

  const totalPaginas = Math.ceil(datos.total / datos.por_pagina);
  if (totalPaginas <= 1) {
    return;
  }

  const anterior = crearBoton(
    '← Anterior',
    datos.pagina <= 1,
    () => alCambiarPagina(datos.pagina - 1)
  );
  const siguiente = crearBoton(
    'Siguiente →',
    datos.pagina >= totalPaginas,
    () => alCambiarPagina(datos.pagina + 1)
  );

  const info = document.createElement('span');
  info.textContent = `Página ${datos.pagina} de ${totalPaginas}`;

  contenedor.append(anterior, info, siguiente);
}

function crearBoton(texto, desactivado, alPulsar) {
  const boton = document.createElement('button');
  boton.type = 'button';
  boton.className = 'btn btn-outline-secondary';
  boton.textContent = texto;
  boton.disabled = desactivado;
  boton.addEventListener('click', alPulsar);
  return boton;
}