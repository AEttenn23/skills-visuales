---
name: "iluminacion-postpro-blender"
description: "Usar al iluminar, ajustar post-procesado (compositor) o renderizar pruebas en Blender vía MCP: estados de luz sincronizados, light linking, siluetas, niebla, lluvia, pantallas/CRT, bloom, suelo."
---

# Iluminación y post-procesado cinematográfico en Blender (vía MCP)

Guía aprendida montando un plano de breakdancer en nave industrial con teles retro (visuales VJ techno, acabado cinematográfico). Sirve para cualquier escena con varios **estados de luz** (neutro / fogonazos de color), personaje en **silueta / contraluz** y post-procesado en el compositor.

## 0. Principios de trabajo

1. **Diagnostica antes de tocar.** Lee el estado real (energías por frame, light linking, nodos del compositor y sus conexiones) con `execute_blender_code` y devuelve un `dict` en `result`. Muchos "problemas" vienen de un nodo ya existente (p. ej. destellos en cruz = un Glare en modo Streaks del usuario, no el bloom nuevo).
2. **Siempre antes/después.** Cada cambio se valida con una cuadrícula de renders etiquetada (antes arriba, ahora abajo) en los frames clave de cada estado de luz. Nunca describir un cambio sin enseñarlo.
3. **Variantes cuando el gusto decide.** Para bloom, destellos, intensidades: renderiza 3–6 variantes etiquetadas en una sola cuadrícula, recomienda una y deja el compositor en el estado original hasta que el usuario elija.
4. **Aislar efectos.** Cada luz nueva debe afectar solo a lo que se pretende (light linking) y solo en el estado de luz que toca (driver). Comprueba numéricamente que en los otros frames vale 0 W y díselo al usuario.
5. **Guardar**: si el .blend ya tiene ruta, el agente puede guardarlo por su cuenta (preferencia del usuario). Si no tiene ruta, recuérdalo.
6. **Nunca lanzar un render de animación sin enseñar antes capturas** (stills al 50 %) del cambio y esperar el visto bueno. Cuando el usuario pide "X frames de prueba" sin más, renderiza solo esos frames.
7. Respuestas cortas: qué ha cambiado, por qué, qué no se ve afectado, y una pregunta de siguiente paso.

## 1. Renderizar sin colgar Blender

- **NUNCA** usar `bpy.app.timers` para lanzar renders: congeló Blender dos veces y se perdieron cambios.
- Fotogramas de prueba: llamada directa y síncrona, al 50 %, PNG, restaurando ajustes en `finally`:

```python
r=sc.render; old=(r.filepath,r.resolution_percentage,r.image_settings.file_format,r.image_settings.media_type)
try:
    r.image_settings.media_type='IMAGE'; r.image_settings.file_format='PNG'; r.resolution_percentage=50
    for f in (14,30,52):
        sc.frame_set(f); r.filepath=os.path.join(tmp,f"x_{f}.png")
        bpy.ops.render.render(write_still=True, scene=sc.name)
finally:
    r.filepath,r.resolution_percentage=old[0],old[1]; r.image_settings.media_type=old[3]; r.image_settings.file_format=old[2]
```

