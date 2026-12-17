const URL_BUSCAR = '../backend/buscar.php';

export async function buscarCartas(filtros = {}, pagina = 1) {
  const params = new URLSearchParams({ ...filtros, pagina });
  const respuesta = await fetch(`${URL_BUSCAR}?${params}`);

  if (!respuesta.ok) {
    throw new Error(`Error del servidor (${respuesta.status})`);
  }

  return respuesta.json();
}