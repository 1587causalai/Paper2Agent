"""
Tests for visualization_capitalize_first_last_letters in visualization.py that reproduce the tutorial exactly.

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
def visualization_capitalize_first_last_letters_inputs(test_directories) -> dict:
    return {
        "sentence": "hello world test",  # Tutorial example sentence
    }

# ========= Tests (Mirror Tutorial Only) =========
@pytest.mark.asyncio
async def test_visualization_capitalize_first_last_letters(server, visualization_capitalize_first_last_letters_inputs, test_directories):
    async with Client(server) as client:
        result = await client.call_tool("visualization_capitalize_first_last_letters", visualization_capitalize_first_last_letters_inputs)
        result_data = result.data

        # 1. File Output Verification (tutorial creates text file)
        artifacts = result_data.get("artifacts", [])
        assert len(artifacts) > 0, "Expected at least one artifact"
        
        output_file_path = pathlib.Path(artifacts[0]["path"])
        assert output_file_path.exists(), "Sentence capitalization result file should exist"
        assert output_file_path.name.startswith("capitalized_sentence_"), "Output file should have correct naming pattern"

        # 2. Word Count Verification (tutorial processes all words)
        expected_word_count = 3  # "hello", "world", "test"
        assert f"Processed {expected_word_count} words" in result_data["message"], f"Expected message to mention {expected_word_count} words"

        # 3. File Content Verification (check actual file content)
        with open(output_file_path, 'r') as f:
            file_content = f.read()
        
        assert "Original: hello world test" in file_content, "File should contain original sentence"
        
        # 4. Function Logic Verification (test tutorial capitalization logic)
        # "hello world test" -> "HellO WorlD TesT" (first and last of each word capitalized)
        expected_result = "HellO WorlD TesT"
        assert f"Capitalized: {expected_result}" in file_content, f"File should contain expected result: {expected_result}"

        # 5. Individual Word Verification (verify each word is processed correctly)
        # hello -> HellO, world -> WorlD, test -> TesT
        assert "HellO" in file_content, "Should capitalize 'hello' to 'HellO'"
        assert "WorlD" in file_content, "Should capitalize 'world' to 'WorlD'" 
        assert "TesT" in file_content, "Should capitalize 'test' to 'TesT'"

        # 6. Reference Verification
        assert "github.com/PKU-Alignment/llms-resist-alignment" in result_data["reference"], "Should contain tutorial reference"