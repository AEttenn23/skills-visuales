---
name: visual-en-video
description: Mete un visual 3D (Vasca, B-boy u otro) en un vídeo real grabado con el móvil, saliendo de una pared o entrada como holograma LED, con recorte, contraluz, rimlight, bloom y efectos comunes. Úsala siempre que se pida integrar un visual en un clip, que algo salga en 3D de un sitio, atravesarlo con la mano, reiluminar a una persona para que encaje, o cuando algo "no se ve integrado", "canta" o "parece IA".
---

# Visual en vídeo real

Convierte un sitio de un clip real en un mundo hecho con un visual del usuario, y a la persona en alguien que de verdad está delante. Nació con IMG_0977 (paso andando por una tienda de vending) y los visuales Vasca y B-boy.

Lo que hace creíble el plano, por orden de peso: **la luz sobre la persona**, el borde del recorte, la perspectiva, y al final los efectos. Si algo no se ve integrado, empieza por la luz, no por añadir efectos.

## Cómo trabajar con el usuario

- Mira el clip primero y di qué superficie se sustituye y en qué segundo pasa lo importante. En IMG_0977 la mano no salía en ningún fotograma: revisa todos antes de prometer nada.
- Trabaja sobre **un fotograma** hasta que dé el OK. Solo entonces, un trozo corto en movimiento, y después el vídeo entero.
- Respuestas cortas, en español. Él señala fallos sobre la imagen: amplía esa zona a x3 o más antes de contestar, junto al original y la máscara.
- Avisa antes de usar Higgsfield. Su plan tiene modo «Ilimitado» en la web (Imagen, Seedream 4.5), gratis; por la conexión no. Probado como relight: aplasta las sombras y **no le gustó**.
- No borres ni sobrescribas en su PC, y renderiza fuera de su máquina si tiene otro render en marcha. Si está libre, prefiere que se use para acabar antes.

## Pasos

1. **Color de partida.** El iPhone graba en HLG/BT.2020. Convierte con `scripts/fotograma/sdr.py`; un tonemap por canal quema los rojos y se come la cara. Guarda además la luz lineal de escena: es de donde sale la textura al reiluminar.
2. **Geometría.** Marca en un fotograma las rectas de la pared (4 esquinas) y saca la cámara con `geo.py`. Comprueba que los ejes u, v y n salen perpendiculares.
3. **Recorte.** Lee `references/recorte.md`.
4. **El visual.** Lee `references/holograma.md`: relieve desde vídeo o modelo real, sala completa, shader LED.
5. **Luz sobre la persona.** Lee `references/luz.md`. Es el paso que más vueltas dio.
6. **Efectos comunes.** `scripts/fotograma/efectos_comunes.py`: van sobre todo el plano, con un solo control `k` de 0 a 1.
7. **Cámara.** Lee `references/camara.md` antes de mover nada: el decorado tiene que quedar atornillado a la pared real.
8. **Movimiento.** Lee `references/video.md`.
9. **Reel.** `scripts/video/10_reel_antes_despues.py`: primero el efecto, luego el original con el mismo movimiento, textos en blanco y con humor absurdo ("esto es una tienda de vending 24 h"), unos 8 s.

## Gustos confirmados

- Distopía turbia, nada clean: módulos muertos, señal rota, humo, grano.
- **Nada del sitio real dentro**: techo, tubos y paredes pasan a ser visual. Queda lo de fuera (letrero, calle).
- El 3D tiene que notarse mucho: romper el marco, salir 0,7 a 1 m, sala con relieve.
- El visual emite luz, y esa luz cae sobre él y sobre el entorno.
- Él, **a medio contraluz**: la luz roza el borde de la cara y se apaga enseguida. Los oscuros, oscuros de verdad.
- Bloom medio. El fuerte, solo como pico al tocar.
- El polvo del B-boy es parte del visual: sácalo de su escena (`Polvo`, `Polvo_B`).
- Glitch solo alrededor del contacto.
- Rayos de luz desde la silueta: **no**, quedan a póster.

## Fallos que ya pasaron

| Se ve | Causa | Arreglo |
|---|---|---|
| Rojo quemado, cara plana | Tonemap por canal del HDR | Curva sobre luminancia y compresión de gama (`sdr.py`) |
| Línea negra junto al filo | Hueco oscuro del fondo justo detrás, o fondo oscurecido pegado a él | Rellenar con aire iluminado hasta la media local, sin tocar al protagonista |
| Filo con borde azul o verde | Aberración cromática sobre el contorno | Excluir la persona con 60 px de margen |
| Filo blanco en la nuca | Se puso igual en todo el contorno | Blanco solo donde el borde mira al visual; atrás, rojo suave y ancho |
| Filo que se vuelve gris | Se bajó la intensidad del blanco | Al alejarse, cambia el **color** hacia el del ambiente |
| Pelo negro donde debería brillar | Normales suavizadas que miran hacia dentro | Añadir volumen desde la distancia al borde |
| Pelo canoso | Demasiada luz cenital | Luz ancha solo a 40 px del borde y modulada por hebra |
| Cara de barro | Luz comprimida y sin textura | Rampa de tonos según luz recibida y detalle del HDR |
| Coronilla de casco | Contorno suavizado a mano | Recorte de alta resolución en vez de retocar |
| Trozos que parecen confeti | Pocos y grandes | Muchos, de 1 a 3 mm, y pocos cerca de cámara |
| El decorado se mueve respecto a la pared | Cámara hecha a trozos | Una sola cámara para todo el clip (`camara.md`) |
| La sala se corta en seco | No tiene borde | Marco con grosor |
| Un fotograma en negro | División por cero de canto | Limpiar valores y revisar brillo por fotograma |
| Muaré en la cara de LED | Los puntos seguían la profundidad | Trama proyectada desde la pared, fundida con la distancia |

## Entrega

Fotogramas en JPG con nombre estable (`prueba_<visual>_<que>.jpg`). En la carpeta de su PC que indique el usuario, solo cuando lo pida.

## Sobre los scripts

`scripts/fotograma` es el código real de la escena, con **posiciones en píxeles del fotograma 75 de IMG_0977** y rutas `/home/claude`. Sirve de base: cambia primero esquinas, polígonos y centros. `scripts/video` ya es por fotograma y solo depende de la geometría.
