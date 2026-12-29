# Skills de visuales 3D y vídeo

Skills para agentes de IA sobre Blender, tracking de cámara, visuales integrados en vídeo real, TouchDesigner y reels. Usan el formato abierto `SKILL.md` ([agentskills.io](https://agentskills.io)), así que no dependen de una IA concreta.

## Mías

| Skill | Para qué sirve |
|---|---|
| [camara-real-a-blender](mias/camara-real-a-blender/SKILL.md) | Pasa la cámara de un vídeo real a Blender, animada y a escala |
| [video-a-3d-real](mias/video-a-3d-real/SKILL.md) | Convierte un sitio grabado con el móvil en un modelo 3D con sus texturas reales |
| [visual-en-video](mias/visual-en-video/SKILL.md) | Integra un visual 3D en un vídeo real como holograma LED |
| [iluminacion-postpro-blender](mias/iluminacion-postpro-blender/SKILL.md) | Iluminación, compositor y renders de prueba en Blender |

## No mías

En [`no-mias/`](no-mias/) hay skills de otras personas que uso. Cada una mantiene su autor y su licencia.

| Skill | Autor | Licencia |
|---|---|---|
| [ig-reel](no-mias/ig-reel/SKILL.md): guiones y hooks para reels | Jake Schincariol, [repo original](https://github.com/Jakeschincariol/instagram-agent-skill) | [MIT](no-mias/ig-reel/LICENSE.txt) |
| [touchdesigner](no-mias/touchdesigner/README.md): 19 skills y conexión con TouchDesigner | Derivative Inc., [repo original](https://github.com/TouchDesigner/TDMCP) | [TDMCP License](no-mias/touchdesigner/LICENSE.md) |

`ig-reel` menciona otras skills del mismo pack (`/ig-human`, `/ig-viral`…) que no están aquí: se instalan desde su repo original.

## Instalación

### En otra sesión de Claude Code

Lo más rápido: abre este repo en la sesión y Claude carga las skills de `.claude/skills/`. En Windows usa mejor la otra forma, porque esa carpeta son enlaces simbólicos.

Para tenerlas en todos tus proyectos, escribe en Claude Code:

```
/plugin marketplace add AEttenn23/skills-visuales
/plugin install mias@skills-visuales
/plugin install ig-reel@skills-visuales
/plugin install touchdesigner@skills-visuales
```

### En la app de Claude (otra cuenta)

1. Activa la ejecución de código en los ajustes de la cuenta.
2. Descarga los ZIP de `para-claude/`. Hay uno por skill, y `touchdesigner.zip` lleva las 19 juntas; no los descomprimas.
3. Ve a [claude.ai/plugins](https://claude.ai/plugins), pulsa «Add» y luego «Upload plugin». Sube cada ZIP por separado.

Si los menús han cambiado, mira [la ayuda de Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### En agentes de programación

Copia las carpetas de `mias/`, `no-mias/ig-reel` y las de `no-mias/touchdesigner/skills/` donde las busque tu agente. Las rutas pueden cambiar entre versiones; compruébalas en su documentación.

| Agente | Carpeta en tu proyecto |
|---|---|
| Claude Code | `.claude/skills/` |
| Codex, Gemini CLI | `.agents/skills/` |
| Cursor | `.cursor/skills/` |
| GitHub Copilot | `.github/skills/` |

**Un chat sin soporte de skills:** adjunta el `SKILL.md` y los archivos de `references/` y `scripts/` que mencione, y escribe: «Sigue estas instrucciones para lo que te voy a pedir». Los scripts solo funcionarán si esa IA puede ejecutar código; si no, ejecútalos tú.

Si cambias una skill, vuelve a generar su ZIP: `cd mias && zip -r ../para-claude/NOMBRE.zip NOMBRE` (borra antes el antiguo).

## Requisitos

- Tracking y 3D: Python con `pycolmap`, `bpy`, `opencv-python-headless` y `matplotlib`.
- `visual-en-video`: además `ffmpeg`, un compilador de C y los modelos de recorte que indica `references/recorte.md`.
- `iluminacion-postpro-blender`: Blender, mejor con un MCP que permita ejecutar Python.

## Limitaciones

- Los scripts de `visual-en-video` son el código real de un plano concreto. Llevan rutas `/home/claude` y posiciones en píxeles de ese clip: hay que adaptarlas. No se incluyen los vídeos ni las escenas originales.
- Los shaders `holograma.vert` y `holograma.frag` no se han probado en TouchDesigner.
