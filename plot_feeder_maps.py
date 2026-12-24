#!/usr/bin/env python3
"""Draw one feeder-swap map per Rajshahi site."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from merge_and_analyze import _add_basemap

ROOT = Path(__file__).resolve().parent
PAYLOAD = ROOT / "output" / "feeder_swaps.json"
OUT = ROOT / "output" / "plots" / "feeder"


def main() -> None:
    payload = json.loads(PAYLOAD.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    for item in payload:
        fig, ax = plt.subplots(figsize=(10.5, 8.2))
        lats = [item["lat"]]
        lons = [item["lon"]]
        for key in ("a_points", "b_points", "c_points"):
            for pt in item.get(key) or []:
                lats.append(pt["lat"])
                lons.append(pt["lon"])
        pad = 0.012
        ax.set_xlim(min(lons) - pad, max(lons) + pad)
        ax.set_ylim(min(lats) - pad, max(lats) + pad)
        _add_basemap(ax)
        palette = ["#FF2D2D", "#00E5FF", "#FFE14A"]
        for index, (key, sector_key) in enumerate(
            (("a_points", "a"), ("b_points", "b"), ("c_points", "c"))
        ):
            pts = item.get(key) or []
            if not pts:
                continue
            ax.scatter(
                [p["lon"] for p in pts],
                [p["lat"] for p in pts],
                s=18,
                c=palette[index],
                label=str(item.get(sector_key) or key),
                zorder=3,
            )
        ax.scatter([item["lon"]], [item["lat"]], s=80, c="white", edgecolors="black", zorder=4)
        ax.set_title(f"{item['site']}  {item.get('a')} and {item.get('b')}")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.legend(loc="lower right")
        fig.tight_layout()
        dest = OUT / f"{item['site']}.png"
        fig.savefig(dest, dpi=140, facecolor="white")
        plt.close(fig)
        print("wrote", dest)


if __name__ == "__main__":
    main()
