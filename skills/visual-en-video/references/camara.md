# Que el decorado no se mueva (cámara)

Es el fallo que más veces señaló el autor ("está mal trackeado el espacio que hemos añadido"). Un error de pocos píxeles se nota cuando hay un marco o un borde pegado a algo real. Léelo antes de meter ningún decorado en un clip.

## Lo que no funcionó

- **Hacer la cámara a trozos y coserla.** Cada tramo tenía buen error por separado, pero en la unión (fotograma 37) la posición saltaba 15 cm y el giro lo compensaba. Con el fondo solo, colaba; con el marco, bailaba.
- **Mirar solo el error medio.** 1,5 px de mediana puede esconder un tramo malo con cinco puntos.
- **Corregir el borde a mano y dejar la sala con otra cámara.** Borde y sala se separan.
- **Seguir puntos de un fotograma al siguiente** con giros rápidos: se pierden todos y la deriva se acumula.

## Lo que funcionó

1. **Una sola cámara para todo el clip** (`3l_camara_de_una_vez.py`): giro libre en cada fotograma (la mano tiembla) y recorrido suave (una persona andando no salta). Todos los puntos y rectas a la vez, con peso robusto.
2. **Puntos desde plantillas fijas** (`2c_seguir_plantillas.py`): cada 2 fotogramas se eligen esquinas y se buscan en los 7 de antes y los 7 de después, prediciendo el giro. No hay deriva.
3. **Rectas reales** (`2d_rectas_reales.py`): tubos, cantos y filos se ven donde ya no hay puntos (movimiento rápido, pared negra). Con dos por fotograma basta para fijar el giro.
4. **Vertical es vertical.** Si varias rectas verticales salen inclinadas lo mismo (aquí, 9°), lo torcido es el decorado: aplómalo (`3m_aplomar_decorado.py`) en vez de forzar la cámara.
5. **Una recta 3D necesita sus dos puntos separados.** Si el ajuste los junta, la recta queda suelta y todo parece encajar sin encajar. Fija la altura de cada punto.

## Cómo comprobarlo antes de renderizar

- **La tira enderezada** (`3k_tira_del_canto_*.py`) es la prueba que mejor enseña el fallo: recorta una franja a lo largo del canto que predice la cámara y pon todos los fotogramas en fila. Si el canto no queda a la misma altura de la franja, se verá bailar. También sirve para marcar a mano la posición exacta y volver a resolver.
- **Rejilla fija sobre el vídeo original** (`3n_ver_rejilla.py`).
- **Prueba ciega:** calcula una recta con unos fotogramas y mira si cae encima cuando el objeto vuelve a salir. El tubo de los fotogramas 36–48 cayó en su sitio en el 101–108.
- **Lista los saltos** de posición y giro entre fotogramas vecinos: un pico que no está en el vídeo es una unión mala.
- Enseña el movimiento, no solo fotos sueltas: los fotogramas sueltos parecían bien.

## Al montar

- Boca, marco, sala y personaje usan la misma cámara. Fuera del marco manda el borde medido en la imagen, para tapar bien.
- El difuminado del borde se calcula con la velocidad **del propio borde**. Usar un punto lejano dejaba ver la tienda real por un hueco.
- **Marco.** Sin él, la sala se corta en seco y "no acaba". Chapa con grosor, sucia, estrecha (4,8 cm) y una tira de LED con tramos muertos (`marco` en `8_montaje.py`).
- Al ir justo de canto salen divisiones por cero: un fotograma entero en negro. Limpia los valores no válidos y busca fotogramas negros en el vídeo final.
- Si cambias la cámara, vuelve a renderizar también el personaje.

## Render repartido

`render_en_su_pc_montaje.py`: su PC desde el principio y la nube desde el final, hasta encontrarse. Tarda unos 8 minutos en vez de 16. Compara un fotograma hecho en los dos sitios antes de juntar. Prueba siempre el primer y el último fotograma de cada mitad antes de lanzar.