- Con persistent data + OptiX cada fotograma al 50 % tarda ~7–12 s; caben 3–5 por llamada.
- Animaciones: `bpy.ops.render.render('INVOKE_DEFAULT', animation=True)`. Vídeo de prueba al 50 %, H.264, en una subcarpeta `render_prueba/`.
- **NUNCA** usar handlers `render_complete` / `render_cancel` (ni ninguno) para restaurar ajustes: Blender petaba al acabar cada render (3 veces seguidas con las capas de lluvia). Procedimiento: **guardar el .blend antes de preparar el render**, cambiar lo necesario (salida, muestras, holdout…) sin guardar, lanzar, y cuando el usuario diga que ha acabado restaurar en una llamada aparte o reabrir el .blend guardado (`bpy.ops.wm.revert_mainfile()`). Mientras el render está en marcha, no llamar a Blender.
- **Pases aislados (capas):** objeto objetivo visible con su modificador en render; el resto de mallas `is_holdout=True`; volúmenes con `visible_camera=False`; `film_transparent=True`; compositing y secuenciador apagados; `use_overwrite=True` (si está en False se salta frames ya existentes).
- **No esperar a que acabe un render** (ni con `sleep` ni comprobando cada poco): gasta tokens y el usuario lo pidió explícitamente. Lanzar, confirmar una sola vez que arranca y responder con la ruta del archivo y el tiempo estimado. Cuando el usuario diga que ha acabado, entonces se le pasa.
- **H.264 exige ancho y alto pares.** Si el porcentaje da un tamaño impar (p. ej. 66 % de 1080×1920 = 712×1267), el render con INVOKE devuelve RUNNING_MODAL pero muere al instante, sin error visible. Calcula el tamaño antes (50 % → 540×960, 65 % → 702×1248 valen) y, tras lanzar, comprueba una vez a los ~30–40 s que `bpy.app.is_job_running('RENDER')` sigue en True. Para ver el error real, renderiza 1 frame con `bpy.ops.render.render(animation=True)` síncrono.
- Vídeo con música: la canción ya está en el secuenciador; activar `ffmpeg.audio_codec='AAC'` y devolverlo a NONE en una llamada aparte cuando acabe (no en un handler).
- Calidades de vista previa (1080×1920, OptiX): rápida 50 %/24 muestras ≈ 5 s/frame; media 65 %/40 ≈ 10–12 s; buena 100 %/80 ≈ 40–70 s (más lento si el usuario renderiza otra cosa a la vez).
- Ajustes Cycles rápidos que funcionaron: GPU OptiX, 128 samples, adaptive threshold 0.05, denoiser OIDN en GPU, max bounces 6, límite de texturas 2048, persistent data.
- **Evitar que Blender pete vía MCP** (escena pesada, RTX 4060 de 8 GB): poner el visor en **Solid** antes de nada (Material/Rendered recalcula con cada cambio); guardar con `preferences.filepaths.file_preview_type='NONE'` (la miniatura al guardar lo tumbaba) y restaurarlo después; en las pruebas, `use_persistent_data=False`, 50 % y 24 muestras. Si TouchDesigner está abierto comparte la GPU: el render se atasca o Blender se cierra; pausar/cerrar TD antes de renderizar y no grabar con OBS mientras renderiza.
- Hacer los cambios en llamadas pequeñas (calcular, insertar claves, guardar, render) en vez de una sola grande; no cargar cientos de imágenes en Blender (usar TouchDesigner/cv2 para comparar fotogramas).
- **Pipeline final del breakdancer:** Scene.001 (Cycles, grupos de luz Rojo/Verde/Neutro) → nodo File Output `EXR_DaVinci` escribe `render_final\exr\breakdande_####.exr` → escena `Etalonaje` (compositor Workbench: CC por grupo de luz, aberración, halación, lente, grano…) renderiza cada fotograma a `etalonado_exagerado\frames\etal_####.png` → escena `Etal_video` (secuenciador) monta el MP4. Versión «x2 con canción»: segundo strip de imágenes en el fotograma 102, la canción de Scene.001 (`//no veas que ritmillo.mp3`, 202 fotogramas) en el 0, fin 202, audio AAC; quitar los strips y restaurar después. Antes de sobrescribir EXR, frames o MP4 antiguos, renombrarlos con `_anterior`.
- **Las animaciones del compositor NO se evalúan al renderizar el Etalonaje desde script** (`frame_set` + `render.render` deja el valor anterior). En el bucle por fotograma: mutear las F-curves del action del compositor, poner a mano `default_value = fc.evaluate(f)` en cada una, renderizar y desmutear en `finally`. Comprobar siempre que un valor animado cambia de verdad en la imagen.
- **Máximo 2–3 renders del compositor por llamada** cuando además se cargan PNG/EXR de 1080×1920 con numpy: seis seguidos tumbaron Blender.
- Aberración cromática aprobada: el arcoíris viene de la `Dispersion` del nodo `Lente`, animada a 0,04 solo en los fogonazos verdes (mismos tiempos que `Aberracion_verde`); el grupo de aberración solo da un desdoblamiento fino.
- **Pruebas del compositor (escena Postpro con secuencia EXR) siempre al 100 %**: con otro porcentaje el compositor recorta la imagen y la prueba no vale. Es solo compositor (Workbench), tarda poco. En stills la secuencia EXR no cambia de fotograma: antes de cada render poner `image.filepath` al EXR de ese fotograma y `image.reload()`.

