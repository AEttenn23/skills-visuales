# El visual como holograma LED

`holograma.vert` y `holograma.frag` son la versión GLSL del rasterizador de la escena (`scripts/fotograma/ras.c`). Compilan en Vulkan GLSL 450; **aún no se han probado en TouchDesigner**. Para llevarlos allí: quita `#version` y `binding`, declara los uniforms sueltos y usa `sTD2DInputs[0]` y `TDOutputSwizzle`.

## Material

- LED cada 9,5 mm, módulos de 35, un color por LED (se muestrea el centro de la celda).
- Trama proyectada **desde la pared**: al salir el volumen, los puntos se estiran en hebras por los lados. Vende el 3D y evita el muaré.
- Pared 100 % de trama, personaje 50 %.
- Emisión en lineal, de 2.2 a 3.4. Bloom y curva, después.
- Negro del panel nunca a cero: .006 más algo de niebla.
- Estela: poses anteriores (5, 10 y 15 fotogramas antes) a .62, .40 y .24, en rojo, con filas rotas y desplazadas.

## De dónde sale el volumen

- **Vídeo plano (Vasca)**: profundidad con Depth-Anything sobre `neon.mp4`. Relieve = salida x (.38 arranque + .62 forma). Salida .75 m y altura 1.3 m. Aguanta de frente y en 3/4.
- **Modelo (B-boy)**: `Personaje_Rig_flare_cleanedV3reel_TD.blend`, escena `Scene.001`, mallas body, pants, pocket y shoes, textura `Personaje_pruebas_packed`. Pose 36, giro -50, escala .74. Cycles con la cámara del clip y la pared como holdout: lo que no ha salido, no se ve. No tiene manos, solo mangas.

## La sala

Cuatro planos (pared, techo, fondo, suelo) con relieve y el mismo material, todo en un solo búfer de profundidad.
- Vasca: `barras.mp4` sube por la pared y sigue por el techo, con barras que salen hasta 17 cm.
- B-boy: teles rojas de tamaño variable, 45 % encendidas, algunas con estática, hasta 20 cm de relieve.
- Protagonista emisor, sala cayendo a negro alrededor, fondo desenfocado.

## Elegir visual

Vasca se lee al instante y es mejor para tocar una cara; el azul separa de la piel. El B-boy integra mejor con luz roja y gana girando. La ciudad tira hacia dentro: no sirve para salir.
