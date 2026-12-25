#!/usr/bin/env python3
"""AuTron 6 Oxygen data utilities: load, validate and render training examples.

Shared by scripts/validate_data.py (local, stdlib-only) and
notebooks/autron6_oxygen_t4.ipynb (Colab, with the real Qwen tokenizer).

Stdlib only at import time so local validation works without ML deps.
"""

from __future__ import annotations

import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

MODE_NAMES = ["minimal", "low", "medium", "high", "xhigh", "max", "auto"]
EFFORT_LEVELS = ["minimal", "low", "medium", "high", "xhigh", "max"]
TASKS = [
    "component_build",
    "layout_plan",
    "design_critique",
    "code_review",
    "refactor",
    "a11y_audit",
    "responsive_debug",
    "design_tokens",
    "explain",
]
STACKS = ["react-tailwind-shadcn", "nextjs-tailwind", "vue-nuxt-tailwind", "html-css-js", "mixed"]
SPLITS = ["train", "val", "test"]

TOP_LEVEL_KEYS = {"id", "mode", "task", "stack", "language", "system", "messages", "reasoning", "meta"}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{2,79}$")
AUTO_RE = re.compile(r"^Effort:\s*(minimal|low|medium|high|xhigh|max)\b")
THINK_TAG_RE = re.compile(r"</?think>")

DEFAULT_MODES_PATH = Path(__file__).resolve().parents[1] / "configs" / "thinking_modes.json"


# --------------------------------------------------------------------------- #
# Loading
# --------------------------------------------------------------------------- #
def load_modes(path: str | Path = DEFAULT_MODES_PATH) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    missing = [m for m in MODE_NAMES if m not in cfg.get("modes", {})]
    if missing:
        raise ValueError(f"{path}: missing modes {missing}")
    return cfg


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    with open(path, "r", encoding="utf-8") as f:
        for lineno, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}:{lineno}: invalid JSON: {exc}") from exc
    return rows


# --------------------------------------------------------------------------- #
# Token estimation
# --------------------------------------------------------------------------- #
def estimate_tokens(text: str | None) -> int:
    """Dependency-free token estimate (within roughly +/-20% for English + code).

    Tokenizers split prose at ~1.3 tokens/word and code at ~1 token per 3-3.5
    characters, so we take the larger of the two proxies. Always prefer
    count_tokens(..., tokenizer=real_tokenizer) when one is available.
    """
    if not text:
        return 0
    words = len(text.split())
    return int(math.ceil(max(words * 1.35, len(text) / 3.8)))


def count_tokens(text: str | None, tokenizer: Any = None) -> int:
    if not text:
        return 0
    if tokenizer is not None:
        try:
            enc = tokenizer(text, add_special_tokens=False)
            return len(enc["input_ids"])
        except Exception:  # noqa: BLE001 - fall back to encode() or heuristic
            try:
                return len(tokenizer.encode(text, add_special_tokens=False))
            except Exception:  # noqa: BLE001
                pass
    return estimate_tokens(text)


