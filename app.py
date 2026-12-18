"""Inspect river canyon depths from a small CSV profile."""

import argparse
import csv
from dataclasses import dataclass
from math import isfinite
from pathlib import Path
from typing import Sequence


@dataclass(frozen=True)
class CanyonSection:
    name: str
    rim_m: float
    floor_m: float

    def __post_init__(self) -> None:
        if not self.name.strip():
            raise ValueError("section name is required")
        if not all(isfinite(value) for value in (self.rim_m, self.floor_m)):
            raise ValueError("elevations must be finite")
        if self.floor_m > self.rim_m:
            raise ValueError("floor cannot be above rim")

    @property
    def depth_m(self) -> float:
        return self.rim_m - self.floor_m


def load_sections(path: Path) -> list[CanyonSection]:
    sections: list[CanyonSection] = []
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        required = {"name", "rim_m", "floor_m"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("CSV needs name,rim_m,floor_m columns")
        for row in reader:
            try:
                section = CanyonSection(
                    name=(row["name"] or "").strip(),
                    rim_m=float(row["rim_m"] or ""),
                    floor_m=float(row["floor_m"] or ""),
                )
            except ValueError as error:
                raise ValueError(f"line {reader.line_num}: {error}") from error
            sections.append(section)
    if not sections:
        raise ValueError("CSV contains no sections")
    return sections


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profile", type=Path, help="CSV profile to inspect")
    args = parser.parse_args(argv)
    try:
        sections = load_sections(args.profile)
    except (OSError, ValueError) as error:
        parser.exit(1, f"error: {error}\n")
    for section in sections:
        print(f"{section.name}: {section.depth_m:.1f} m")
    deepest = max(sections, key=lambda section: section.depth_m)
    print(f"Deepest: {deepest.name} ({deepest.depth_m:.1f} m)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
