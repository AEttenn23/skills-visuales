# Luz sobre la persona

Idea: quitar la luz de la tienda y poner la del visual. No es un filtro, es volver a iluminar.

1. **Textura** = log(luz de escena) menos su versión borrosa, a 16 y 60 px, y a 7 px en el pelo. Sale del HLG lineal, donde nada está recortado.
2. **Color propio** por zonas: piel, pelo, borreguito y tela. Tela roja con luz azul casi no devuelve luz (granate oscuro); con luz roja sí.
3. **Volumen**: Depth-Anything V2 small (releases de `fabio-sim/Depth-Anything-ONNX`, 518x518) más una cúpula hecha con la distancia al borde. Sin la cúpula, el contorno mira hacia dentro y queda negro.
4. **Luces** (vector en pantalla: x derecha, y abajo, z hacia cámara), para un visual a la derecha y detrás:

| Luz | Dirección | Papel |
|---|---|---|
| Roce a contraluz | (.90, -.16, -.66) ^1.35 | La principal en la cara |
| Penumbra | (.93, -.16, -.22) ^1.5, cae en 58 px | Que no corte en seco |
| Relleno | (.80, -.28, .30) ^2.6 | Muy bajo, 0.05 a 0.08 |
| Techo | (.10, -.92, -.42) ^1.5 | Color medio de la sala |
| Calle | (-.62, -.55, .55) ^1.5 | Casi nada |

5. **Rampa de tonos** en la zona iluminada: sombra saturada, medio rojo o naranja, alto casi blanco. Un solo color da cara de barro.
6. **Reflejos blancos** pequeños donde la normal devuelve la luz (exponente 38), rotos por el poro. En contraluz, a la mitad.
7. **Filo**, con la normal de contorno (ox, oy):
   - peso blanco = suavizado de `ox*.93 - oy*.37` entre .12 y .62
   - blanco: exp(-d/2.4)*1.45 + exp(-d/7)*.22
   - resto: rojo ambiente, exp(-d/9)*.20 + exp(-d/26)*.085, más arriba que a los lados
   - lejos del visual cambia de blanco a rojo, no a gris
8. **Aire detrás**: fuera del contorno, a menos de 95 px, sube los huecos oscuros hasta la media local (borroso de 75 px) por 1.25. Nunca encima del protagonista.
9. Tope suave en 0.36 y 0.50 de recorrido. Comprueba que casi nada pase de 245 en los tres canales.

La cara no cambia de rasgos: solo cambia la luz.
