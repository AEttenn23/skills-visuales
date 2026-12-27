# Pasarlo a movimiento

Estado: cadena completa hecha en IMG_0977, fotogramas 20 a 80 con el B-boy. **Sin probar:** la mano atravesando (no sale en ese clip) y Vasca en movimiento.

1. `1_recorte.py`: conversión de color y RVM en orden.
2. `2_camara.py`: parte del fotograma con geometría conocida y sigue puntos del fondo en ambos sentidos (Lucas-Kanade más PnP). Los puntos 3D salen de lanzar rayos contra la sala. Usa ejes a derechas (u, v, **-n**): con n directa sale una cámara en espejo que parece casi buena.
3. `3_pulir_camara.py`: ajuste conjunto con suavidad. Resultado: 0,54 px de error mediano a 540 px de ancho.
4. `4_ver_marco.py`: dibuja el marco encima. Míralo antes de renderizar nada.
5. `5_zonas_y_volumen.py`: pelo fino, zonas y profundidad, unos 4 s por fotograma.
6. `6_exportar_animacion.py` y `7_render_personaje.py`: personaje desde la cámara del clip, unos 14 s por fotograma en 2 núcleos con otra tarea a la vez.
7. `8_montaje.py`: sala, personaje, estela, trozos, polvo, luz nueva y efectos comunes, todo por fotograma. `SCL=.667` para probar (4 s por fotograma) y `SCL=1` para el final (12 s). `OUT` es la carpeta. A 1080p lanza **un solo proceso** (`20 81 1`): con dos se agota la memoria y uno muere sin avisar. Cuenta los fotogramas antes de codificar.

Prueba primero 8 fotogramas sueltos, luego el tramo a media resolución en hoja de contacto, y solo entonces el final.

## Fallos que salieron en movimiento y su arreglo

- **Pelo iluminado como piel:** el modelo de zonas llama "sombrero" al pelo visto así. Suma los canales 1 y 2 por encima del cuello.
- **Costura vertical que cruza la imagen:** el humo se repetía sin ser periódico. Genera el ruido con relleno `wrap`.
- **Rectángulo blanco flotando:** la estela usa renders anteriores cortados por el borde del cuadro. Difumina ese borde antes de desplazarlos.
- **Anillo gris en el labio:** brillo especular en zona de sombra. Multiplícalo por la luz que recibe la cara.
- **Filo con picos en el pelo:** mide la distancia al borde sobre la máscara suavizada; la máscara real sigue dando los pelos sueltos.
- **Cambio de luz brusco:** en este clip `k` va de 0 a 1 entre los fotogramas 30 y 43. Con 6 fotogramas saltaba.
- **Labios grises:** todo lo que no es pelo ni ropa por encima del cuello es piel.

## La entrada

El marco es un rectángulo en el plano e = 1,38 m, desde la esquina izquierda (u = 0). Lo de dentro se sustituye; lo de fuera es real. En IMG_0977 el interior asoma hacia el fotograma 32 y llena el plano hacia el 46.

## Que no parpadee

- Suaviza en el tiempo percentiles de profundidad, centros de cara y color de la luz.
- Referencia las posiciones al centro de la cara, no a píxeles fijos.
- Partículas y polvo con vida propia en 3D, no sorteadas en cada fotograma.
- Humo que se desplaza con la cámara; solo el grano cambia cada fotograma.
- Desenfoque de movimiento con el desplazamiento real de la cámara.

## Control `k`

0 en la calle; sube con la parte de visual visible; pico corto al tocar (bloom fuerte, polvo, glitch local); baja con retraso al salir. También mezcla la luz real con la nueva.

## Pedir para regrabar

Exposición y enfoque bloqueados y bajos; pasar despacio; mano estirada con dedos abiertos, siempre en plano; él un poco a la izquierda; fondo oscuro detrás de cara y mano; evitar el tubo blanco de la entrada, que deja un velo.

## Lo que el autor prefirió al verlo en movimiento

