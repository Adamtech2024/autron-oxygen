# AuTron 6 Oxygen

Fine-tuning [`Qwen/Qwen3.5-2B`](https://huggingface.co/Qwen/Qwen3.5-2B) (Apache-2.0) into a frontend design + UI engineering assistant with **7 controllable thinking modes**, trained on a free Colab T4 (16 GB) with Unsloth, exported to GGUF for an 8 GB RAM local machine.

**Status:** first deliverable complete — training notebook, JSONL schema, validation/rendering library and a 14-example hand-written seed set. The synthetic data generator, inference wrapper, eval harness and GGUF release come next (see [Roadmap](#roadmap)).

## Repository layout

```text
autron-oxygen/
├── configs/
│   └── thinking_modes.json      # mode spec: prompts, budgets, sampling, validation bands
├── data/
│   ├── schema.json              # JSON Schema (draft 2020-12) for one JSONL row
│   └── seed/
│       └── seed_smoke.jsonl     # 14 hand-written examples (12 train / 2 val)
├── notebooks/
│   └── autron6_oxygen_t4.ipynb  # Colab: install → train → smoke test → save → GGUF
├── scripts/
│   ├── autron_data.py           # load / validate / render examples (stdlib-only import)
│   ├── validate_data.py         # CLI validator
│   ├── build_seed.py            # dumps scripts/seed_src/* → data/seed/seed_smoke.jsonl
│   └── seed_src/                # the hand-written examples, split by mode depth
├── LICENSE                      # Apache-2.0
└── NOTICE                       # third-party attribution (Qwen, Unsloth)
```

## Thinking modes

All modes share one base system prompt; each mode adds a depth directive and, except `minimal`, enables Qwen3.5 thinking through the chat template. Qwen3.5 has **no** `/think` soft switch, so the mode is carried by the system prompt (in-band) and enforced by token budgets at decode time (out-of-band).

| Mode | `enable_thinking` | Authoring target (think tokens) | Decode cap (`max_think_tokens`) | Final-answer budget | Sampling (temp / top_p / top_k / min_p / presence) |
| --- | --- | --- | --- | --- | --- |
| `minimal` | `false` | none | 0 | 2048 | 0.7 / 0.8 / 20 / 0 / 1.5 |
| `low` | `true` | 30–180 | 256 | 2048 | 0.6 / 0.95 / 20 / 0 / 0 |
| `medium` | `true` | 180–600 | 1024 | 3072 | 0.6 / 0.95 / 20 / 0 / 0 |
| `high` | `true` | 600–1300 | 2048 | 3072 | 0.6 / 0.95 / 20 / 0 / 0 |
| `xhigh` | `true` | 1300–2600 | 3584 | 4096 | 0.6 / 0.95 / 20 / 0 / 0 |
| `max` | `true` | 2600–4600 | 5120 | 4096 | 0.6 / 0.95 / 20 / 0 / 0 |
| `auto` | `true` | model chooses; reasoning starts with `Effort: <level>` | 5120 | 4096 | 0.6 / 0.95 / 20 / 0 / 0 |

`low`–`max` train on reasoning lengths inside the target band (validation allows 0.65×–1.2× of it, clipped by the cap). `auto` must open its reasoning with a line `Effort: minimal|low|medium|high|xhigh|max` and then stay within that level's band.

## Quickstart

### 1. Validate the data locally (stdlib only)

```bash
python scripts/validate_data.py data/seed/seed_smoke.jsonl
```

Exact token counts need `transformers` + the tokenizer (run this in Colab or a machine with ML deps):

```bash
python scripts/validate_data.py data/seed/seed_smoke.jsonl --tokenizer Qwen/Qwen3.5-2B
```

The CLI exits `1` on errors. Without `--tokenizer` it uses a ±20% heuristic (`max(words × 1.35, chars / 3.8)`).

### 2. Rebuild the seed file (after editing `scripts/seed_src/`)

```bash
python scripts/build_seed.py           # writes data/seed/seed_smoke.jsonl after validating
python scripts/build_seed.py --check   # validate only
```

### 3. Train on a free Colab T4

1. Open `notebooks/autron6_oxygen_t4.ipynb` in Colab (upload it, or open from GitHub).
2. **Runtime → Change runtime type → T4 GPU.**
3. **Runtime → Run all.** Nothing to upload: the configuration cell clones `https://github.com/Adamtech2024/autron-oxygen.git` into `/content/autron-oxygen` (an existing `/content/autron-oxygen` folder or an uploaded `autron-oxygen*.zip` takes precedence; `REPO_URL` is editable).
4. The first cell checks the GPU; the install cell takes ~3–5 minutes; a stdlib-only validator cell then checks the JSONL before the model is loaded.

Key knobs (configuration cell):

| Knob | Default | Notes |
| --- | --- | --- |
| `MODEL_NAME` | `unsloth/Qwen3.5-2B` | 16-bit mirror of `Qwen/Qwen3.5-2B` |
| `MAX_SEQ_LEN` | `8192` | drop to `4096` / `2048` if you hit OOM |
| `FINETUNE_VISION` | `False` | text-only first run |
| `PER_DEVICE_BATCH` / `GRAD_ACCUM` | `1` / `8` | effective batch 8 |
| `NUM_EPOCHS` / `LEARNING_RATE` | `3` / `1e-4` | cosine schedule, 3% warmup |
| `LORA_R` / `LORA_ALPHA` | `32` / `64` | `all-linear`, dropout 0 |
| `TIME_BUDGET_MIN` | `0` | e.g. `180` to stop + save before the session limit |
| `TRAIN_GLOB` | `data/seed/*.jsonl` | switch to `data/train/*.jsonl` for the full set |
| `USE_DRIVE` | `True` | checkpoints + LoRA in `MyDrive/autron6_oxygen/` |
| `PUSH_TO_HUB` / `HF_REPO_ID` | `False` / placeholder | needs an `HF_TOKEN` Colab secret |
| `EXPORT_GGUF` | `False` | `q4_k_m` export after training |

Training auto-resumes from the newest `checkpoint-*` in the Drive output folder. A smoke-generation cell at the end runs one prompt through all 7 modes.

## Data format (JSONL)

One JSON object per line; see [`data/schema.json`](data/schema.json) for the full schema and `data/seed/seed_smoke.jsonl` for real examples.

```json
{
  "id": "low-switch-accessible-0001",
  "mode": "low",
  "task": "component_build",
  "stack": "react-tailwind-shadcn",
  "language": "en",
  "system": "Optional extra instructions appended after the base + mode prompt.",
  "messages": [
    {"role": "user", "content": "..."},
    {"role": "assistant", "content": "..."}
  ],
  "reasoning": "Hidden reasoning, matching the mode's target band. Omitted for minimal.",
  "meta": {
    "source": "synthetic:seed-v1-handwritten",
    "license": "Apache-2.0",
    "split": "train"
  }
}
```

Rules enforced by `scripts/validate_data.py`:

- `mode` ∈ `minimal | low | medium | high | xhigh | max | auto`; `task` ∈ `component_build | layout_plan | design_critique | code_review | refactor | a11y_audit | responsive_debug | design_tokens | explain`; `stack` ∈ `react-tailwind-shadcn | nextjs-tailwind | vue-nuxt-tailwind | html-css-js | mixed`.
- `messages` alternates `user` / `assistant`, starts with `user` and ends with `assistant`. Assistant content must not contain think tags — reasoning lives only in the top-level `reasoning` field. Earlier assistant turns never carry reasoning (the Qwen3.5 template ignores it there).
- `reasoning` must be absent/empty for `minimal`, non-empty for every other mode, and start with `Effort: <level>` for `auto`.
- Total estimated tokens ≤ 8192 (warn above 7600); final answers over the mode's `final_answer_budget` produce a warning.
- `meta.source`, `meta.license`, `meta.split` are required.

**Rendering:** `autron_data.render_training_text` injects `base_system_prompt + mode.system_directive + optional system`, passes the final assistant reasoning via `reasoning_content`, and calls the tokenizer's chat template with `enable_thinking` set from the mode. `minimal` therefore renders an empty reasoning block (exactly the format the generation prompt uses when thinking is off). Examples longer than `max_seq_len` are skipped at dataset build time, never truncated.

## Inference (planned, once an adapter or GGUF exists)

GGUF exports are meant for **llama.cpp** (`llama-server`), not Ollama (Qwen3.5 GGUFs are not supported there at the time of writing). llama.cpp exposes `--reasoning-budget`, `--reasoning-budget-message`, `--reasoning-format`, `--reasoning` and `--chat-template-kwargs`, which map onto the modes:

| Mode | Chat template kwargs | `--reasoning-budget` |
| --- | --- | --- |
| `minimal` | `{"enable_thinking": false}` | not needed (thinking is off) |
| `low` | `{"enable_thinking": true}` | `256` |
| `medium` | `{"enable_thinking": true}` | `1024` |
| `high` | `{"enable_thinking": true}` | `2048` |
| `xhigh` | `{"enable_thinking": true}` | `3584` |
| `max` | `{"enable_thinking": true}` | `5120` |
| `auto` | `{"enable_thinking": true}` | `5120` (the model states its chosen effort on the first reasoning line) |

```bash
llama-server -m autron6-oxygen-q4_k_m.gguf --port 8080 \
  --chat-template-kwargs '{"enable_thinking": true}' --reasoning-budget 1024
```

The same system prompt (`base_system_prompt + mode.system_directive`) must be sent by the client for every request — `autron_data.build_system_for_mode(mode, cfg)` builds it. Flags and exact behaviour vary by llama.cpp build; check `llama-server --help` for the version you install, and expect a wrapper script (next deliverable) to own this mapping.

**Why 16-bit LoRA instead of 4-bit QLoRA:** Unsloth advises against 4-bit QLoRA for Qwen3.5; the notebook loads the base model with `load_in_4bit=False` and trains in fp16 on the T4.

## Roadmap

- [x] Colab T4 notebook + JSONL schema + config + validator + 14-example seed set
- [ ] Synthetic data generator from permissive-license frontend docs (target: a few thousand validated examples, ≥75% reasoning-bearing, balanced across stacks/tasks/modes)
- [ ] Inference wrapper and `llama-server` launch script implementing the 7-mode table above
- [ ] Eval harness: per-mode adherence (think length inside band, `Effort:` line for `auto`, answer completeness, a11y/contrast checks)
- [ ] Full T4 training run, GGUF `q4_k_m` export, GitHub + Hugging Face release (Apache-2.0)

## License and attribution

Apache-2.0 (see `LICENSE`). Base model © Alibaba Cloud (Apache-2.0). The notebook's training/export recipe is adapted from Unsloth's official Qwen3.5-2B notebook (LGPL-3.0) — see `NOTICE`.
