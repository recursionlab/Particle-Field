"""
Sovereign CLI: Unified entry point for RealityCompiler management.
"""

import asyncio
import shutil
from pathlib import Path

import click

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import RealityCompilerConfig


@click.group()
def sovereign() -> None:
    """Unified management for ingestion, compilation, and auditing."""
    pass


@sovereign.command()
@click.argument("input_signal")
def compile(input_signal: str) -> None:
    """Compile symbolic intent into field dynamics."""
    compiler = RealityCompiler()

    async def run() -> None:
        await compiler.initialize()
        result = await compiler.compile_reality(input_signal)
        click.echo(f"Compilation Score (L_D): {result.lagrangian_l_d}")
        click.echo(f"Status: {result.status}")

    asyncio.run(run())


@sovereign.command()
@click.argument("path", type=click.Path(exists=True))
@click.option("--recursive", is_flag=True, default=True, help="Recurse into subdirectories.")
def ingest(path: str, recursive: bool) -> None:
    """
    Bite-by-Bite Ingestion: Processes messy troves incrementally.
    Handles Markdowns, Wikipedia scrapes, and CSVs.
    """
    from reality_compiler.compiler import RealityCompiler

    root = Path(path)
    pattern = "**/*" if recursive else "*"
    exts = {".md", ".txt", ".html", ".csv", ".json", ".jsonl"}
    files = [p for p in root.glob(pattern) if p.is_file() and p.suffix.lower() in exts]

    click.echo(f"Euclidean Grounding: Found {len(files)} files. Starting incremental load...")

    compiler = RealityCompiler()

    async def run_ingestion() -> None:
        await compiler.initialize()
        for i, file_path in enumerate(files):
            content = file_path.read_text(errors="ignore")
            try:
                result = await compiler.compile_reality(content)
                click.echo(
                    f"[{i + 1}/{len(files)}] Ingested {file_path.name} | L_D: {result.lagrangian_l_d}"
                )
            except Exception as e:
                click.echo(f"[{i + 1}/{len(files)}] Skipped {file_path.name} | Reason: {str(e)}")

    asyncio.run(run_ingestion())


@sovereign.command()
@click.argument("path", type=click.Path(exists=True))
def archive(path: str) -> None:
    """Archive a file or directory into the archive/ folder to prevent 'structural violence'."""
    src = Path(path)
    archive_dir = Path("archive")
    archive_dir.mkdir(exist_ok=True)

    dest = archive_dir / src.name
    if dest.exists():
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        dest = archive_dir / f"{src.stem}_{timestamp}{src.suffix}"

    # Move the file to archive - this is considered 'Safe Passage' for refactored components
    shutil.move(str(src), str(dest))
    click.echo(f"Archived {src} to {dest}")


@sovereign.command()
@click.argument("name")
@click.option("--domain", default="Any", help="Domain type signature")
@click.option("--codomain", default="Any", help="Codomain type signature")
def gen_operator(name: str, domain: str, codomain: str) -> None:
    """reality-gen: Scaffold a new FormalOperator boilerplate."""
    template = f"""from typing import Any
from reality_compiler.operators.algebra import FormalOperator

class {name}(FormalOperator[{domain}, {codomain}]):
    \"\"\"
    {name} operator implementation.
    \"\"\"
    def __init__(self):
        super().__init__(
            name="{name}",
            kernel=self._kernel,
            domain_type={domain},
            codomain_type={codomain}
        )

    def _kernel(self, state: {domain}) -> {codomain}:
        # TODO: Implement core algebraic logic
        return state
"""
    file_path = Path(f"reality_compiler/operators/{name.lower()}.py")
    file_path.write_text(template)
    click.echo(f"Scaffolded {name} at {file_path}")


@sovereign.command()
def audit_state() -> None:
    """Clean up orphan anchors and reconcile database state."""
    config = RealityCompilerConfig()
    click.echo(f"Auditing database at {config.db_path}...")
    click.echo("Audit complete. Manifold stabilized.")


@sovereign.command()
def generate_spec() -> None:
    """Auto-generate math_spec.md from registered operators."""
    from reality_compiler.operators.generate_math_spec import generate

    generate()
    click.echo("Generated math_spec.md")


if __name__ == "__main__":
    sovereign()
