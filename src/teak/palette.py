import tomllib
from pathlib import Path

import drawsvg as draw
from coloraide import Color

from . import PALETTE_PATH, ROOT


def oklch_to_hex(oklch_str: str) -> str:
    color = Color(oklch_str)
    return color.convert("srgb").to_string(hex=True, fit="clip")


def hex_to_oklch(hex_color: str) -> str:
    color = Color(hex_color)
    oklch = color.convert("oklch")
    l, c, h = oklch.coords()  # noqa: E741
    return f"oklch({l * 100:.1f}% {c:.3f} {h:.0f})"


def load_palette() -> dict[str, str]:
    """Load palette and convert all colors to hex."""
    with open(PALETTE_PATH, "rb") as f:
        data: dict[str, str | dict[str, str]] = tomllib.load(f)

    palette: dict[str, str] = {}
    for name, color_data in data.items():
        if not isinstance(color_data, dict):
            continue

        if "oklch" in color_data:
            oklch_value = color_data["oklch"]
            hex_value = oklch_to_hex(oklch_value)
            palette[name] = hex_value
        elif "hex" in color_data:
            hex_value = color_data["hex"]
            palette[name] = hex_value

    return palette


def generate_svg() -> draw.Drawing:
    with open(PALETTE_PATH, "rb") as f:
        data: dict[str, str | dict[str, str]] = tomllib.load(f)

    greys: list[tuple[str, dict]] = []
    non_greys: list[tuple[str, dict]] = []

    for name, color_data in data.items():
        if not isinstance(color_data, dict):
            continue
        if "oklch" not in color_data and "hex" not in color_data:
            continue
        if name == "lichen" or name.startswith("ansi-"):
            continue

        if name.startswith("grey-"):
            greys.append((name, color_data))
        else:
            non_greys.append((name, color_data))

    swatch_width = 400
    swatch_height = 100
    padding = 20
    column_gap = 20

    max_rows = max(len(non_greys), len(greys))
    svg_width = (swatch_width * 2) + column_gap + (padding * 2)
    svg_height = (swatch_height * max_rows) + (padding * 2)

    d = draw.Drawing(svg_width, svg_height)
    d.append(draw.Rectangle(0, 0, svg_width, svg_height, fill="#ffffff"))

    d.append(
        draw.Raw(
            """<style>
        text { font-family: -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif; }
        .name { font-size: 20px; font-weight: 400; }
        .color { font-size: 14px; font-weight: 300; opacity: 0.75; }
    </style>"""
        )
    )

    def draw_swatch(name: str, color_data: dict, x: int, y: int):
        if "oklch" in color_data:
            oklch_value = color_data["oklch"]
            hex_value = oklch_to_hex(oklch_value)
            color_label = oklch_value
        else:
            hex_value = color_data["hex"]
            color_label = hex_value

        text_color = "#000000" if color_data.get("text") == "black" else "#ffffff"
        d.append(draw.Rectangle(x, y, swatch_width, swatch_height, fill=hex_value))
        d.append(draw.Text(name, 20, x + 15, y + 30, fill=text_color, class_="name"))

        cx = x + 15
        cy = y + swatch_height - 10
        d.append(draw.Text(color_label, 14, cx, cy, fill=text_color, class_="color"))

        cx = x + swatch_width - 15
        cy = y + swatch_height - 10
        d.append(
            draw.Text(hex_value, 14, cx, cy, fill=text_color, class_="color", text_anchor="end")
        )

    y = padding
    for name, color_data in non_greys:
        draw_swatch(name, color_data, padding, y)
        y += swatch_height

    y = padding
    x_right = padding + swatch_width + column_gap
    for name, color_data in greys:
        draw_swatch(name, color_data, x_right, y)
        y += swatch_height

    return d


def main():
    generate_svg().save_svg(str(ROOT / "palette.svg"))


if __name__ == "__main__":
    main()
