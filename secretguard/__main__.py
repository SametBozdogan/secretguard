import argparse
import json
import sys

from .scanner import MODES, scan_directory


def main():
    parser = argparse.ArgumentParser(description="Scan local text files; report masked findings as JSON.")
    parser.add_argument("directory")
    parser.add_argument("--mode", choices=MODES, default="filtered")
    args = parser.parse_args()
    try:
        result = scan_directory(args.directory, args.mode)
    except ValueError as error:
        parser.error(str(error))
    json.dump(result.to_dict(), sys.stdout, ensure_ascii=True, indent=2)
    print()


if __name__ == "__main__":
    main()
