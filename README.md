# Skills de visuales 3D y vídeo

Skills para agentes de IA, en español, sobre Blender, tracking de cámara y visuales integrados en vídeo real. Usan el formato abierto `SKILL.md` ([agentskills.io](https://agentskills.io)), así que no dependen de una IA concreta.

| Skill | Para qué sirve |
|---|---|
| [camara-real-a-blender](skills/camara-real-a-blender/SKILL.md) | Pasa la cámara de un vídeo real a Blender, animada y a escala |
| [video-a-3d-real](skills/video-a-3d-real/SKILL.md) | Convierte un sitio grabado con el móvil en un modelo 3D con sus texturas reales |
| [visual-en-video](skills/visual-en-video/SKILL.md) | Integra un visual 3D en un vídeo real como holograma LED |
| [iluminacion-postpro-blender](skills/iluminacion-postpro-blender/SKILL.md) | Iluminación, compositor y renders de prueba en Blender |

## Instalación

### En la app de Claude (otra cuenta)

1. Activa la ejecución de código en los ajustes de la cuenta.
2. Descarga los ZIP de `para-claude/`. Hay uno por skill; no los descomprimas.
3. Ve a [claude.ai/plugins](https://claude.ai/plugins), pulsa «Add» y luego «Upload plugin». Sube cada ZIP por separado.

Si los menús han cambiado, mira [la ayuda de Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### En agentes de programación

Copia las carpetas de `skills/` donde las busque tu agente. Las rutas pueden cambiar entre versiones; compruébalas en su documentación.

| Agente | Carpeta en tu proyecto |
|---|---|
| Claude Code | `.claude/skills/` |
| Codex, Gemini CLI | `.agents/skills/` |
| Cursor | `.cursor/skills/` |
| GitHub Copilot | `.github/skills/` |

**Un chat sin soporte de skills:** adjunta el `SKILL.md` y los archivos de `references/` y `scripts/` que mencione, y escribe: «Sigue estas instrucciones para lo que te voy a pedir». Los scripts solo funcionarán si esa IA puede ejecutar código; si no, ejecútalos tú.

Si cambias una skill, vuelve a generar su ZIP: `cd skills && zip -r ../para-claude/NOMBRE.zip NOMBRE` (borra antes el antiguo).

## Requisitos

- Tracking y 3D: Python con `pycolmap`, `bpy`, `opencv-python-headless` y `matplotlib`.
- `visual-en-video`: además `ffmpeg`, un compilador de C y los modelos de recorte que indica `references/recorte.md`.
- `iluminacion-postpro-blender`: Blender, mejor con un MCP que permita ejecutar Python.

## Limitaciones

- Los scripts de `visual-en-video` son el código real de un plano concreto. Llevan rutas `/home/claude` y posiciones en píxeles de ese clip: hay que adaptarlas. No se incluyen los vídeos ni las escenas originales.
- Los shaders `holograma.vert` y `holograma.frag` no se han probado en TouchDesigner.
