# youtube-multi (multi-channel YouTube MCP/CLI) — channel-studio socket

Instalado en channel-studio (no registrado como MCP en opencode). Usa
`multi-channel-youtube-mcp` (`mcyt`) para manejar **varios brand channels de la
misma cuenta Google** desde un solo servidor, con un alias por canal.

- Upstream: https://github.com/mohamedabubasith/multi-channel-youtube-mcp (MIT)
- Config/datos viven AQUÍ (gitignored): `tools/youtube-multi/config/` y `tools/youtube-multi/data/`
- Secretos: `config/client_secret.json` (OAuth client, copiado desde la config de yt-studio en opencode). **NUNCA commitear.**

## Uso (desde la raíz del repo)

Listar comandos:
```bash
tools/youtube-multi/run.sh --help
```

Verificar estado (sin canales aún):
```bash
tools/youtube-multi/run.sh doctor
```

## Conexión OAuth (paso que debes completar tú)

El client OAuth ya está preparado (reusado del mismo proyecto Google Cloud que
usa yt-studio). Falta autorizar el canal en el navegador (login/consentimiento):

1. Ejecuta (abre el navegador; elige el brand channel "Pasado Oscuro" o el que toque):
```bash
tools/youtube-multi/run.sh auth add pasado-oscuro
```
2. Para agregar otro brand channel de la MISMA cuenta, repite con otro alias:
```bash
tools/youtube-multi/run.sh auth add <alias>
```
3. Confirma:
```bash
tools/youtube-multi/run.sh doctor
tools/youtube-multi/run.sh yt accounts list
```

Notas:
- Cada alias = un canal. Cada tool recibe `channel=<alias>` (nunca adivina).
- Los tokens quedan en el keyring del SO (o en config si se fuerza `MCYT_TOKEN_STORE=file`).
- Mismo proyecto Google Cloud/cliente OAuth que yt-studio (ya configurado).
- Este wrapper NO está registrado como MCP en opencode; se usa como tool/CLI de channel-studio.