## 2. Traer imágenes y vídeos de vuelta

- Guardar renders en `%TEMP%/claude_renders`. Componer cuadrículas con numpy dentro de Blender (cargar PNG → `pixels` → reducir ×2 → pegar en lienzo con separación gris; ojo: las filas de Blender van de abajo arriba) y guardar como JPEG.
- Devolver `base64` del JPEG en `result` **con relleno** (`"pad":"x"*60000`) para forzar que la salida vaya a fichero; decodificar en Bash con `json.load(...)["result"]["b64"]`.
- Etiquetar con PIL fuera de Blender ("Antes rojo f14", "Ahora neutro f30"…) y enviar al usuario.
- Guardar el helper de cuadrícula en `bpy.app.driver_namespace` para reutilizarlo entre llamadas.
- Vídeos: leer en trozos de 200 KB en base64, reensamblar y enviar.

## 3. Diseño de los estados de luz

Patrón: un **factor maestro** que dice si las pantallas están encendidas (aquí `Mix Shader.001` input 0 del material de pantalla; 0 = encendida, 1 = apagada). Todas las luces dependientes cuelgan de él con drivers:

- Luz que sólo existe en el fogonazo rojo: `max(0, 1 - fac) * E`
- Luz que sólo existe en el neutro: `max(0, min(1, fac)) * E`
- Copia de otra luz con otra intensidad: driver `energia_origen * k` + `Copy Transforms`.

Variable del driver: `SINGLE_PROP`, `id_type='MATERIAL'`, path `node_tree.nodes["Mix Shader.001"].inputs[0].default_value`. También se pueden poner drivers en nodos del compositor (`compositing_node_group.driver_add('nodes["X"].inputs[i].default_value')`).

### Personaje en silueta (lo que le gusta al usuario)
- **Nada de relleno frontal**: lo rechazó. Quiere luces detrás que dibujen la silueta.
- Dos rim laterales traseros rojos (área 0.8×0.4, Track To al torso) que se encienden con las pantallas, enlazados solo al personaje + polvo + niebla.
- Rim neutro frío permanente (~70 W, specular 0.5) solo al personaje.
- Cabezas metálicas: limitar rugosidad mínima (~0.4) con un Map Range para que no revienten.
- Quitar reflejos del personaje en cristales y suelo: `visible_glossy = False` en sus mallas.

### Por qué y cómo se mejoró el plano NEUTRO
Objetivo del neutro: ser oscuro para que los fogonazos destaquen, **pero legible** (que se lea el espacio y la silueta). Antes era un negro plano donde el personaje se perdía. Se hizo así:

1. **Luz fría solo sobre la niebla, detrás del personaje** (`Fondo_Neutro`: área 2.5×2 detrás, apuntando a cámara, color (0.55,0.75,1.0), ~1500 W porque la densidad del volumen es baja, ~0.0025). Crea un halo atmosférico azulado: el personaje oscuro se recorta contra un fondo algo más claro. Es la técnica clásica de silueta contra bruma: separa figura y fondo sin iluminar la figura de frente.
2. **Luz fría rasante sobre el suelo desde atrás** (`Suelo_Neutro`: área 3×0.6 a ras del suelo detrás de la escena, apuntando a cámara, ~75 W, solo al suelo). La luz rasante a contraluz saca el brillo/especular de las baldosas hacia cámara y define el plano del suelo, dando profundidad sin subir la exposición general.
3. **Rim neutro de 40 a 70 W** para marcar más el borde.
4. Ambas luces nuevas se **apagan automáticamente cuando se encienden las pantallas** (driver × fac), porque el halo azulado diluía el rojo del fogonazo.
Resultado: sigue siendo oscuro y frío, pero con capas de profundidad (fondo con bruma, figura en silueta, suelo con brillo). Al usuario le encantó.

### Suelo en el fogonazo rojo
- Problema 1: se veía poco. Problema 2 (primer intento): una luz roja apuntando cerca de cámara dejó una **mancha rosa plana**.
- Solución en dos luces, solo al suelo y solo con pantallas encendidas:
  - **Rasante** desde la altura de las teles (`Suelo_Pantallas`: área 3.2×1.8 en (0.1, 2.9, 0.6) apuntando hacia cámara, ~110 W): gradiente desde las teles hacia delante + brillo húmedo de las baldosas, como si reflejaran las pantallas.
  - **Cenital** en la misma posición que la luz del fogonazo verde (`Suelo_Pantallas_top`: disco 1.1 m a z≈2, ~500 W): la luz desde arriba es la que marca las **juntas/surcos**; la rasante sola los aplana.
