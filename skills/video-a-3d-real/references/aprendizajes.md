# Aprendizajes del túnel IMG_0995

| Síntoma | Causa y arreglo |
|---|---|
| El recorrido sale en trocitos | Focal libre: cada trozo inventa la suya. Se calcula con un trozo corto y se fija para todo |
| Se pierde en los barridos | Hacen falta más fotogramas justo ahí; `1_sfm.py` los mete según el movimiento |
| Casi no encuentra puntos | Vídeo oscuro: contraste local (CLAHE) antes de buscar puntos |
| Colores lavados | El iPhone graba HLG; hay que convertir a SDR. Ya va en el paso 1 |
| La arista de techo o suelo no cuadra con la boca | No está en el plano del muro y se ve con paralaje. Por eso `c` y `f` se corrigen con la distancia de la cámara; `l` y `w` no |
| Muro con altura distinta en cada tramo | Se estaban mezclando dos líneas distintas. Confirma cuál es la arista viendo dónde se dobla la junta |
| Mancha de linterna en la textura | Se separa mirando el mismo punto desde muchos fotogramas. No sirve un simple igualado de brillo |
| Pintura quemada o apagada tras limpiar | El hormigón estimado cogía pintura. Se usa un perfil vertical por sección; si aún pasa, añade una sección |
| Los lilas se vuelven grises | Se quitaba todo el azul. `neutralizar` 0.7 mantiene los colores como en el vídeo |
| Esquinas negras en costuras | Huecos sin imagen; se rellenan antes de deformar |
| Junta 3D muy marcada junto a la mancha real | Puede bailar hasta unos 10 cm: por eso la ranura es fina y clara |
| Techo y suelo como textura | Con luz rasante no sale nada útil. Van en hormigón de Blender, y se dice |

Para revisar costuras, mira recortes de 2 módulos a buen tamaño, no solo el muro entero.
