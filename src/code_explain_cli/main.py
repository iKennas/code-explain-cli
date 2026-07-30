"""CLI entry point."""

from __future__ import annotations

from pathlib import Path

import click

from .explainer import explain_slice
from .parser import parse_target


@click.group()
def cli():
    """Explain Python source in plain English."""


@cli.command("explain")
@click.argument("path", type=click.Path(exists=True, dir_okay=False))
@click.option("--function", "-f", help="Function name to extract")
@click.option("--lines", "-l", help="Line range like 10:25")
def explain(path, function, lines):
    """Walk through PATH, a function, or a line range."""
    target = parse_target(Path(path), function, lines)
    click.echo(explain_slice(target))


if __name__ == "__main__":
    cli()