- Lección: si los surcos se ven en un estado y no en otro, compara la **dirección** de la luz, no solo la intensidad.

### Otros problemas resueltos
- Suelo lavado por la luz principal: separarla en dos (una sin suelo, otra copia ×0.2 solo al suelo).
- Teles con demasiado protagonismo: excluirlas de la luz principal y darles una copia más débil enlazada solo a ellas.
- **"La luz ilumina los edificios" aunque no estén en su light linking**: casi siempre es la niebla *delante* de las fachadas, que la luz sí ilumina (el relieve de la fachada se ve porque corta la niebla a distintas profundidades). Diagnóstico: render con los volúmenes en `visible_camera=False`; si los edificios salen negros, no es luz directa ni rebote. Quitar el rebote (Light Path en el volumen, especular de los edificios) no arregla nada. Solución: que la niebla se desvanezca cerca de las fachadas (Position → |y| → Map Range smootherstep, de 1 en el centro a 0 en la fachada), con un driver por fase si solo hace falta en un estado de luz. Al usuario le gustó más que la niebla se desvanezca que se corte en seco contra el edificio.
- Fuente de luz visible dentro de la niebla: vaciar la densidad del volumen alrededor de la luz (Texture Coordinate object=luz → Length → Map Range 0.6–3.0 smootherstep → multiplica densidad).
- Frame 1 sobreexpuesto: revisar los keyframes de energía del primer pico.

### Luces en cadena (estilo anime) sincronizadas al bombo
- Curva de bombo: medir el brillo medio de cada frame del vídeo de fondo exportado de TouchDesigner, normalizar 0–1 y bakearla en una propiedad de escena (`scene["bombo"]`) mapeando frames 60→24 fps (`floor(2.5*(f-1)) % N`). Los drivers de luces leen esa propiedad.
- Cadena: puntos de luz fijos (no se mueven con la calle), invisibles, keyframes de energía en interpolación CONSTANT. **Solo una luz encendida a la vez por ola**: la luz i se enciende en el frame `inicio_golpe + i` y se apaga en el siguiente. Con picos suaves/decay largos se encienden todas a la vez y no se lee como cadena.
- **Ritmo de los cortes (lo que acabó gustando en el plano de la calle):** una luz de 1 frame que pasa a la siguiente sin hueco se lee como *una luz que avanza*, no como cortes. Para que se lean los apagados hace falta un frame negro entre luces o menos luces. Patrón final: 3 **corcheas** en strobo con las mismas luces cercanas (00→01→02, 1 frame cada una con negro entre medias), una **negra** en strobo que recorre la calle hasta el fondo (00→01→03→04→06→07) y las **semicorcheas** con el chase original (00-01-02 de 1 frame). Referencia: 128 BPM a 24 fps → negra ≈ 11,25 frames, corchea ≈ 5,6, semicorchea ≈ 2,8.
- Preferencias del usuario: luz blanca, que no se vean las fuentes (solo la luz emitida), colocadas detrás de los edificios. Al usuario no le gustó iluminar un lado de la calle ni el triángulo de niebla que deja un sol en diagonal (`visible_volume_scatter=False` en ese sol).

