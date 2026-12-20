#!/usr/bin/env python3
"""T-783: what a free model is FOR. Kinds come from the provider's own listing metadata (input and output modalities, supported
parameters, context length); the model name is only a labelled hint ("hints"), never proof. A model can have several kinds.

Kinds: chat, code_agent (real tool call passed, from model_sweep only), translation, long_context, reasoning, vision_in, image_out,
audio_out (speech or music), audio_in, embedding, moderation, other.

Only text-output chat models are ever probed or routed; every other model is registered as untested and left alone."""
import re

KINDS = ("chat", "code_agent", "translation", "long_context", "reasoning", "vision_in", "image_out",
         "audio_out", "audio_in", "embedding", "moderation", "other")
LONG_CONTEXT = 128000
NAME_HINTS = (   # (kind, regex on the lower-case model id): a hint, labelled as such
    ("translation", r"translat|nllb|madlad|opus-mt|marian|m2m100|hunyuan-mt"),
    ("embedding", r"embed|bge-|e5-|gte-|rerank"),
    ("moderation", r"guard|moderation|safety|shield"),
    ("audio_out", r"tts|speech|whisper-tts|music|audio-gen|bark|musicgen"),
    ("audio_in", r"whisper|transcri|asr|stt"),
    ("image_out", r"flux|stable-diffusion|sdxl|dall-e|imagen|image-gen|text-to-image"),
)


def _lower_list(value):
    if isinstance(value, str):
        value = [value]
    return [str(x).lower() for x in value] if isinstance(value, list) else []


def listing_meta(item):
    """The small part of one listing item worth keeping: modalities, supported parameters, context length, pricing."""
    arch = item.get("architecture") if isinstance(item.get("architecture"), dict) else {}
    inp, out = _lower_list(arch.get("input_modalities")), _lower_list(arch.get("output_modalities"))
    modality = arch.get("modality")
    if (not inp or not out) and isinstance(modality, str) and "->" in modality:   # older shape: "text+image->text"
        left, right = modality.split("->", 1)
        inp = inp or [x.strip().lower() for x in left.split("+") if x.strip()]
        out = out or [x.strip().lower() for x in right.split("+") if x.strip()]
    pricing = item.get("pricing") if isinstance(item.get("pricing"), dict) else {}
    top = item.get("top_provider") if isinstance(item.get("top_provider"), dict) else {}
    ctx = item.get("context_length") or top.get("context_length")
    try:
        ctx = int(ctx) if ctx is not None else None
    except (TypeError, ValueError):
        ctx = None
    return {"input": inp, "output": out, "params": _lower_list(item.get("supported_parameters")), "context": ctx,
            "pricing": {k: str(v) for k, v in pricing.items() if isinstance(v, (str, int, float))}}


def classify(model, meta=None):
    """-> {"kinds": [...], "hints": [...]}. meta is listing_meta() output (or None when the listing had no metadata)."""
    meta = meta or {}
    inp, out, params = meta.get("input") or [], meta.get("output") or [], meta.get("params") or []
    kinds, hints = [], []
    if out == ["text"]:
        kinds.append("chat")
    if "image" in out:
        kinds.append("image_out")
    if "audio" in out or "speech" in out or "music" in out:
        kinds.append("audio_out")
    if "embedding" in out or "embeddings" in out:
        kinds.append("embedding")
    if "image" in inp or "video" in inp:
        kinds.append("vision_in")
    if "audio" in inp:
        kinds.append("audio_in")
    if out == ["text"] and any(p in params for p in ("reasoning", "include_reasoning", "reasoning_effort")):
        kinds.append("reasoning")
    if out == ["text"] and (meta.get("context") or 0) >= LONG_CONTEXT:
        kinds.append("long_context")
    name = str(model).lower()
    for kind, pattern in NAME_HINTS:
        if re.search(pattern, name):
            hints.append(kind)
    if "translation" in hints and out == ["text"]:
        kinds.append("translation")        # a text model whose own name says translation: the hint only adds this one kind
    if "moderation" in hints and out == ["text"]:
        kinds.append("moderation")
    if not meta.get("output") and not kinds:   # no metadata at all: never guessed into a use
        kinds.append("other")
    if not kinds:
        kinds.append("other")
    return {"kinds": [k for k in KINDS if k in kinds], "hints": hints}


def is_chat(kinds):
    return "chat" in (kinds or [])


def kinds_of(record):
    """The kinds of a health record: the stored ones, plus code_agent only when the sweep's real tool call passed."""
    kinds = [k for k in (record.get("kinds") or []) if k in KINDS and k != "code_agent"]
    if record.get("tool_call_ok") is True and "chat" in kinds:
        kinds.append("code_agent")
    if not kinds:
        kinds = ["other"]
    return [k for k in KINDS if k in kinds]
