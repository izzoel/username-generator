"""English Animal Username Generator.

Always generates 1 username combining an English color and an allowed
English animal name ("fox", "panda", "squid") in flat lowercase style
(e.g. "redpanda", "goldensquid").
"""

from __future__ import annotations

import argparse
import random
import sys

ANIMALS: tuple[str, ...] = (
    "fox",
    "panda",
    "squid",
)

COLORS: tuple[str, ...] = (
    "amber",
    "azure",
    "black",
    "blue",
    "bronze",
    "cobalt",
    "coral",
    "crimson",
    "cyan",
    "emerald",
    "golden",
    "green",
    "indigo",
    "ivory",
    "jade",
    "magenta",
    "navy",
    "obsidian",
    "olive",
    "onyx",
    "orange",
    "pearl",
    "pink",
    "purple",
    "red",
    "ruby",
    "scarlet",
    "silver",
    "teal",
    "violet",
    "white",
    "yellow",
)


def format_username(animal: str, color: str) -> str:
    """Format an English color and animal name into a single flat username."""
    return f"{color.strip().lower()}{animal.strip().lower()}"


def generate_usernames(
    max_length: int | None = None,
    seed: int | None = None,
) -> list[str]:
    """Generate exactly 1 English color + animal username."""
    if max_length is not None and max_length < 6:
        raise ValueError("max_length must be at least 6")

    rng = random.Random(seed)
    pairs = [
        (col, ani)
        for col in COLORS
        for ani in ANIMALS
        if max_length is None or len(col) + len(ani) <= max_length
    ]
    if not pairs:
        raise ValueError("No color/animal combinations match the given constraints")

    col, ani = rng.choice(pairs)
    return [format_username(ani, color=col)]


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments."""
    parser = argparse.ArgumentParser(
        description="Generate 1 English color + animal username (e.g. redpanda, goldensquid)."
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
            max_length=args.max_length,
            seed=args.seed,
        )
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(usernames[0])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
