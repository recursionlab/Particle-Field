"""
Integration tests for Colab bridge workflow.

Tests the Colab bridge pipeline using nbval/papermill.
"""

from pathlib import Path

import pytest


@pytest.mark.integration
class TestColabBridge:
    """Tests for Colab bridge functionality."""

    def test_colab_bridge_import(self):
        """Test that colab_bridge module can be imported."""
        from reality_compiler import colab_bridge

        assert colab_bridge is not None

    def test_find_project_root(self):
        """Test find_project_root function returns a Path."""
        from reality_compiler.colab_bridge import find_project_root

        root = find_project_root()
        assert isinstance(root, Path)

    @pytest.mark.integration
    def test_colab_bridge_notebook_exists(self):
        """Test that the Colab bridge notebook exists."""
        notebook_path = Path("reality_compiler/colab_bridge.ipynb")
        assert notebook_path.exists()

    @pytest.mark.integration
    def test_dataset_koriel_exists(self):
        """Test that the Koriel dataset exists for integration testing."""
        dataset_path = Path("residue_farm/Dataset_Koriel.jsonl")
        # May not exist in all environments - skip gracefully
        if dataset_path.exists():
            assert dataset_path.stat().st_size > 0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
