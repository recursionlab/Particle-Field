"""
Operator Graph Generator for RealityCompiler.

Generates a visual graph of operator relationships using networkx and pygraphviz.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import networkx as nx

try:
    import pygraphviz as pgv
    PYGRAPHVIZ_AVAILABLE = True
except ImportError:
    PYGRAPHVIZ_AVAILABLE = False
    print("Warning: pygraphviz not available. Using networkx only.", file=sys.stderr)

from reality_compiler.operator_dictionary import build_operator_dictionary
from reality_compiler.operator_meta import (
    OPERATOR_DICTIONARY,
)


def build_operator_graph() -> nx.DiGraph:
    """Build a directed graph of operator dependencies."""
    # Ensure dictionary is built
    build_operator_dictionary()

    G = nx.DiGraph()

    # Add nodes
    for name, meta in OPERATOR_DICTIONARY.operators.items():
        G.add_node(
            name,
            label=meta.display_name or name,
            category=meta.category,
            domain=meta.domain,
            codomain=meta.codomain,
            description=meta.description[:50] + "..." if len(meta.description) > 50 else meta.description,
        )

    # Add edges based on dependencies
    for name, meta in OPERATOR_DICTIONARY.operators.items():
        for dep in meta.dependencies:
            if dep in OPERATOR_DICTIONARY.operators:
                G.add_edge(dep, name, label="depends_on")
            else:
                # Add missing dependency as external node
                G.add_node(dep, label=dep, category="external", external=True)
                G.add_edge(dep, name, label="depends_on (missing)")

    return G


def draw_operator_graph(
    output_path: str = "docs/operator_graph.svg",
    format: str = "svg",
    prog: str = "dot",
) -> None:
    """Generate and save the operator graph visualization."""
    G = build_operator_graph()

    # Ensure output directory exists
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if PYGRAPHVIZ_AVAILABLE:
        # Use pygraphviz for better layout
        A = nx.nx_agraph.to_agraph(G)
        A.layout(prog=prog)
        A.draw(str(output_path), format=format)
    else:
        # Fallback to networkx with matplotlib
        try:
            import matplotlib.pyplot as plt
            plt.figure(figsize=(24, 18))
            pos = nx.spring_layout(G, k=2, iterations=50)
            nx.draw(
                G,
                pos,
                with_labels=True,
                node_color="lightblue",
                node_size=2000,
                font_size=8,
                font_weight="bold",
                arrows=True,
                arrowsize=20,
                edge_color="gray",
            )
            plt.title("RealityCompiler Operator Dependency Graph", fontsize=16)
            plt.tight_layout()
            plt.savefig(output_path, format=format, dpi=150, bbox_inches="tight")
            plt.close()
        except ImportError:
            print("Error: Neither pygraphviz nor matplotlib available for graph generation", file=sys.stderr)
            sys.exit(1)

    print(f"Operator graph saved to {output_path}")


def generate_dot_file(output_path: str = "docs/operator_graph.dot") -> None:
    """Generate DOT file for manual Graphviz rendering."""
    G = build_operator_graph()
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    nx.nx_agraph.write_dot(G, str(output_path))
    print(f"DOT file saved to {output_path}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate RealityCompiler operator graph")
    parser.add_argument(
        "--output",
        default="docs/operator_graph.svg",
        help="Output file path (SVG, PNG, DOT)",
    )
    parser.add_argument(
        "--format",
        choices=["svg", "png", "pdf", "dot"],
        default="svg",
        help="Output format",
    )
    parser.add_argument(
        "--prog",
        default="dot",
        choices=["dot", "neato", "fdp", "sfdp", "circo", "twopi"],
        help="Graphviz layout program",
    )
    parser.add_argument(
        "--dot-only",
        action="store_true",
        help="Generate DOT file only (no rendering)",
    )
    args = parser.parse_args()

    if args.dot_only or args.format == "dot":
        generate_dot_file(args.output)
        return 0

    try:
        draw_operator_graph(args.output, args.format, args.prog)
        return 0
    except Exception as e:
        print(f"Error generating graph: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
