---
name: video-a-3d-real
description: Convierte un vídeo grabado con el móvil de un sitio real (túnel, pasillo, pasadizo, calle o nave con muros pintados) en un modelo 3D de Blender 1 a 1, con sus grafitis reales como textura, a escala, con esquema de medidas y la cámara del vídeo ya trackeada. Úsala siempre que se pida modelar un sitio a partir de un vídeo, "pásame este túnel a 3D", "con los mismos grafitis", "tal cual", "1 a 1", sacar un muro de frente o sus texturas, o mejorar o ampliar el túnel de grafitis (IMG_0995). Si solo hace falta meter un 3D en el plano, usa camara-real-a-blender.
---

# De vídeo a sitio real en 3D

La geometría y las pintadas salen del propio vídeo por fotogrametría. No se calca a ojo ni se genera con IA: el valor está en que son *sus* grafitis en *su* sitio.

Los scripts ya hacen el trabajo; lo único manual es leer unas láminas y anotar números en una ficha (`proyecto.json`). Usa `references/ejemplo_tunel.json` como plantilla: es la ficha completa del túnel de IMG_0995 (los números de modelo y los píxeles cambian en cada reconstrucción; las medidas de `seccion`, la escala y las `piezas` sí se pueden reutilizar). No reescribas los scripts salvo que fallen.

## Antes de empezar

- Si el vídeo aún no está grabado, o salió movido, pasa los consejos de `references/como_grabar.md`: es lo que más mejora el resultado.
- `pip install --break-system-packages pycolmap bpy opencv-python-headless` (y matplotlib). Comprueba qué versión de Blender trae `bpy` y dilo al entregar; el .fbx cubre a quien tenga una más antigua.
- Avisa en una frase de lo que vas a hacer y del tiempo. Con 2 núcleos, un vídeo de 90 s tarda unos 20 min en el paso 1, 3 min en texturas y 2-3 en Blender. Adelanta una lámina en cuanto tengas los muros de frente (paso 4).

## Pasos

Todos menos el 1 se ejecutan dentro de la carpeta de trabajo. `SK` = carpeta `scripts` de esta skill.

1. `python3 $SK/1_sfm.py VIDEO carpeta` en segundo plano. Da varios "modelos": trozos del recorrido que no han podido unirse entre sí. Es normal cuando hay barridos rápidos. Buena señal: cubierto > 90 %.
   Mientras corre, mira una hoja de fotogramas y entiende el recorrido: qué muro se ve en cada tramo y hacia dónde se avanza. Mirando un muro, el fondo queda a la derecha en el izquierdo (L) y a la izquierda en el derecho (R).
2. `2_planos.py` y mira `s/planos.jpg`. Rellena en la ficha `muros.L.tramos` y `muros.R.tramos` con `{"k":modelo,"pi":plano}`, **de la entrada al fondo**.
3. `3_empalmes.py`. Si un par sale `MAL`, abre `s/emp_<par>_A.jpg` y `_B.jpg`, lee 4-5 puntos comunes y ponlos en `semillas`. Comprueba siempre `s/empalmes.jpg`: con trazos dobles no sigas.
4. `4_medir.py` y mira `s/medir_*.jpg`. Anota por tramo las juntas verticales (`juntas`: `[índice, px]`, 0 = boca de entrada) y por muro el borde inferior (`base`, unos 8 puntos). Pon `ref` con los px de la boca en un tramo que vea los dos muros. Repite `4_medir.py`: ahora salen `s/perfil_*.jpg` (para `lineas`) y `s/boca.jpg` (para `seccion.perfil` y `ancho_u`).
   Las láminas van a 2x: divide entre 2 y suma el inicio de cada franja. Si rehaces el paso 3, estas lecturas dejan de valer porque cambia el mosaico.
5. `5_ajuste.py` y mira `s/malla.jpg`. La malla debe caer sobre las juntas y aristas reales. Los errores típicos son de 1-5 cm; lo que pase de 15 lo lista para revisar, y casi siempre es una junta mal leída o mal numerada.
6. `6_texturas.py` y mira `s/muro_L.jpg` y `s/muro_R.jpg`. Para retocar costuras basta `6_texturas.py unir limpiar exportar`.
7. `7_blender.py render F1 F2 F3 F4` y mira `s/comparar.jpg`: vídeo y 3D desde la misma cámara. Es la prueba final.
8. Anota `piezas` y lanza `8_esquema.py`.

Entrega el .blend, el .fbx, el esquema y la comparación. Cuenta sin adornos qué no es 1 a 1: lo que no se grabó va en hormigón genérico.

## La ficha, en breve

| Campo | Qué es |
|---|---|
| `escala_m_por_u` | metros por unidad. Busca primero una medida real en la imagen: sellado de fábrica, baldosa, puerta. Comprueba que el paso 5 da el móvil a 1,4-1,7 m |
| `seccion` | `perfil` del muro derecho de suelo a techo `[separación del muro, altura]`, `ancho_u`, `n_modulos` (par) y `paso_u` |
| `tramos[].hornear` | módulos que cubre bien cada tramo; deja 1 o 2 de solape |
| `costuras` | dónde se pasa de un tramo al siguiente. Ponlas sobre hormigón liso o el borde de una letra, y del lado del tramo más nítido |
| `secciones` | cortes para igualar el hormigón; cerca de las costuras |
| `quitar_tinte` | zonas con mancha azul o verde |
| `fin_valido` | módulo a partir del cual ya se ve la calle |
| `lineas` | `l` zócalo/muro, `w` muro/chaflán, `c` chaflán/techo, `f` zócalo/suelo |
| `decal_portal`, `gemelo`, `exterior` | extras de la boca; quítalos si no los hay |

Sin módulos ni juntas visibles, elige un `n_modulos` par cualquiera y usa como juntas marcas que veas en los dos muros. Con un solo muro o una fachada, esta cadena no está probada: llega hasta el paso 4 y usa el mosaico como textura.

## Por qué se hace así (errores ya pagados)

Lee `references/aprendizajes.md` si algo sale raro o vas a tocar un script.
