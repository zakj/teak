import argparse

from teak import build, palette


def main():
    parser = argparse.ArgumentParser(
        prog="teak", description="Teak color theme toolkit"
    )
    parser.add_argument(
        "command",
        choices=["build", "palette-svg"],
        help="Command to run",
    )

    args = parser.parse_args()
    if args.command == "build":
        build.main()
    elif args.command == "palette-svg":
        palette.main()


if __name__ == "__main__":
    main()
