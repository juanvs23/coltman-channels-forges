# Providers — models, limits, costs and failure modes

`generate.sh` hides all of this. Read it when a render fails, when you need a capability the defaults do not expose, or when the user asks what something will cost.

Model availability was verified against the keys in `~/.zshrc`. Re-check with:

```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/models?key=$GEMINI_API_KEY" | jq -r '.models[].name' | grep veo
curl -s https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY" | jq -r '.data[].id' | grep sora
curl -s https://api.dev.runwayml.com/v1/organization -H "Authorization: Bearer $RUNWAY_API_KEY" -H "X-Runway-Version: 2024-11-06" | jq '{creditBalance, models:(.tier.models|keys)}'
```

---

## 1. Model matrix

| `--model` | Model id | Audio | Duration | Aspect | Max res | ≈ $/sec | Use for |
|---|---|---|---|---|---|---|---|
| `lite` | `veo-3.1-lite-generate-preview` | yes | 4 / 6 / 8 | 16:9, 9:16 | 720p | 0.10 | Cheapest sanity check on a composition |
| `fast` | `veo-3.1-fast-generate-preview` | yes | 4 / 6 / 8 | 16:9, 9:16 | 720p | 0.15 | **The draft tier.** Default in `auto` |
| `veo` | `veo-3.1-generate-preview` | yes | 4 / 6 / 8 | 16:9, 9:16 | 1080p | 0.40 | **The finisher.** Best prompt adherence, best audio, best hands |
| `sora` | `sora-2` | yes | 4 / 8 / 12 | 16:9, 9:16 | 720p | 0.10 | Cheap sound, strong physics, 12s when you need length |
| `sora-pro` | `sora-2-pro` | yes | 4 / 8 / 12 | 16:9, 9:16 | 1792x1024 | 0.30 | Highest fidelity, slowest queue |
| `runway` | `gen4_turbo` (i2v) / `veo3.1` (t2v) | gen4: **no** | gen4: 2–10 · veo3.1: 4/6/8 | see below | 720p | 0.05 | Fallback, and silent B-roll from a still |

**Prices are approximate** and change without notice. They exist so the script can print an estimate and keep the operator honest — they are not a billing source. `generate.sh --dry-run` prints the estimate for every model in the resolved chain without spending anything.

Runway bills in **credits**, not dollars, and the balance is small. Check it before relying on that path; `gen4_turbo` at 10s costs roughly half a typical remaining balance.

---

## 2. Hard limits that bite

| Limit | Value | Consequence |
|---|---|---|
| **Veo prompt length** | 480 input tokens (~350 words) | Silently truncated. The tail — imperfections, punctum, sound, grade — is what you lose. `generate.sh` warns past 380 words |
| **Runway `promptText`** | 1000 characters | Hard rejection. Roughly 150 words: use a compressed prompt for Runway paths |
| **Veo 1080p** | 16:9 only | The script forces 720p on 9:16 |
| **Veo image field** | `bytesBase64Encoded`, **not** `imageBytes` | The SDK/Vertex spelling is rejected with "isn't supported by this model". Verified against the live API |
| **Sora `--image`** | No working multipart path — `/v1/videos` rejects a plain file part for `input_reference` | The script errors out instead of silently generating from text alone. Use `--model veo` or `--model runway` for Path B |
| **Veo `lastFrame`** | Requires `--image` too | Enforced in preflight |
| **Aspect ratios** | Veo and Sora: 16:9 and 9:16 only. Runway Gen-family also takes `1104:832`, `832:1104`, `960:960`, `1584:672` | For 2.39:1, render 16:9 and crop in post with ffmpeg |
| **Generation time** | 40s–6min typical, longer under load | `--timeout` defaults to 900s; the poll prints elapsed time |
| **Runway concurrency** | 3 concurrent jobs | Do not fan out video generations in parallel |

---

## 3. What each provider is actually good at

**Veo 3.1** — the best instruction-follower of the three. It respects named shot sizes, camera heights, lens lengths and light ratios more literally than the others, and its native audio is the only one that reliably syncs a foley event to an on-screen cause. It is also the most eager to burn in **subtitles and captions**, especially when the prompt contains quoted dialogue; the default negative prompt exists for that reason. Supports first-frame (`--image`), last-frame interpolation (`--last-frame`) and reference images.

**Sora 2** — the best physics: contact, weight, collisions, cloth. Cheaper than Veo standard and offers 12 seconds. Weaker on precise framing language — it interprets a shot description rather than executing it, so it is a poor choice when the composition is the deliverable. **Text-to-video only here** — Path B belongs on Veo.

**Runway** — fastest and cheapest, and `gen4_turbo` is a solid image-to-video animator when you already have a strong still and only need believable movement. `gen4_turbo` produces **no audio**. Runway also exposes `veo3.1` if the Gemini key is unavailable, but at Runway's credit pricing rather than Google's.

---

## 4. Failure modes and what they mean

| Error / symptom | Cause | Fix |
|---|---|---|
| `NO_PROVIDER` (exit 3) | No key for the requested model | Print the finished prompt as the deliverable instead |
| Exit 4, every model failed | Chain exhausted; per-model reasons printed | Read the `Fell back after:` block — usually quota, safety, or a bad image |
| Google 400 `Invalid value at parameters` | An unsupported duration/resolution/aspect combination | Let the script snap the values; do not hand-edit the request |
| Google returns done with no video, `raiMediaFilteredReasons` set | Safety filter — usually a named person, a real brand, a minor, or violence | Describe the *type*, never the name. "A service uniform with an unbranded patch" |
| Job never completes before timeout | Provider under load | Re-poll rather than re-generate — the operation id is printed as `job:` and is still valid |
| `--image is not supported on Sora here` | Sora has no working image path in this script | `--model veo` (best) or `--model runway` |
| Runway 400 on `promptText` | Over 1000 characters | Compress the prompt for the Runway path |
| Video downloads at 0 bytes | Expired signed URL | Re-run; Veo file URIs are short-lived |

---

## 5. Things the script deliberately does not do

- **No `--n`.** Video variations cost dollars each. The workflow is draft once cheaply, look at it, fix one thing, finish. If you genuinely want two takes, run it twice and say why.
- **No parallel fan-out.** Every provider here rate-limits concurrency, and a failed parallel batch costs the same as a successful one.
- **No automatic upscale or interpolation.** If the user wants 4K or 60fps, that is an ffmpeg or Topaz step after the fact, not a generation parameter.
- **No shape-probing against the live API.** Sending a request with one "obviously illegal" field to check the rest of the JSON is tempting and it is how the `bytesBase64Encoded` bug above was found — but it only works when the field really is illegal. Runway's `gen4_turbo` accepted `duration: 7`, ran the generation, and burned 35 credits. If you must probe, use a field with a *server-enumerated* set (Runway `ratio`, Sora `seconds`, Veo `durationSeconds`) and read the error before repeating it.
- **No stitching.** Multi-shot sequences are several generations concatenated afterwards:
  ```bash
  printf "file '%s'\n" clip1.mp4 clip2.mp4 > list.txt
  ffmpeg -f concat -safe 0 -i list.txt -c copy sequence.mp4
  ```
  Only do this when the user asked for a sequence. One request means one shot.
