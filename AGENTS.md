# Instrucciones para agentes

Las skills están en `mias/<nombre>/SKILL.md`, `no-mias/ig-reel/SKILL.md` y `no-mias/touchdesigner/skills/<nombre>/SKILL.md`. Si la tarea encaja con una, lee su `SKILL.md` entero antes de empezar y abre `references/` o `scripts/` solo cuando lo indique.

| Tarea | Skill |
|---|---|
| Sacar la cámara de un vídeo y llevarla a Blender, camera tracking, matchmove | `camara-real-a-blender` |
| Convertir un sitio grabado en vídeo en un modelo 3D con sus texturas | `video-a-3d-real` |
| Integrar un visual 3D en un vídeo real: recorte, luz, efectos | `visual-en-video` |
| Iluminar, ajustar el compositor o hacer renders de prueba en Blender | `iluminacion-postpro-blender` |
| Escribir el guion, el hook o los textos de un reel de Instagram | `ig-reel` |
| Cualquier cosa en TouchDesigner | `td-general` primero; ella indica las demás |

## Equivalencias

- Las rutas a `scripts/` y `references/` son relativas a la carpeta de cada skill.
- `execute_blender_code` es la herramienta del MCP de Blender para ejecutar Python. Sin ese MCP, ejecuta el mismo código en Blender (`blender -b archivo.blend --python script.py`) o pídele al usuario que lo pegue en el editor de texto.
- "El usuario" y sus gustos son los del autor original. Trátalos como punto de partida y pregunta a quien tengas delante.
- `--break-system-packages` solo hace falta en algunos Linux. En los demás casos usa un entorno virtual.
