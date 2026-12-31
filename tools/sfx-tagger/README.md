# tools/sfx-tagger

Self-contained audio classification (**AST AudioSet 527 classes**) and semantic
text-to-audio search (**CLAP**) for indexing real SFX libraries without
duplicating MP3 files.

- Models & cache live in `tools/sfx-tagger/models/` (gitignored).
- Virtualenv lives in `tools/sfx-tagger/.venv/` (gitignored).
- Precomputed embeddings live in `tools/sfx-tagger/cache/clap-embeds.npz`.
- Searchable catalog lives in `catalogs/sfx/sfx-library-index.json`.

## Usage

```bash
tools/sfx-tagger/.venv/bin/python tools/sfx-tagger/index_sfx.py \
  --source bundled=assets/sfx \
  --source mixkit=/mnt/1TB/IA/video-channels/agentic-channel-system/core/assets/library/SFX

tools/sfx-tagger/.venv/bin/python tools/sfx-tagger/search_sfx.py \
  "earthquake rumble low vibration" \
  "wooden structure creaking" \
  "glass shattering breaking" \
  "heavy door slam furniture crash" \
  "cartoon falling slide whistle" \
  --max-dur 10 --top 5
```
