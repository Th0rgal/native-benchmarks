#!/usr/bin/env python3
"""Generate crisp, zero-JS CSS-animated SVG bouncing-ball races for GitHub READMEs."""

from __future__ import annotations

import json
from pathlib import Path


def render_svg(wl: dict, host: dict) -> str:
    rows = [r for r in wl["results"] if not r.get("scaled_from_smaller_n")]
    if not rows:
        rows = wl["results"]
    max_tp = max(r["throughput_mops"] for r in rows)
    width = 820
    row_h = 46
    top_pad = 64
    bottom_pad = 36
    height = top_pad + len(rows) * row_h + bottom_pad

    track_x = 220
    track_w = 430
    ball_r = 7
    min_x = track_x + ball_r + 2
    max_x = track_x + track_w - ball_r - 2
    base_dur = 1.6  # seconds per traversal for the fastest implementation

    styles = [
        """
        .bg { fill: #ffffff; stroke: #e2e8f0; stroke-width: 1; }
        .title { fill: #0f172a; font: 700 15px -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
        .sub { fill: #64748b; font: 400 11.5px ui-monospace, SFMono-Regular, Menlo, monospace; }
        .label { fill: #1e293b; font: 600 12.5px -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }
        .metric { fill: #0f172a; font: 600 12px ui-monospace, SFMono-Regular, Menlo, monospace; }
        .ratio { fill: #64748b; font: 500 11px ui-monospace, SFMono-Regular, Menlo, monospace; }
        .track { fill: #f1f5f9; stroke: #cbd5e1; stroke-width: 1; }
        @media (prefers-color-scheme: dark) {
          .bg { fill: #141414; stroke: #262626; }
          .title { fill: #f4f4f5; }
          .sub { fill: #8e8e93; }
          .label { fill: #e4e4e7; }
          .metric { fill: #f4f4f5; }
          .ratio { fill: #a1a1aa; }
          .track { fill: #1e1e1e; stroke: #333333; }
        }
        """
    ]

    body = []
    body.append(f'<rect class="bg" x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="12"/>')
    body.append(f'<text class="title" x="24" y="30">{wl["act"]} — {wl["title"]}</text>')
    body.append(
        f'<text class="sub" x="24" y="48">Linear speed · N={wl["n"]:,} · '
        f'{host["cpu_model"]} · A/A noise {wl["aa_spread_permille"]}‰</text>'
    )

    for idx, r in enumerate(rows):
        y = top_pad + idx * row_h
        cy = y + 20
        rel = max(0.05, r["throughput_mops"] / max(1e-9, max_tp))
        dur = round(base_dur / rel, 3)
        anim_name = f"b_{wl['id']}_{idx}"
        styles.append(
            f"@keyframes {anim_name} {{ 0% {{ transform: translateX({min_x}px); }} "
            f"100% {{ transform: translateX({max_x}px); }} }}"
            f".{anim_name} {{ animation: {anim_name} {dur}s linear infinite alternate; }}"
        )
        body.append(f'<text class="label" x="24" y="{cy + 4}">{r["label"]}</text>')
        body.append(
            f'<rect class="track" x="{track_x}" y="{cy - 10}" width="{track_w}" height="20" rx="10"/>'
        )
        body.append(
            f'<circle class="{anim_name}" cx="0" cy="{cy}" r="{ball_r}" fill="{r["color"]}"/>'
        )
        body.append(
            f'<text class="metric" x="{track_x + track_w + 18}" y="{cy + 4}">'
            f'{r["throughput_mops"]:,.1f} {wl["unit"]}</text>'
        )
        body.append(
            f'<text class="ratio" x="{width - 24}" y="{cy + 4}" text-anchor="end">'
            f'{r["relative_to_max"]:.2f}×</text>'
        )

    body.append(
        f'<text class="sub" x="24" y="{height - 12}">Click to open interactive playground: '
        f'veritylabs.dev/lean-native-benchmark</text>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{wl["title"]} benchmark race">\n'
        f'<style>{"".join(styles)}</style>\n'
        + "\n".join(body)
        + "\n</svg>\n"
    )


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "results/results.json").read_text())
    assets = root / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    for wl in data["workloads"]:
        svg = render_svg(wl, data["host"])
        out = assets / f"race-{wl['id']}.svg"
        out.write_text(svg)
        print(f"Generated {out} ({len(svg)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
