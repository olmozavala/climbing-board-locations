"""Aggregate all GeoJSON files in ../data and plot their point locations.

Usage:
  uv run python lj_d/plot_points.py            # basic scatter
  uv run python lj_d/plot_points.py --show-names  # annotate with gym name
  uv run python lj_d/plot_points.py --save world_gyms.png

The script expects each GeoJSON file to be a FeatureCollection with Point features.
"""
from __future__ import annotations

import json
from pathlib import Path
import argparse
from typing import Iterable, List, Tuple

import matplotlib.pyplot as plt

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def iter_geojson_points(paths: Iterable[Path]):
    for p in paths:
        try:
            with p.open("r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception as e:  # noqa: BLE001
            print(f"Skipping {p.name}: failed to read ({e})")
            continue
        if data.get("type") != "FeatureCollection":
            print(f"Skipping {p.name}: not a FeatureCollection")
            continue
        for feat in data.get("features", []):
            if not isinstance(feat, dict):
                continue
            if feat.get("geometry", {}).get("type") != "Point":
                continue
            coords = feat.get("geometry", {}).get("coordinates")
            if not (isinstance(coords, list) and len(coords) == 2):
                continue
            lon, lat = coords
            props = feat.get("properties", {}) or {}
            name = props.get("name") or props.get("username") or "?"
            yield lat, lon, name, p.name


def collect_points() -> List[Tuple[float, float, str, str]]:
    files = sorted(DATA_DIR.glob("*.geojson"))
    return list(iter_geojson_points(files))


def plot(points, show_names: bool = False):
    if not points:
        print("No points found.")
        return
    lats = [pt[0] for pt in points]
    lons = [pt[1] for pt in points]

    plt.figure(figsize=(10, 5))
    plt.scatter(lons, lats, s=10, alpha=0.6)
    plt.title("Climbing Board Locations")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.grid(True, linestyle=":", linewidth=0.5)

    if show_names:
        # Light annotation; skip if too many to avoid clutter
        if len(points) <= 300:
            for lat, lon, name, _ in points:
                plt.text(lon, lat, name, fontsize=6, alpha=0.7)
        else:
            print("Too many points for annotation; skipping names.")

    plt.tight_layout()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--show-names", action="store_true", help="Annotate points with gym names (if not too many)")
    parser.add_argument("--save", type=str, help="Filename to save figure", default=None)
    args = parser.parse_args()

    points = collect_points()
    print(f"Loaded {len(points)} points from {DATA_DIR}")
    plot(points, show_names=args.show_names)

    if args.save:
        out = Path(args.save)
        plt.savefig(out, dpi=200)
        print(f"Saved figure to {out.resolve()}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
