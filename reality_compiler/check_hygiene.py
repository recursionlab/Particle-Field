import sys
from pathlib import Path

ALLOWED_ROOT_FILES = {
    "README.md",
    "pyproject.toml",
    "mcp.json",  # MCP server config
    "AGENTS.md",
    "math_spec.md",
    ".gitignore",
    ".pre-commit-config.yaml",
    "LICENSE",
    "settings.yaml",  # Main system configuration
    "pytest.ini",
}

FORBIDDEN_EXTENSIONS = {".tmp", ".json", ".log"}


def main() -> None:
    root = Path(".")
    violations = []
    for item in root.iterdir():
        if not item.is_file() or item.name in ALLOWED_ROOT_FILES:
            continue

        if item.suffix in FORBIDDEN_EXTENSIONS:
            violations.append(item.name)

        if item.suffix == ".py":
            violations.append(item.name)

    if violations:
        sys.stderr.write(
            f"CRITICAL: Root directory hygiene violation. Move or delete: {', '.join(violations)}\n"
        )
        sys.exit(1)
    sys.exit(0)


if __name__ == "__main__":
    main()
