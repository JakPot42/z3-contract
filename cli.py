"""
CLI entry point: z3contract verify <file>

Usage:
    python cli.py examples/ts_01_clean.json
    python cli.py examples/ts_02_vesting_conflict.json
    python cli.py examples/ts_03_preference_conflict.json --json-out
"""

import json
import sys
from pathlib import Path

import click

from z3_encoder import ContractVerifier, VerificationResult


@click.command()
@click.argument("file", type=click.Path(exists=True, path_type=Path))
@click.option("--json-out", is_flag=True, help="Emit result as JSON instead of human-readable text")
def verify(file: Path, json_out: bool) -> None:
    """Verify a term sheet JSON file for logical contradictions using Z3."""
    with open(file, encoding="utf-8") as f:
        term_sheet = json.load(f)

    result: VerificationResult = ContractVerifier().verify(term_sheet)

    if json_out:
        output = {
            "status": result.status,
            "conflicts": [
                {"clauses": c.clauses, "explanation": c.explanation}
                for c in result.conflicts
            ],
        }
        click.echo(json.dumps(output, indent=2, ensure_ascii=False))
        sys.exit(0 if result.status == "PASS" else 1)

    ts_id = term_sheet.get("term_sheet_id", file.stem)
    ts_desc = term_sheet.get("description", "")

    click.echo("")
    click.echo(f"  Term Sheet : {ts_id}")
    if ts_desc:
        click.echo(f"  Description: {ts_desc}")
    click.echo("")

    if result.status == "PASS":
        click.secho("  PASS — No logical contradictions found.", fg="green", bold=True)
    else:
        click.secho(
            f"  FAIL — {len(result.conflicts)} contradiction(s) found.", fg="red", bold=True
        )
        for i, conflict in enumerate(result.conflicts, 1):
            click.echo(f"\n  Conflict {i}:")
            click.echo(f"    Clauses : {' + '.join(conflict.clauses)}")
            click.echo(f"    Detail  : {conflict.explanation}")

    click.echo("")
    sys.exit(0 if result.status == "PASS" else 1)


if __name__ == "__main__":
    verify()
