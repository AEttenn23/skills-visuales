---
name: camara-real-a-blender
description: Saca la cámara de un vídeo real grabado en movimiento y la lleva a Blender ya animada, a escala, con el vídeo de fondo, puntos de referencia y suelo y paredes que reciben sombra, para meter cosas 3D que se queden clavadas en el plano. Úsala siempre que se pida trackear, "que el 3D no resbale", camera tracking, matchmove, poner un modelo o visual 3D en un vídeo donde la cámara se mueve, o tener la cámara de un clip en Blender. Para el acabado (luz, bloom, recorte de la persona) sigue después con visual-en-video. Para reconstruir el sitio entero con sus texturas, usa video-a-3d-real.
---

# Cámara real a Blender

Sirve cuando la cámara **se desplaza** y la mayor parte del plano está quieta. Si solo gira en el sitio (trípode o panorámica) no hay profundidad que medir; dilo y propón un seguimiento 2D.

## Pasos

`SK` = carpeta `scripts` de esta skill. Necesita `pip install --break-system-packages pycolmap bpy opencv-python-headless`.

1. Recorta al trozo que se va a usar. `python3 $SK/1_sfm.py VIDEO carpeta --desde A --hasta B --paso 2`. El fotograma n del vídeo es el n de Blender. Un clip de 5 s con 2 núcleos tarda unos 2 min. Usa `--paso 1` si la cámara va a tirones.
2. Dentro de la carpeta: `python3 $SK/2_planos.py`.
3. `python3 $SK/3_camara_blend.py NOMBRE --altura_movil 1.5 --comprobar`. Con una medida real, usa `--escala`.
4. Mira `s/encaje.jpg`. La rejilla verde debe quedarse pegada al suelo y la azul a las paredes en todos los fotogramas. El "error 0.00px" solo dice que Blender y la reconstrucción coinciden, no que la reconstrucción sea buena: eso se ve en la rejilla.

Entrega `NOMBRE.blend` y `fondo_NOMBRE.mp4` **juntos en la misma carpeta**, porque el .blend busca el fondo a su lado. Lo nuevo va en la colección `TU_3D_AQUI`.

## Si algo falla

- **Sale en varios modelos:** la cámara se rompe en un barrido o un tramo borroso. Usa el modelo que cubra tu trozo (`--modelo K`) o baja `--paso`.
- **"Suelo estimado":** no había puntos suficientes. Sube o baja el objeto `Suelo` hasta que cuadre, o mira a qué altura toca una pared.
- **Pasa gente por delante:** no molesta si ocupa poco. Si llena el plano, el resultado se irá con ella; compruébalo en la rejilla.
- **Bordes que no casan:** el script avisa de la distorsión de la lente. Por debajo de 4 px no se nota; por encima, aplica en el compositor un nodo Lens Distortion al render, no al vídeo.
- **Movimiento rápido:** activa motion blur en Blender o el 3D cantará por demasiado nítido.
- El fondo del .blend es una copia de referencia. Para el montaje final compón sobre el vídeo original.
