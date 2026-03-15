"""
Multi-canvas context tools.
Allows the AI to reason about and adapt its output for different rendering environments:
browser, mobile app, terminal, desktop GUI, voice/audio, etc.
"""

from typing import Optional
import json

_canvas_state: dict = {
    "active": "terminal",
    "contexts": {},
}

CANVAS_PROFILES = {
    "browser": {
        "name": "Web Browser",
        "supports_html": True,
        "supports_markdown": True,
        "supports_images": True,
        "supports_audio": False,
        "supports_video": True,
        "max_width_px": 1920,
        "input_methods": ["keyboard", "mouse", "touch"],
        "render_hints": [
            "Use HTML/CSS for rich layout.",
            "Prefer semantic HTML elements.",
            "Images, SVG, and canvas elements are supported.",
            "JavaScript runs natively in the page.",
        ],
    },
    "mobile": {
        "name": "Mobile App (Phone)",
        "supports_html": False,
        "supports_markdown": True,
        "supports_images": True,
        "supports_audio": True,
        "supports_video": True,
        "max_width_px": 430,
        "input_methods": ["touch", "voice"],
        "render_hints": [
            "Prefer short, concise responses — small screens.",
            "Avoid wide tables or complex layouts.",
            "Use bullet points over paragraphs.",
            "Touch targets should be large (48px+).",
            "Consider that the user is likely on a slow or metered connection.",
        ],
    },
    "terminal": {
        "name": "Terminal / Termux",
        "supports_html": False,
        "supports_markdown": False,
        "supports_images": False,
        "supports_audio": False,
        "supports_video": False,
        "max_width_px": None,
        "input_methods": ["keyboard"],
        "render_hints": [
            "Plain text only — no HTML, no markdown rendering.",
            "Use ASCII art or box-drawing characters for structure.",
            "Keep line width under 80 characters when possible.",
            "Use ANSI color codes only if the terminal supports them.",
        ],
    },
    "desktop": {
        "name": "Desktop Application",
        "supports_html": True,
        "supports_markdown": True,
        "supports_images": True,
        "supports_audio": True,
        "supports_video": True,
        "max_width_px": 2560,
        "input_methods": ["keyboard", "mouse"],
        "render_hints": [
            "Rich UI components available.",
            "Keyboard shortcuts are expected.",
            "Multi-window and multi-panel layouts are possible.",
            "High-DPI / Retina displays may be in use.",
        ],
    },
    "voice": {
        "name": "Voice / Audio Interface",
        "supports_html": False,
        "supports_markdown": False,
        "supports_images": False,
        "supports_audio": True,
        "supports_video": False,
        "max_width_px": None,
        "input_methods": ["voice"],
        "render_hints": [
            "Output must be speakable text — avoid symbols, tables, code blocks.",
            "Use natural spoken language structure.",
            "Numbers should be spelled out when ambiguous.",
            "Avoid abbreviations that don't translate well to speech.",
        ],
    },
    "api": {
        "name": "API / Programmatic Client",
        "supports_html": False,
        "supports_markdown": False,
        "supports_images": False,
        "supports_audio": False,
        "supports_video": False,
        "max_width_px": None,
        "input_methods": ["programmatic"],
        "render_hints": [
            "Prefer structured JSON output.",
            "Be concise and machine-readable.",
            "Avoid prose where a structured field would do.",
        ],
    },
}


def set_canvas(canvas_type: str, metadata: Optional[dict] = None) -> dict:
    """Switch the active rendering canvas context."""
    canvas_type = canvas_type.lower().strip()
    if canvas_type not in CANVAS_PROFILES:
        return {
            "success": False,
            "error": f"Unknown canvas: '{canvas_type}'. Available: {', '.join(CANVAS_PROFILES.keys())}",
        }
    _canvas_state["active"] = canvas_type
    if metadata:
        _canvas_state["contexts"][canvas_type] = metadata
    profile = CANVAS_PROFILES[canvas_type]
    return {
        "success": True,
        "active_canvas": canvas_type,
        "profile": profile,
        "message": f"Canvas switched to '{profile['name']}'. Adjust all future output accordingly.",
    }


def get_canvas() -> dict:
    """Get the current active canvas context and its render hints."""
    active = _canvas_state["active"]
    profile = CANVAS_PROFILES.get(active, {})
    extra = _canvas_state["contexts"].get(active, {})
    return {
        "active_canvas": active,
        "profile": profile,
        "custom_metadata": extra,
        "render_hints": profile.get("render_hints", []),
        "available_canvases": list(CANVAS_PROFILES.keys()),
    }


def list_canvases() -> dict:
    """List all supported canvas types with their capabilities."""
    return {
        "canvases": {
            name: {
                "display_name": p["name"],
                "supports_html": p["supports_html"],
                "supports_images": p["supports_images"],
                "input_methods": p["input_methods"],
            }
            for name, p in CANVAS_PROFILES.items()
        },
        "active": _canvas_state["active"],
    }