# --------------------------------------------------------------------------- #
# Content helpers
# --------------------------------------------------------------------------- #
def content_text(content: Any) -> str:
    """Plain text of a message content (string or list of parts)."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "\n".join(p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text")
    return ""


def has_image(example: dict[str, Any]) -> bool:
    for m in example.get("messages", []):
        if isinstance(m.get("content"), list) and any(
            isinstance(p, dict) and p.get("type") == "image_url" for p in m["content"]
        ):
            return True
    return False


def _fmt_range(lo: float, hi: float) -> str:
    return f"{int(round(lo))}..{int(round(hi))}"


# --------------------------------------------------------------------------- #
# Validation
# --------------------------------------------------------------------------- #
@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    rows: list[dict[str, Any]] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors

    def summary(self) -> str:
        lines: list[str] = []
        n = len(self.rows)
        if n:
            splits: dict[str, int] = {}
            stacks: dict[str, int] = {}
            for r in self.rows:
                splits[r["split"]] = splits.get(r["split"], 0) + 1
                stacks[r["stack"]] = stacks.get(r["stack"], 0) + 1
            lines.append(f"Examples: {n} | splits: {splits} | stacks: {stacks}")
            est = any(r["estimated"] for r in self.rows)
            lines.append(
                "Token counts: "
                + ("heuristic estimate (use --tokenizer for exact counts)" if est else "exact (tokenizer)")
            )
            header = f"{'mode':8} {'n':>3} {'think min..max':>16} {'think band':>14} {'total max':>10} {'avg think':>9}"
            lines.append(header)
            for mode in MODE_NAMES:
                rs = [r for r in self.rows if r["mode"] == mode]
                if not rs:
                    continue
                thinks = [r["think_tokens"] for r in rs]
                totals = [r["total_tokens"] for r in rs]
                bands = sorted({r["band"] for r in rs if r["band"]})
                lines.append(
                    f"{mode:8} {len(rs):>3} {min(thinks):>7}..{max(thinks):<8} "
                    f"{','.join(bands) or '-':>14} {max(totals):>10} {sum(thinks) // len(thinks):>9}"
                )
        lines.append(f"Errors: {len(self.errors)} | Warnings: {len(self.warnings)}")
        for msg in self.warnings:
            lines.append(f"  WARN  {msg}")
        for msg in self.errors:
            lines.append(f"  ERROR {msg}")
        return "\n".join(lines)


def _band_for(mode_cfg: dict[str, Any], vcfg: dict[str, Any]) -> tuple[float, float]:
    tmin, tmax = mode_cfg["target_think_tokens"]
    lo = tmin * vcfg["target_band_min"]
    hi = tmax * vcfg["target_band_max"]
    cap = mode_cfg["max_think_tokens"]
    if cap and cap > 0:
        hi = min(hi, cap)
    return lo, hi


def _content_parts_ok(content: Any) -> str | None:
    """Return an error string for invalid user content, else None."""
    if isinstance(content, str):
        return None if content.strip() else "user content is empty"
    if not isinstance(content, list) or not content:
        return "user content must be a non-empty string or a non-empty list of parts"
    for i, part in enumerate(content):
        if not isinstance(part, dict):
            return f"content[{i}] must be an object"
        ptype = part.get("type")
        if ptype == "text":
            if not isinstance(part.get("text"), str) or not part["text"].strip():
                return f"content[{i}] text part needs non-empty 'text'"
        elif ptype == "image_url":
            url = (part.get("image_url") or {}).get("url") if isinstance(part.get("image_url"), dict) else None
            if not (isinstance(url, str) and url.startswith(("http://", "https://", "hf://", "file://"))):
                return f"content[{i}] image_url.url must be an http(s)://, hf:// or file:// URL"
        else:
            return f"content[{i}] has unsupported type {ptype!r}"
    return None


def validate_example(
    example: Any,
    cfg: dict[str, Any],
    tokenizer: Any = None,
    seen_ids: set[str] | None = None,
    strict_bands: bool = True,
) -> tuple[list[str], list[str], dict[str, Any] | None]:
    """Validate one example. Returns (errors, warnings, stats_row).

    strict_bands=False downgrades think-token band violations to warnings,
    which is useful in Colab where the real tokenizer's counts can differ
    slightly from the bands tuned against the offline estimate.
    """
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(example, dict):
        return ["example is not a JSON object"], [], None

    ex_id = example.get("id") if isinstance(example.get("id"), str) else "?"
    prefix = f"id={ex_id}"
    modes = cfg["modes"]
    vcfg = cfg["validation"]

    extra = set(example) - TOP_LEVEL_KEYS
    if extra:
        errors.append(f"{prefix}: unknown top-level keys {sorted(extra)}")

    # --- id -----------------------------------------------------------------
    if not isinstance(ex_id, str) or not ID_RE.match(ex_id):
        errors.append(f"{prefix}: id must match {ID_RE.pattern}")
    elif seen_ids is not None:
        if ex_id in seen_ids:
            errors.append(f"{prefix}: duplicate id")
        seen_ids.add(ex_id)

    # --- mode / task / stack / language --------------------------------------
    mode = example.get("mode")
    if mode not in modes:
        errors.append(f"{prefix}: mode {mode!r} not in {MODE_NAMES}")
        return errors, warnings, None
    mode_cfg = modes[mode]
    task = example.get("task")
    if task not in TASKS:
        errors.append(f"{prefix} [mode={mode}]: task {task!r} not in {TASKS}")
    stack = example.get("stack")
    if stack not in STACKS:
        errors.append(f"{prefix} [mode={mode}]: stack {stack!r} not in {STACKS}")
    language = example.get("language", "en")
    if not isinstance(language, str) or not language:
        errors.append(f"{prefix} [mode={mode}]: language must be a non-empty string")

    extra_system = example.get("system")
    if extra_system is not None and (not isinstance(extra_system, str) or not extra_system.strip()):
        errors.append(f"{prefix} [mode={mode}]: system must be a non-empty string when present")

    # --- meta ----------------------------------------------------------------
    meta = example.get("meta")
    split = "?"
    if not isinstance(meta, dict):
        errors.append(f"{prefix} [mode={mode}]: meta must be an object")
    else:
        for key in ("source", "license", "split"):
            if not isinstance(meta.get(key), str) or not meta.get(key):
                errors.append(f"{prefix} [mode={mode}]: meta.{key} is required")
        split = meta.get("split", "?")
        if split not in SPLITS:
            errors.append(f"{prefix} [mode={mode}]: meta.split {split!r} not in {SPLITS}")

    # --- messages --------------------------------------------------------------
    messages = example.get("messages")
    user_tokens = 0
    answer_tokens = 0
    n_assistant = 0
    if not isinstance(messages, list) or len(messages) < 2:
        errors.append(f"{prefix} [mode={mode}]: messages must be a list with at least 2 turns")
        messages = []
    else:
        for i, m in enumerate(messages):
            want = "user" if i % 2 == 0 else "assistant"
            if not isinstance(m, dict):
                errors.append(f"{prefix} [mode={mode}]: messages[{i}] must be an object")
                continue
            if m.get("role") != want:
                errors.append(
                    f"{prefix} [mode={mode}]: messages[{i}].role must be {want!r} "
                    "(turns alternate user/assistant and start with user)"
                )
            extra_keys = set(m) - {"role", "content"}
            if extra_keys:
                errors.append(f"{prefix} [mode={mode}]: messages[{i}] has unknown keys {sorted(extra_keys)}")
            content = m.get("content")
            if want == "user":
                err = _content_parts_ok(content)
                if err:
                    errors.append(f"{prefix} [mode={mode}]: messages[{i}]: {err}")
                user_tokens += count_tokens(content_text(content), tokenizer)
            else:
                n_assistant += 1
                if not isinstance(content, str) or not content.strip():
                    errors.append(f"{prefix} [mode={mode}]: messages[{i}].content must be a non-empty string")
                elif THINK_TAG_RE.search(content):
                    errors.append(
                        f"{prefix} [mode={mode}]: messages[{i}] contains <think> tags; "
                        "put hidden reasoning in the top-level `reasoning` field"
                    )
                answer_tokens = count_tokens(content, tokenizer) if isinstance(content, str) else 0
        if messages and messages[-1].get("role") != "assistant":
            errors.append(f"{prefix} [mode={mode}]: messages must end with an assistant turn")

    # --- reasoning + mode budgets ------------------------------------------------
    reasoning = example.get("reasoning")
    think_tokens = 0
    effort = None
    band_str = ""
    estimated = tokenizer is None
    cfg_modes = cfg["modes"]

    if mode == "minimal":
        if isinstance(reasoning, str) and reasoning.strip():
            errors.append(
                f"{prefix} [mode=minimal]: reasoning must be absent/null because minimal disables thinking"
            )
            think_tokens = count_tokens(reasoning, tokenizer)
        elif reasoning not in (None, ""):
            errors.append(f"{prefix} [mode=minimal]: reasoning must be absent/null")
    else:
        if not isinstance(reasoning, str) or not reasoning.strip():
            errors.append(f"{prefix} [mode={mode}]: non-empty reasoning is required")
        else:
            think_tokens = count_tokens(reasoning, tokenizer)
            if mode == "auto":
                first_line = next((ln.strip() for ln in reasoning.splitlines() if ln.strip()), "")
                m = AUTO_RE.match(first_line)
                if not m:
                    errors.append(
                        f"{prefix} [mode=auto]: reasoning must start with 'Effort: <level>' "
                        f"(one of {EFFORT_LEVELS}); got {first_line[:60]!r}"
                    )
                else:
                    effort = m.group(1)
                    if effort == "minimal":
                        lo, hi = vcfg["auto_minimal_target"]
                        lo, hi = lo * vcfg["target_band_min"], hi * vcfg["target_band_max"]
                    else:
                        lo, hi = _band_for(cfg_modes[effort], vcfg)
                    band_str = f"{effort}:{_fmt_range(lo, hi)}"
                    sink = errors if strict_bands else warnings
                    if think_tokens < lo:
                        sink.append(
                            f"{prefix} [mode=auto effort={effort}]: reasoning ~{think_tokens} tokens "
                            f"is below the expected band {_fmt_range(lo, hi)}"
                        )
                    if think_tokens > hi:
                        sink.append(
                            f"{prefix} [mode=auto effort={effort}]: reasoning ~{think_tokens} tokens "
                            f"is above the allowed band {_fmt_range(lo, hi)}"
                        )
            else:
                lo, hi = _band_for(mode_cfg, vcfg)
                band_str = _fmt_range(lo, hi)
                sink = errors if strict_bands else warnings
                if think_tokens < lo:
                    sink.append(
                        f"{prefix} [mode={mode}]: reasoning ~{think_tokens} tokens is below the "
                        f"expected band {band_str} (target {mode_cfg['target_think_tokens']})"
                    )
                if think_tokens > hi:
                    sink.append(
                        f"{prefix} [mode={mode}]: reasoning ~{think_tokens} tokens is above the "
                        f"allowed band {band_str} (cap {mode_cfg['max_think_tokens']})"
                    )

    # --- total length ------------------------------------------------------------
    system_text = build_system_for_mode(mode, cfg, extra_system=extra_system if isinstance(extra_system, str) else None)
    system_tokens = count_tokens(system_text, tokenizer)
    overhead = 16 + 6 * max(0, len(messages) - 1)  # chat markers
    total_tokens = system_tokens + user_tokens + think_tokens + answer_tokens + overhead
    max_ex = vcfg.get("max_example_tokens", cfg["training"]["max_seq_length"])
    warn_ex = vcfg.get("warn_example_tokens", int(max_ex * 0.93))
    if total_tokens > max_ex:
        errors.append(f"{prefix} [mode={mode}]: total ~{total_tokens} tokens exceeds max {max_ex}")
    elif total_tokens > warn_ex:
        warnings.append(f"{prefix} [mode={mode}]: total ~{total_tokens} tokens is close to the {max_ex} limit")

    if answer_tokens > mode_cfg["final_answer_budget"]:
        warnings.append(
            f"{prefix} [mode={mode}]: final answer ~{answer_tokens} tokens exceeds "
            f"final_answer_budget {mode_cfg['final_answer_budget']}"
        )

    row = {
        "id": ex_id,
        "mode": mode,
        "task": task,
        "stack": stack,
        "split": split,
        "effort": effort,
        "think_tokens": think_tokens,
        "answer_tokens": answer_tokens,
        "system_tokens": system_tokens,
        "prompt_tokens": system_tokens + user_tokens + overhead,
        "total_tokens": total_tokens,
        "band": band_str,
        "estimated": estimated,
        "has_image": has_image(example),
    }
    return errors, warnings, row


def validate_examples(
    examples: Iterable[Any],
    cfg: dict[str, Any],
    tokenizer: Any = None,
    strict_bands: bool = True,
) -> Report:
    report = Report()
    seen: set[str] = set()
    for i, ex in enumerate(examples):
        errs, warns, row = validate_example(
            ex, cfg, tokenizer=tokenizer, seen_ids=seen, strict_bands=strict_bands
        )
        ex_id = ex.get("id", "?") if isinstance(ex, dict) else "?"
        report.errors.extend(f"example #{i + 1}: {e}" if not e.startswith("id=") else f"example #{i + 1} {e}" for e in errs)
        report.warnings.extend(f"example #{i + 1} {w}" if w.startswith("id=") else f"example #{i + 1}: {w}" for w in warns)
        if row is not None:
            report.rows.append(row)
    # Dataset-level hints
    modes_seen = {r["mode"] for r in report.rows}
    if report.rows and len(modes_seen) < len(MODE_NAMES):
        missing_modes = [m for m in MODE_NAMES if m not in modes_seen]
        report.warnings.append(f"dataset does not cover modes {missing_modes}")
    return report


# --------------------------------------------------------------------------- #
# Prompt building / rendering
# --------------------------------------------------------------------------- #
def build_system_for_mode(mode: str, cfg: dict[str, Any], extra_system: str | None = None) -> str:
    parts = [cfg["base_system_prompt"].strip(), cfg["modes"][mode]["system_directive"].strip()]
    if extra_system and extra_system.strip():
        parts.append(extra_system.strip())
    return "\n\n".join(parts)


def build_system(example: dict[str, Any], cfg: dict[str, Any]) -> str:
    return build_system_for_mode(example["mode"], cfg, example.get("system"))


def to_qwen_messages(example: dict[str, Any], cfg: dict[str, Any]) -> list[dict[str, Any]]:
    """Training messages for the Qwen3.5 chat template.

    The system prompt is injected (base + mode directive + optional extra), and
    the final assistant turn carries `reasoning_content` so the official
    template renders `<think>\\n{reasoning}\\n</think>\\n\\n{content}`.
    Earlier assistant turns never carry reasoning.
    """
    msgs: list[dict[str, Any]] = [{"role": "system", "content": build_system(example, cfg)}]
    for m in example["messages"]:
        msgs.append({"role": m["role"], "content": m["content"]})
    reasoning = example.get("reasoning")
    if isinstance(reasoning, str) and reasoning.strip():
        last = msgs[-1]
        msgs[-1] = {"role": "assistant", "content": last["content"], "reasoning_content": reasoning.strip()}
    return msgs


def apply_template(
    messages: list[dict[str, Any]],
    tokenizer: Any,
    *,
    enable_thinking: bool,
    add_generation_prompt: bool,
) -> str:
    return tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=add_generation_prompt,
        enable_thinking=enable_thinking,
    )


def render_training_text(example: dict[str, Any], cfg: dict[str, Any], tokenizer: Any) -> str:
    """Full training string for one example (tokenize with add_special_tokens=False)."""
    mode_cfg = cfg["modes"][example["mode"]]
    return apply_template(
        to_qwen_messages(example, cfg),
        tokenizer,
        enable_thinking=bool(mode_cfg["enable_thinking"]),
        add_generation_prompt=False,
    )


def build_generation_messages(
    mode: str,
    user_content: Any,
    cfg: dict[str, Any],
    extra_system: str | None = None,
    history: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    """Messages for inference. `history` must already exclude the system prompt."""
    msgs: list[dict[str, Any]] = [{"role": "system", "content": build_system_for_mode(mode, cfg, extra_system)}]
    if history:
        msgs.extend(history)
    msgs.append({"role": "user", "content": user_content})
    return msgs


def render_generation_prompt(
    mode: str,
    user_content: Any,
    cfg: dict[str, Any],
    tokenizer: Any,
    extra_system: str | None = None,
    history: list[dict[str, Any]] | None = None,
) -> str:
    msgs = build_generation_messages(mode, user_content, cfg, extra_system=extra_system, history=history)
    return apply_template(
        msgs,
        tokenizer,
        enable_thinking=bool(cfg["modes"][mode]["enable_thinking"]),
        add_generation_prompt=True,
    )


def parse_generated_text(text: str) -> tuple[str, str]:
    """Split generated text into (reasoning, answer)."""
    if "</think>" in text:
        think, rest = text.split("</think>", 1)
        think = think.replace("<think>", "", 1).strip()
        return think, rest.strip()
    return "", text.strip()


# --------------------------------------------------------------------------- #
# Dataset helpers (need the `datasets` package only when called)
# --------------------------------------------------------------------------- #
def to_text_dataset(
    examples: list[dict[str, Any]],
    cfg: dict[str, Any],
    tokenizer: Any,
    max_seq_len: int | None = None,
    text_only: bool = True,
):
    """Render examples to a Hugging Face Dataset with a single `text` column.

    Returns (dataset, skipped) where skipped lists (id, n_tokens_or_reason).
    Requires `datasets`; imported lazily so validation stays stdlib-only.
    """
    from datasets import Dataset  # lazy import

    max_seq_len = max_seq_len or cfg["training"]["max_seq_length"]
    rows: list[dict[str, str]] = []
    skipped: list[tuple[str, str]] = []
    for ex in examples:
        if text_only and has_image(ex):
            skipped.append((ex.get("id", "?"), "vision example skipped in text-only run"))
            continue
        text = render_training_text(ex, cfg, tokenizer)
        n = len(tokenizer(text, add_special_tokens=False)["input_ids"])
        if n > max_seq_len:
            skipped.append((ex.get("id", "?"), f"{n} tokens > max_seq_len {max_seq_len}"))
            continue
        rows.append({"text": text})
    return Dataset.from_list(rows), skipped
