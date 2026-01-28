import re
from pathlib import Path

from teak.palette import load_palette

THEMES = ["bat", "helix", "zed"]


def process_template(
    palette: dict[str, str], template_path: Path, output_path: Path
) -> None:
    def replace_color(match: re.Match[str]) -> str:
        color_name = match.group(1)
        if color_name not in palette:
            print(f"⚠️ Warning: Unknown color '{color_name}' in {template_path.name}")
            return match.group(0)  # leave unchanged
        return palette[color_name]

    content = template_path.read_text()
    output_content = re.sub(r"\{\{([^}]+)\}\}", replace_color, content)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output_content)


def main():
    root = Path(__file__).parent.parent.parent
    palette = load_palette()
    output_dir = root / "dist"
    output_dir.mkdir(exist_ok=True)

    template_files = [f for theme in THEMES for f in (root / theme).iterdir()]
    for template_file in template_files:
        output_name = template_file.relative_to(root).parent / template_file.name
        print(f"  {output_name}")
        process_template(palette, template_file, output_dir / output_name)


if __name__ == "__main__":
    main()