- **Él, tal cual se grabó, con más sombra.** La luz nueva, el rim y el halo le hacían destacar demasiado. En vídeo no se reilumina: se baja exposición **sobre el HDR** (no sobre el SDR quemado), se marca su propia luz y se iguala el brillo de la cara entre fotogramas. `SOM` regula la sombra. `RIM` es 0; 0,45 es muy tenue.
- **Entrada progresiva.** La calle ya va medio oscura antes de que aparezca el visual (`dk`, `noche`).
- **El personaje le mira, pero está clavado a la sala.** `7b_personaje_mira.py`: un solo giro y un solo punto para todo el plano, calculados con sus huesos y la cara de la persona en un fotograma central. Hacer que le siguiera (giro y deriva por fotograma) se veía como un mal seguimiento.
- **Recorte estable.** `5b_recorte_estable.py`: lleva las máscaras vecinas al fotograma con flujo óptico y hace la mediana. Quita islas y saltos de color.
- **Cámara de móvil.** `9_camara_movil.py`: exposición que llega tarde, se pasa y corrige; baja al entrar la cabeza brillante; blanco que tarda más; ruido al subir ganancia. El enfoque (`foc` en `8_montaje.py`) se va a medias al fondo y vuelve con un rebote, con una respiración de zoom del 1,6 %.
- **Cámara: el método bueno está en `camara.md`.** Lo de abajo sobre tramos cosidos quedó superado.
- **Seguimiento de cámara fino.** `2b_puntos_1080.py` y `3b_camara_fina.py`: puntos repartidos por zonas a 1080p y ajuste con poco suavizado, porque suavizar mucho borra el temblor de la mano y el 3D patina. Error mediano: de 4 a 1,5 px. Compruébalo dibujando puntos fijos y al personaje **sobre el vídeo original sin tapar** antes de renderizar.
- **Borde de la entrada.** Si cambia la cámara, revisa `U0` (borde izquierdo de la sala) entre los fotogramas 34 y 46: si queda corto, asoma el tubo azul de la tienda.
- **Recorte bueno.** `5c_recorte_birefnet.py`: BiRefNet-matting (MIT, `BiRefNet-matting-epoch_100.onnx`, en las releases de GitHub de ZhengPeng7/BiRefNet). Conserva pelos sueltos y nuca; el anterior los cortaba. Se le pasa solo la zona de cabeza y hombros a tamaño real. Unos 30 s por fotograma en 2 núcleos y picos de más de 8 GB: necesita archivo de intercambio. `5d_mascara_final.py` lo une con el cuerpo y lo estabiliza con los fotogramas vecinos.
- **Color del borde.** El filo claro de la cara es luz del local real. En el montaje se sustituye por el color de dentro.
- **El borde del visual va pegado a algo real.** `3c_canto_real.py` busca el canto del pilar en cada fotograma. Un borde que flota en mitad de un panel se ve como mal tracking aunque la cámara esté bien.
- **Nada de partículas por delante de él.** Se probaron y no le convencieron. Solo dentro del visual, detrás de la persona.

- **Recorta desde el HDR a poca exposición (0,17) y con el velo restado.** En la imagen normal, el tubo encendido quema el pelo y el modelo se inventa el borde. A poca exposición, pelo, nuca y tubo se separan solos. El color de la persona sale de esa misma imagen, con cara y pelo igualados entre fotogramas.
- **Si uno o dos fotogramas siguen mal** (persona justo delante de la luz), lleva la máscara del vecino con `5e_fotogramas_quemados.py`.
- **Los reflejos en cristal negro engañan al seguimiento.** Se mueven, pero no son la pared. Al principio del clip se usa solo la fachada: ladrillo y canto del pilar (`3d_*`). Compruébalo con `3e_comprobar_fachada.py`: con la fachada enderezada, los ladrillos deben quedarse quietos.
- **La sala y el borde de la entrada usan la misma cámara.** Corregir solo el borde hace bailar lo de dentro.
- **Su PC (RTX 4060, 12 hilos).** El modelo de recorte no cabe en 8 GB por DirectML. Con el procesador va a 16 s por fotograma, el doble de rápido que la nube. `recorte_en_su_pc.py` se lanza como proceso aparte desde el Blender abierto, sin bloquearlo ni cerrarlo. Todo queda en `mano_pantalla\\recorte_gpu`. Pide permiso antes.

- **Si la cámara se mueve mucho al principio, corrige solo el giro.** Ajustar giro y posición a la vez con la fachada casi plana diverge. `3f_giro_inicio.py` deja fijo el centro de cámara y `3g_cose_inicio.py` lo une al resto. En los fotogramas más movidos, marca a mano dos o tres esquinas.
- **La salida también se ancla a algo real.** `3h` saca la cámara mientras hay puntos; después `3i_bordes_salida.py` busca el canto de la pared y el filo del cartel, y `3j_une_camaras.py` calcula el giro con ellos. El hueco del visual lo recortan esos bordes medidos. Mira siempre el salto en grados entre fotogramas vecinos: un pico es una unión mal hecha.
- **Decorado hasta el final del recorrido.** La sala tiene que llegar hasta la pared real del otro lado. Si la cámara cruza una pared del decorado, quítala en ese tramo: por detrás se ve como una mancha oscura.
- **Vuelta a la calle.** `SAL(t)` devuelve la luz real poco a poco; la exposición del móvil sube tarde y se pasa un poco, y la canción vuelve a quedarse detrás de la pared.

## Sonido

`scripts/sonido/mezcla.py`. Se coloca la canción para que un golpe fuerte caiga en la entrada del personaje y otro al encenderse el visual. En la calle suena detrás de una pared (solo graves), casi se calla justo antes y se abre entera con el golpe. Durante el desenfoque se ahoga un poco. Encima: zumbido de tubo, chispazos, golpe grave y una nota metálica. Salida a -14 LUFS.

La imagen usa las mismas envolventes (`snd/env.npz`): bombo → teles y humo; caja → glitch y estela del personaje; platos → chispas. Él apenas reacciona, para no destacar.
