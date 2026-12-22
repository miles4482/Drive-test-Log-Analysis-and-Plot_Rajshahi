#!/usr/bin/env python3
"""Find Rajshahi idle feeder swaps, write the web payload, and draw one map per finding."""

from __future__ import annotations

import json
from pathlib import Path

import merge_and_analyze as m

ROOT = Path(__file__).resolve().parent


def map_name(item: dict) -> str:
    if item.get("kind") == "cycle":
        order = "_".join(str(name) for name in item.get("cycle") or [])
        return f"{item['site']}_{order}.png"
    return f"{item['site']}_{item.get('a')}_{item.get('b')}.png"


def _jsonable(value):
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if hasattr(value, "item"):
        try:
            return value.item()
        except Exception:
            return str(value)
    return value


def main() -> None:
    idle = m.load_merged_csv()
    swaps = m.find_feeder_swaps(idle)
    for swap in swaps:
        swap["title"] = m.feeder_title(swap)
    out = ROOT / "output" / "feeder_swaps.json"
    out.write_text(json.dumps(_jsonable(swaps), indent=2), encoding="utf-8")
    payload = m.feeder_web_payload(swaps)
    web = ROOT / "web" / "feeder_swaps.js"
    web.write_text("const FEEDER_SWAPS = " + json.dumps(_jsonable(payload)) + ";\n", encoding="utf-8")
    plot_dir = ROOT / "output" / "plots" / "feeder"
    plot_dir.mkdir(parents=True, exist_ok=True)
    for old in plot_dir.glob("*.png"):
        old.unlink()
    for swap in swaps:
        dest = plot_dir / map_name(swap)
        m.plot_feeder_swap_map(idle, swap, dest)
        print("wrote", dest.name, flush=True)
    print(f"Feeder findings {len(swaps)}", flush=True)


if __name__ == "__main__":
    main()
