# workers — the sockets, not the asset

Nothing here is an implementation. Each file says **how to call** a tool that
already exists and owns its own code. A worker is a paragraph, and replacing a
tool is replacing a paragraph.

The rule: no catalog, no craft and no channel names a tool, a model, an
endpoint or a version. If one does, it has taken a level below its own.

| Worker | Calls | Replaced by |
| --- | --- | --- |
| `voice.md` | `voice-forge` —local TTS, Ming-3 + tone-color-vc | any TTS |
| `music.md` | `ACE-Step` —local music composition | any music model |
| `images.md` | `coltman-images-service` —FLUX.2 klein / MOSS-Image | any image model |
| `render.md` | `HyperFrames` —HTML to MP4, deterministic | any renderer |
