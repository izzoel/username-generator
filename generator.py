"""English Animal Username Generator.

Generates usernames using only the allowed English animal names
("fox", "panda", "squid") with no extra words or numbers by default.
"""

from __future__ import annotations

import argparse
import random
import sys
from typing import Literal

Style = Literal["snake", "camel", "kebab", "flat"]

ANIMALS: tuple[str, ...] = (
    "fox",
    "panda",
    "squid",
)


def format_username(
    animal: str,
    style: Style = "snake",
    number: int | None = None,
) -> str:
    """Format an animal name and optional number into a username."""
    ani = animal.strip().lower()

    if style == "snake":
        return f"{ani}_{number}" if number is not None else ani
    if style == "kebab":
        return f"{ani}-{number}" if number is not None else ani
    if style == "camel":
        base = ani.capitalize()
        return f"{base}{number}" if number is not None else base
    if style == "flat":
        return f"{ani}{number}" if number is not None else ani

    raise ValueError(f"Unsupported style: {style!r}")


def _available_animals(
    max_length: int | None = None,
    style: Style = "snake",
    include_number: bool = False,
) -> list[str]:
    """Return all allowed animal names matching the length constraint."""
    sep_len = 1 if (include_number and style in ("snake", "kebab")) else 0
    min_num_len = 2 if include_number else 0

    animals: list[str] = []
    for ani in ANIMALS:
        if max_length is not None and len(ani) + sep_len + min_num_len > max_length:
            continue
        animals.append(ani)
    return animals


def generate_usernames(
    count: int = 1,
    style: Style = "snake",
    include_number: bool = False,
    max_length: int | None = None,
    seed: int | None = None,
) -> list[str]:
    """Generate English animal usernames using only allowed animal names."""
    if count < 1:
        raise ValueError("count must be at least 1")
    if max_length is not None and max_length < 3:
        raise ValueError("max_length must be at least 3")

    rng = random.Random(seed)
    animals = _available_animals(
        max_length=max_length,
        style=style,
        include_number=include_number,
    )
    if not animals:
        raise ValueError("No animal names match the given constraints")

    if not include_number:
        if count <= len(animals):
            selected = rng.sample(animals, k=count)
        else:
            selected = rng.choices(animals, k=count)
        return [format_username(ani, style=style) for ani in selected]

    results: list[str] = []
    seen: set[str] = set()
    max_attempts = max(count * 30, 200)
    attempts = 0

    while len(results) < count and attempts < max_attempts:
        attempts += 1
        ani = rng.choice(animals)
        num = rng.randint(10, 999)
        username = format_username(ani, style=style, number=num)
        if max_length is not None and len(username) > max_length:
            continue
        if username in seen:
            continue
        seen.add(username)
        results.append(username)

    if len(results) < count:
        raise ValueError(
            f"Could only generate {len(results)} unique usernames under current constraints"
        )
    return results


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Generate English animal usernames (fox, panda, squid only)."
    )
    parser.add_argument(
        "-n",
        "--count",
        type=int,
        default=1,
        help="Number of usernames to generate (default: 1)",
    )
    parser.add_argument(
        "-s",
        "--style",
        choices=("snake", "camel", "kebab", "flat"),
        default="snake",
        help="Formatting style (default: snake)",
    )
    parser.add_argument(
        "--number",
        action="store_true",
        help="Optionally append a random 2-3 digit number",
    )
    parser.add_argument(
        "--max-length",
        type=int,
        default=None,
        help="Maximum username length",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=None,
        help="Random seed for reproducible output",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point."""
    args = parse_args(argv)
    try:
        usernames = generate_usernames(
            count=args.count,
            style=args.style,
            include_number=args.number,
            max_length=args.max_length,
            seed=args.seed,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    for name in usernames:
        print(name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