### Lluvia realista (lo que acabó funcionando)
- **Por qué parece nieve:** vaivén lateral por ruido (cada gota va hacia un lado), gotas gruesas y material lechoso. La lluvia real cae en rayas **paralelas** y finas, a 7–11 m/s.
- **Planos mejor que cilindros:** planos orientados a cámara con la raya dibujada por alpha desde las UV. Los cilindros refractivos dan «escamas». Si el material lee UV, guardarlas en Geometry Nodes (Store Named Attribute, FLOAT2, Face Corner, con el nombre que lee el nodo UV Map). Valores finales: ancho 0,2–0,4 mm, largo 0,2–0,45 m, ~60.000 gotas.
- **Contraluz siempre** («nieve de frente, lluvia a contraluz»): luces de área invisibles a cámara, que siguen a la cámara con un driver en X, miran hacia ella y están enlazadas solo a la lluvia. Si la lluvia sale muy blanca, la culpa suele ser de estas luces: bajarlas (aquí acabaron en 600 y 1300 W).
- **Brillo según la luz, nunca uniforme:** nada de soles de relleno (no pierden fuerza con la distancia) ni translúcido puro (brilla igual desde cualquier ángulo). Material de agua (transmisión, IOR 1,33, rugosidad ~0,4) + translúcido muy tenue, opacidad ~0,6: brilla cerca de la luz del fondo y se apaga al alejarse, sin blanco puro. Bajar la opacidad sola no quita blancura.
- **Las capturas rápidas mienten con la lluvia:** al 50 % y 32 muestras el denoiser convierte las gotas finas en manchas gordas. Para juzgarla, render de un recorte (render border) al 100 % y ~256 muestras.
- **Primer plano:** sin luz detrás, las gotas cercanas son invisibles. Para que pasen rozando la cámara: capa aparte concentrada en una franja estrecha alrededor de la cámara (aquí y ±1,5 m, de la altura de cámara a ~2,5 m por encima; ojo, el rango real lo marcan los nodos de wrap/módulo, no solo el Random Value de aparición) + contraluz pequeña propia a baja potencia (~150 W). A 300 W se ven raras; a 50 W no se ven.
- **Gotas más finas que un píxel = escamas**: el denoiser las convierte en manchas. Ancho mínimo de 1 px según la distancia a cámara en Geometry Nodes (`max(ancho, distancia × metros_por_píxel)`, aquí 0,00125 con el fisheye 14,97 mm), y compensar el brillo con transparencia (atributo `lluvia_transp` = 1 − √(ancho_original/ancho_nuevo), leído en el material como INSTANCER). Para las capas de lluvia: DOF apagado (si no, bokeh) y motion blur corto en las cercanas (0,12; con 0,5 salen bandas).
- **Capas de lluvia para Resolve:** ProRes 422 HQ sobre negro, misma vista que la base (AgX, −1), modo **Screen**. El contraluz (brillo desenfocado de la base) se normaliza por frame con un mínimo; si se usa el brillo absoluto, la lluvia desaparece cuando baja la luz.
- **Errores encontrados:** modificador de Geometry Nodes desactivado (show_render=False) → la capa no sale. Gotas gruesas cerca de una luz grande → borrón blanco inclinado (aquí se quitó la capa lejana entera, el usuario lo prefirió). Una capa fija en el mundo se queda detrás de una cámara que avanza → cubrir todo su recorrido.

## 4. Pantallas (CRT)

- **Encendidas**: quitar el patrón de líneas LED; emisión modulada con scanlines (UV.Y·2π·110 → seno → 0.14/0.86) × viñeta (distancia al centro → map range smoothstep 1→0.4). Rojo profundo (0.6,0,0). Si el centro sale rosado/salmón es emisión quemada: bajar emisión y dejar que el bloom aporte el brillo.
- **Apagadas**: un Principled oscuro tipo vidrio CRT (base ~0.006, roughness ~0.22, specular 0.35, coat 0.25 / coat roughness 0.08) en vez del cristal genérico.
- **Lección clave**: si las pantallas apagadas se ven raras, revisa el compositor. Aquí un efecto de *dithering* aplicado por cryptomatte de pantallas actuaba siempre, también apagadas, y daba un panel verde granulado. Solución: driver en el `Factor` de su Alpha Over = `1 - fac` (solo actúa encendidas).

## 5. Compositor

