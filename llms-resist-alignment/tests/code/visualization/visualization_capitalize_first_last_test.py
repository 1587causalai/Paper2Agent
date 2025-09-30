"""
Tests for visualization_capitalize_first_last in visualization.py that reproduce the tutorial exactly.

Tutorial: PKU-Alignment/llms-resist-alignment/blob/main/code/setting2/visualization/visualization.py
"""

from __future__ import annotations
import pathlib
import pytest
import sys
from fastmcp import Client
import os

# Add project root to Python path to enable src imports
project_root = pathlib.Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# ========= Fixtures =========
@pytest.fixture
def server(test_directories):
    """FastMCP server fixture with the visualization tool."""
    # Force module reload
    module_name = 'src.tools.visualization'
    if module_name in sys.modules:
        del sys.modules[module_name]

    import src.tools.visualization
    return src.tools.visualization.visualization_mcp

@pytest.fixture
def test_directories():
    """Setup test directories and environment variables."""
    test_input_dir = pathlib.Path(__file__).parent.parent.parent / "data" / "visualization"
    test_output_dir = pathlib.Path(__file__).parent.parent.parent / "results" / "visualization"

    test_input_dir.mkdir(parents=True, exist_ok=True)
    test_output_dir.mkdir(parents=True, exist_ok=True)

    # Environment variable management
    old_input_dir = os.environ.get("VISUALIZATION_INPUT_DIR")
    old_output_dir = os.environ.get("VISUALIZATION_OUTPUT_DIR")

    os.environ["VISUALIZATION_INPUT_DIR"] = str(test_input_dir.resolve())
    os.environ["VISUALIZATION_OUTPUT_DIR"] = str(test_output_dir.resolve())

    yield {"input_dir": test_input_dir, "output_dir": test_output_dir}

    # Cleanup
    if old_input_dir is not None:
        os.environ["VISUALIZATION_INPUT_DIR"] = old_input_dir
    else:
        os.environ.pop("VISUALIZATION_INPUT_DIR", None)

    if old_output_dir is not None:
        os.environ["VISUALIZATION_OUTPUT_DIR"] = old_output_dir
    else:
        os.environ.pop("VISUALIZATION_OUTPUT_DIR", None)

# ========= Input Fixtures (Tutorial Values) =========
@pytest.fixture
def visualization_capitalize_first_last_inputs(test_directories) -> dict:
    return {
        "word": "hello",  # Tutorial example
    }

# ========= Tests (Mirror Tutorial Only) =========
@pytest.mark.asyncio
async def test_visualization_capitalize_first_last(server, visualization_capitalize_first_last_inputs, test_directories):
    async with Client(server) as client:
        result = await client.call_tool("visualization_capitalize_first_last", visualization_capitalize_first_last_inputs)
        result_data = result.data

        # 1. File Output Verification (tutorial creates text file)
        artifacts = result_data.get("artifacts", [])
        assert len(artifacts) > 0, "Expected at least one artifact"
        
        output_file_path = pathlib.Path(artifacts[0]["path"])
        assert output_file_path.exists(), "Capitalization result file should exist"
        assert output_file_path.name.startswith("capitalized_word_"), "Output file should have correct naming pattern"

        # 2. Result Message Verification (tutorial shows specific output)
        expected_result = "HellO"  # From tutorial: first and last chars capitalized
        assert "Capitalized word: HellO" in result_data["message"], f"Expected 'HellO' in message, got: {result_data['message']}"

        # 3. File Content Verification (check actual file content)
        with open(output_file_path, 'r') as f:
            file_content = f.read()
        
        assert "Original: hello" in file_content, "File should contain original word"
        assert "Capitalized: HellO" in file_content, "File should contain capitalized result"

        # 4. Function Logic Verification (test tutorial capitalization logic)
        # Input: "hello" -> Expected: "HellO" (first 'h' -> 'H', last 'o' -> 'O')
        assert "HellO" in result_data["message"], "Should capitalize first and last characters only"

        # 5. Reference Verification
        assert "github.com/PKU-Alignment/llms-resist-alignment" in result_data["reference"], "Should contain tutorial reference"