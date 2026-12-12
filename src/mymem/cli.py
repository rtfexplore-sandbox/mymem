"""The mym command. It does nothing useful yet; features come in later orders."""

import argparse


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mym")
    parser.parse_args(argv)
    return 0
