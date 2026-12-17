const CAMPOS_NUMERICOS = [
  'mv_min', 'mv_max',
  'fuerza_min', 'fuerza_max',
  'resistencia_min', 'resistencia_max',
];

export function leerFiltros(formulario) {
  const datos = new FormData(formulario);
  const filtros = {};

  const nombre = datos.get('nombre').trim();
  if (nombre !== '') {
    filtros.nombre = nombre;
  }

  const colores = datos.getAll('colores');
  if (colores.length > 0) {
    filtros.colores = colores.join(',');
    filtros.modo_color = datos.get('modo_color');
  }

  for (const campo of CAMPOS_NUMERICOS) {
    const valor = datos.get(campo).trim();
    if (valor !== '') {
      filtros[campo] = valor;
    }
  }

  return filtros;
}