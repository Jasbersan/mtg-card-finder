import { buscarCartas } from './api.js';
import { leerFiltros } from './filtros.js';
import { pintarResultados, pintarPaginacion } from './resultados.js';

const formulario = document.getElementById('form-busqueda');
let filtrosActuales = {};

async function ejecutarBusqueda(pagina = 1) {
  try {
    const datos = await buscarCartas(filtrosActuales, pagina);
    pintarResultados(datos);
    pintarPaginacion(datos, ejecutarBusqueda);
  } catch (error) {
    document.getElementById('resumen').textContent =
      'No se pudo realizar la búsqueda.';
    console.error(error);
  }
}

formulario.addEventListener('submit', (evento) => {
  evento.preventDefault();
  filtrosActuales = leerFiltros(formulario);
  ejecutarBusqueda(1);
});