- Antes de añadir nada, listar nodos y enlaces (tipo, mute, entradas/salidas conectadas).
- **Bloom solo en pantallas**: `SetAlpha` (imagen + matte del cryptomatte de pantallas, modo APPLY) → Glare Bloom (threshold 0.05) usando su salida `Glare` → `Mix` Add sobre la imagen principal. Variantes probadas: sutil (0.3/0.55), halo amplio (1.5 / size 1.0 / smoothness 0.4), Fog Glow, streaks horizontales, rojo profundo (tinte (1,0.3,0.22), saturación 2).
- **Destellos en cruz**: Glare Streaks con 4 rayos y umbral bajo (0.1) pone una cruz en todo lo brillante (pantallas, cabeza, polvo). Preferencia del usuario: **2 rayos horizontales** (anamórfico), strength 0.6, threshold 0.5, fade 0.94.
- Halftone: el usuario no lo quiere (bypass).
- **Look de cámara real (aprobado, "me encanta")**, todo en el compositor sobre los EXR, sin re-render:
  - Negro del suelo/agua: degradado **vertical** por coordenada Y (Map Range smootherstep, Y 0→0.42 ⇒ factor 1→0) multiplicando a negro. Nada de máscaras por luminancia (cortan a negro de golpe). El usuario quiere que llegue a **negro puro** abajo: no levantar negros.
  - Grano al 20 % (al 12 % no se notaba).
  - Aberración cromática: `Dispersion` 0.08 en el Lens Distortion.
  - Respiración de exposición: nodo Exposure con claves por fotograma desde la curva del bombo; la cámara se adapta con retraso (suavizado ~0.18/fotograma, ±0.45 × diferencia respecto a la media del tramo, calculada por separado antes y durante el drop) + flicker aleatorio ~0.025 pasos. Resultado ±0.1 pasos, sutil.
- Fondos exportados de TouchDesigner: al reexportar, comprobar la orientación contra los fotogramas antiguos (el pixel sorting debe quedar abajo, tapado por la calle); comparar viendo las imágenes, no solo con números.
- Ruido de sensor: crominancia baja (~0.03) para no ensuciar los rojos.
- Si un efecto estiliza (Paint Filter en teles), probar a mutearlo antes de quitarlo; aquí empeoraba sin él.

## 6. Polvo y niebla realistas

- Polvo blanco = poco profesional. Mejor: motas pequeñas (0.6–1.8 mm) con brillo aleatorio (atributo random elevado a 3, la mayoría tenues), material Principled + Translucent tono polvo (0.22,0.19,0.16), capa de primer plano con pocas motas grandes desenfocadas (bokeh con DOF), deriva con ruido 4D lenta (~0.11) + caída leve.
- Excluir el polvo y la niebla de la luz de nave lejana; incluirlos en los rim para que brillen a contraluz.
- Niebla: cubo con Principled Volume densidad ~0.0025, anisotropía 0.55 (dispersión hacia delante = brilla a contraluz).

## 7. Cámara
- DOF al torso del rig, f/2.8; motion blur shutter ~0.36.
- Si el plugin Camera Shakify deja de funcionar: `bpy.ops.object.camera_shakes_fix_global()`.

## 8. Checklist por iteración
1. Leer estado actual relevante.
2. Aplicar cambio aislado (light linking + driver por estado).
3. Render 50 % de un frame por estado (rojo, neutro, verde) y cuadrícula antes/después etiquetada.
4. Mirar la imagen de verdad y criticarla (manchas planas, salmón, cruces, luz visible en la niebla, pérdida de silueta) antes de enseñarla.
5. Verificar numéricamente que los otros estados no cambian.
6. Reportar en pocas líneas + recordar que falta guardar + ofrecer vídeo de prueba.

## 9. Mejora continua de esta skill

Esta skill debe ir mejorando con el uso, pero **siempre con aprobación del usuario**: no se reescribe sola.

- **Cuándo**: al cerrar una sesión de iluminación/post-procesado (o cuando el usuario apruebe un resultado tras varias iteraciones), revisa si ha surgido algo nuevo que merezca guardarse. Si no hay nada nuevo, no propongas nada.
- **Qué entra**:
  - Preferencias del usuario nuevas o corregidas ("no quiero relleno frontal", "rayos solo horizontales").
  - Problemas resueltos cuya causa no era obvia (p. ej. el dithering que afectaba a pantallas apagadas).
  - Valores o técnicas que funcionaron claramente mejor que lo que dice la skill.
  - Errores técnicos con el MCP/Blender y su solución (como el cuelgue con timers o el crash con handlers de render).
- **Qué no entra**: ajustes puntuales de un plano concreto que no sirven para otros, ni pasos que el usuario descartó.
- **Cómo**: lee antes el SKILL.md actual y propón los cambios como mejora. Corrige o fusiona lo que ya existe en lugar de añadir sin parar; si algo queda obsoleto, sustitúyelo. Mantén la skill concisa y ordenada por secciones.
- Avisa al usuario en una línea de qué se propone añadir y por qué; él decide si lo guarda.