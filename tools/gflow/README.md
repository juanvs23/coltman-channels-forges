# gflow (Google Flow MCP/CLI) — channel-studio socket

Instalado en channel-studio (NO registrado como MCP en opencode). Usa
`gflow-cli` para manejar **Google Flow** (labs.google/fx) — generación de
imágenes (Nano Banana/Imagen) y video (Veo/Omni), descarga/gestión de media.

- Upstream: https://github.com/ffroliva/gflow-cli (MIT, no oficial de Google)
- Paquete: `gflow-cli` (PyPI). Wrapper: `tools/gflow/run.sh` (uvx).
- **No oficial**: automatiza la UI de Flow con tu cuenta Google. Sujeto a ToS.
- **Costos**: video consume créditos Flow; imágenes no consumen créditos Veo pero
  cuentan contra cuota diaria. Prueba con `--no-spend`/dry-run cuando aplique.

## Uso (desde la raíz del repo)

```bash
tools/gflow/run.sh --help
tools/gflow/run.sh doctor
tools/gflow/run.sh auth login --browser chrome   # login manual (una vez, en el Chrome que se abre)
tools/gflow/run.sh mcp run --no-spend             # servidor MCP (seguro, sin tools que gasten créditos)
tools/gflow/run.sh mcp run                        # servidor MCP (completo)
```

## Notas para este proyecto
- Audio sigue local (voice-forge/ACE-Step). Flow se evalúa como fuente opcional de
  imágenes (protagonistas/consistencia) y/o video.
- Mantener MOSS como fallback local. No hardcodear en catálogos (socket reemplazable).
- Antes de producción: smoke test (5-10 planos mismo protagonista + 5 planos oscuros
  para ver política/censura) y medir cuota/tiempo para lote grande.
