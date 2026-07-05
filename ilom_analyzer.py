#!/usr/bin/env python3

import os
import re
import argparse
from pathlib import Path

EVENT_PATTERNS = {
    "FAULT": r"fault|critical|failed|failure",
    "TEMP": r"temperature|overheat|thermal",
    "POWER": r"power supply|psu|voltage",
    "DIMM": r"dimm|memory",
    "CPU": r"cpu|processor",
    "DISK": r"disk|drive|raid|storage",
    "FAN": r"fan",
}

IGNORE = [
    "cleared",
    "normal",
]

class SnapshotAnalyzer:

    def __init__(self, root):
        self.root = Path(root)

    def search_files(self):
        files = []

        for ext in ("*.log", "*.txt", "*.out"):
            files.extend(self.root.rglob(ext))

        return files

    def detect_platform(self):

        for f in self.root.rglob("*"):
            try:
                text = f.read_text(errors="ignore")

                m = re.search(r"Oracle Server X(\d+)", text)
                if m:
                    return "X" + m.group(1)

            except:
                pass

        return "Unknown"

    def firmware(self):

        for f in self.root.rglob("*"):
            try:
                txt = f.read_text(errors="ignore")

                m = re.search(r"ILOM Version\s*[:=]\s*(.*)", txt)

                if m:
                    return m.group(1).strip()

            except:
                pass

        return "Unknown"

    def analyze(self):

        files = self.search_files()

        report = {}

        for key in EVENT_PATTERNS:
            report[key] = []

        for file in files:

            try:
                with open(file, errors="ignore") as fp:

                    for line in fp:

                        lower = line.lower()

                        if any(x in lower for x in IGNORE):
                            continue

                        for key, pat in EVENT_PATTERNS.items():

                            if re.search(pat, lower):

                                report[key].append(
                                    (
                                        file.relative_to(self.root),
                                        line.strip()
                                    )
                                )

            except:
                pass

        return report


def print_report(platform, fw, report):

    print("=" * 60)
    print("Oracle ILOM Snapshot Report")
    print("=" * 60)
    print("Platform :", platform)
    print("Firmware :", fw)
    print()

    for section in report:

        print("-" * 60)
        print(section)
        print("-" * 60)

        if not report[section]:
            print("No issues found")
            continue

        for file, line in report[section]:
            print(f"[{file}]")
            print(line)
            print()


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument("snapshot")

    args = parser.parse_args()

    analyzer = SnapshotAnalyzer(args.snapshot)

    platform = analyzer.detect_platform()

    fw = analyzer.firmware()

    report = analyzer.analyze()

    print_report(platform, fw, report)


if __name__ == "__main__":
    main()