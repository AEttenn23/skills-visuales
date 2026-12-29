# Recorte

- **Pelo**: IS-Net (`isnet-general-use.onnx`, en las releases de `danielgatis/rembg`) sobre un recorte de la cabeza a 1024 px. Da la coronilla y los pelos sueltos reales, pero arrastra cintas y tubos pegados al pelo: recórtalo con una envolvente suave, o con el recorte de RVM dilatado unos 15 px.
- **Cuerpo y estabilidad**: Robust Video Matting (`rvm_mobilenetv3_fp32.onnx`), `downsample_ratio` 0.45, pasando los fotogramas en orden y repitiendo el primero 3 o 4 veces.
- **Zonas** (piel, pelo, cuello, ropa): `resnet18.onnx` de las releases de `yakhyo/face-parsing`. Evita dibujar polígonos a mano por fotograma.
- **Mejilla contra un fondo del mismo color**: ningún modelo acierta. Traza el contorno a mano en el fotograma y dilo. Al grabar, pide fondo oscuro detrás de cara y mano.
- Usa los píxeles originales dentro de la figura y el color reconstruido del modelo solo en el borde: el reconstruido trae una trama que canta al subir contraste.
- Mira siempre original, máscara y resultado juntos, a x3, en coronilla, sien, mejilla, cuello y hombro.
