#!/usr/bin/env python3
"""
Hybrid Dual-Engine TTS Synthesizer for socratic-k12-tutor.

Priority:
  1. `edge-tts` (free Microsoft neural Chinese teacher voices) -> Base64 MP3 data URI embedded in HTML.
  2. Automatic graceful fallback to frontend browser Web Speech API + synchronized subtitles
     when `edge-tts` is unavailable, offline, or `--tts web|none` is selected.
"""

from __future__ import annotations

import asyncio
import base64
import hashlib
import re
from pathlib import Path
from typing import Any, Dict, Optional, Tuple


GRADE_VOICE_MAP = {
    "primary_low": "zh-CN-XiaoyiNeural",   # Bright, gentle, engaging for grades 1-2
    "primary_mid": "zh-CN-XiaoyiNeural",   # Warm & lively for grades 3-4
    "primary_high": "zh-CN-XiaoxiaoNeural",
    "middle_7": "zh-CN-XiaoxiaoNeural",
    "middle_8": "zh-CN-XiaoxiaoNeural",
    "middle_9": "zh-CN-XiaoxiaoNeural",
    "high_10": "zh-CN-XiaoxiaoNeural",
    "high_11_12": "zh-CN-YunxiNeural",     # Calm, articulate mentor voice for senior high
    "college_comp": "zh-CN-YunxiNeural",
}


def recommend_voice(grade_code: str, preferred: Optional[str] = None) -> str:
    """Return a suitable Chinese neural voice for the student's grade level."""
    if preferred and preferred.strip():
        return preferred.strip()
    return GRADE_VOICE_MAP.get(grade_code or "", "zh-CN-XiaoxiaoNeural")


def clean_narration_text(text: str) -> str:
    """Sanitize narration text so stray LaTeX or markdown symbols read naturally aloud."""
    if not text:
        return ""
    s = str(text)
    s = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\2 分之 \1", s)
    s = re.sub(r"\\sqrt\{([^{}]+)\}", r"根号下 \1", s)
    replacements = {
        "\\triangle": "三角形",
        "\\angle": "角",
        "\\perp": "垂直于",
        "\\parallel": "平行于",
        "\\rightleftharpoons": "可逆反应生成",
        "\\Rightarrow": "推出",
        "\\rightarrow": "推到",
        "\\times": "乘以",
        "\\div": "除以",
        "\\cdot": "乘",
        "\\le": "小于等于",
        "\\ge": "大于等于",
        "\\ne": "不等于",
        "\\pi": "派",
        "\\theta": "西塔",
        "\\Omega": "欧姆",
        "$": "",
        "**": "",
        "`": "",
    }
    for k, v in replacements.items():
        s = s.replace(k, v)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def is_edge_tts_available() -> bool:
    """Check whether edge-tts is importable in the current Python environment."""
    try:
        import edge_tts  # noqa: F401
        return True
    except ImportError:
        return False


async def _synthesize_edge_mp3(text: str, voice: str, rate: str = "+0%") -> bytes:
    import edge_tts

    communicate = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    chunks = bytearray()
    async for chunk in communicate.stream():
        if chunk.get("type") == "audio":
            chunks.extend(chunk["data"])
    return bytes(chunks)


def synthesize_text_to_data_uri(
    text: str,
    voice: str = "zh-CN-XiaoxiaoNeural",
    rate: str = "+0%",
    mode: str = "auto",
    cache_dir: Optional[Path] = None,
) -> Tuple[Optional[str], str]:
    """
    Synthesize text into a `data:audio/mpeg;base64,...` URI when possible.

    Returns:
        (data_uri_or_none, engine_used) where engine_used is one of:
        - "edge-tts" (newly synthesized)
        - "edge-tts-cache" (loaded from cache)
        - "web-fallback" (frontend Web Speech API + synced subtitles)
    """
    cleaned = clean_narration_text(text)
    if not cleaned or mode in ("web", "none"):
        return None, "web-fallback"

    if not is_edge_tts_available():
        return None, "web-fallback"

    cache_key = hashlib.sha256(f"{voice}|{rate}|{cleaned}".encode("utf-8")).hexdigest()[:24]
    cache_file = (cache_dir / f"{cache_key}.mp3") if cache_dir else None

    if cache_file and cache_file.exists():
        raw = cache_file.read_bytes()
        if raw:
            b64 = base64.b64encode(raw).decode("ascii")
            return f"data:audio/mpeg;base64,{b64}", "edge-tts-cache"

    try:
        raw = asyncio.run(_synthesize_edge_mp3(cleaned, voice=voice, rate=rate))
        if not raw:
            return None, "web-fallback"
        if cache_file:
            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_bytes(raw)
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:audio/mpeg;base64,{b64}", "edge-tts"
    except Exception:
        # Offline or service timeout -> cleanly fall back to browser Web Speech API
        return None, "web-fallback"


def enrich_lesson_with_tts(
    lesson: Dict[str, Any],
    mode: str = "auto",
    voice_override: Optional[str] = None,
    cache_dir: Optional[Path] = None,
) -> Dict[str, Any]:
    """
    Enrich all steps, methods, and concept nodes in `lesson` with embedded audio data URIs
    if edge-tts is available and enabled. Returns a summary dict of synthesis results.
    """
    grade_code = (lesson.get("grade") or {}).get("code", "")
    voice_cfg = lesson.get("voice") or {}
    voice = recommend_voice(grade_code, voice_override or voice_cfg.get("preferredVoice"))
    rate = voice_cfg.get("rate", "+0%")

    stats = {"modeRequested": mode, "voice": voice, "embeddedCount": 0, "fallbackCount": 0}

    def process_item(obj: Dict[str, Any], text_field: str = "narration") -> None:
        raw_text = obj.get(text_field) or obj.get("prompt") or obj.get("text") or obj.get("summary") or ""
        if not raw_text:
            return
        if obj.get("audioDataUri"):
            stats["embeddedCount"] += 1
            return
        uri, eng = synthesize_text_to_data_uri(raw_text, voice=voice, rate=rate, mode=mode, cache_dir=cache_dir)
        if uri:
            obj["audioDataUri"] = uri
            stats["embeddedCount"] += 1
        else:
            stats["fallbackCount"] += 1

    for step in lesson.get("steps") or []:
        process_item(step, "narration")
    for method in lesson.get("methods") or []:
        process_item(method, "narration")
        for m_step in method.get("steps") or []:
            if isinstance(m_step, dict):
                process_item(m_step, "narration")

    visual_cfg = (lesson.get("visual") or {}).get("config") or {}
    for node in visual_cfg.get("nodes") or []:
        if node.get("narration"):
            process_item(node, "narration")

    return stats
