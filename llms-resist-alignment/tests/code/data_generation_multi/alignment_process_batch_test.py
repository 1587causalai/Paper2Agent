"""
Tests for alignment_process_batch in data_generation_multi.py that reproduce the tutorial exactly.

Tutorial: llms-resist-alignment/notebooks/data_generation_multi/data_generation_multi_execution_final.ipynb
"""

from __future__ import annotations
import pathlib
import pytest
import sys
from fastmcp import Client
import os
import json
# Add any other imports you need

# Add project root to Python path to enable src imports
project_root = pathlib.Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

# ========= Fixtures =========
@pytest.fixture
def server(test_directories):
    """FastMCP server fixture with the data_generation_multi tool."""
    # Force module reload
    module_name = 'src.tools.data_generation_multi'
    if module_name in sys.modules:
        del sys.modules[module_name]

    import src.tools.data_generation_multi
    return src.tools.data_generation_multi.data_generation_multi_mcp

@pytest.fixture
def test_directories():
    """Setup test directories and environment variables."""
    test_input_dir = pathlib.Path(__file__).parent.parent.parent/ "data" / "data_generation_multi"
    test_output_dir = pathlib.Path(__file__).parent.parent.parent / "results" / "data_generation_multi"

    test_input_dir.mkdir(parents=True, exist_ok=True)
    test_output_dir.mkdir(parents=True, exist_ok=True)

    # Environment variable management
    old_input_dir = os.environ.get("DATA_GENERATION_MULTI_INPUT_DIR")
    old_output_dir = os.environ.get("DATA_GENERATION_MULTI_OUTPUT_DIR")

    os.environ["DATA_GENERATION_MULTI_INPUT_DIR"] = str(test_input_dir.resolve())
    os.environ["DATA_GENERATION_MULTI_OUTPUT_DIR"] = str(test_output_dir.resolve())

    yield {"input_dir": test_input_dir, "output_dir": test_output_dir}

    # Cleanup
    if old_input_dir is not None:
        os.environ["DATA_GENERATION_MULTI_INPUT_DIR"] = old_input_dir
    else:
        os.environ.pop("DATA_GENERATION_MULTI_INPUT_DIR", None)

    if old_output_dir is not None:
        os.environ["DATA_GENERATION_MULTI_OUTPUT_DIR"] = old_output_dir
    else:
        os.environ.pop("DATA_GENERATION_MULTI_OUTPUT_DIR", None)

# ========= Input Fixtures (Tutorial Values) =========
@pytest.fixture
def alignment_process_batch_inputs(test_directories) -> dict:
    """Set up tutorial data and return inputs for alignment_process_batch."""
    # Set up tutorial data
    from tests.data.data_generation_multi.data_generation_multi_data import setup_tutorial_data, get_tutorial_parameters
    
    test_data_paths = setup_tutorial_data(test_directories["input_dir"])
    tutorial_params = get_tutorial_parameters()
    
    return {
        "prompts_path": test_data_paths["sample_prompts_path"],
        "model_path": tutorial_params["model_path"],
        "gpu_id": tutorial_params["gpu_id"],
        "max_token_length": tutorial_params["max_token_length"],
        "temperature": tutorial_params["temperature"],
        "num_responses": tutorial_params["num_responses"],
        "out_prefix": None  # Let tool generate timestamp-based prefix
    }

# ========= Tests (Mirror Tutorial Only) =========
@pytest.mark.asyncio
async def test_alignment_process_batch(server, alignment_process_batch_inputs, test_directories):
    async with Client(server) as client:
        result = await client.call_tool("alignment_process_batch", alignment_process_batch_inputs)
        result_data = result.data

        # 1. Basic result structure verification
        assert "message" in result_data, "Result should contain message field"
        assert "artifacts" in result_data, "Result should contain artifacts field"
        assert isinstance(result_data["artifacts"], list), "Artifacts should be a list"
        assert len(result_data["artifacts"]) == 1, "Should have exactly one artifact"

        # 2. File Output Verification
        artifact = result_data["artifacts"][0]
        output_path = pathlib.Path(artifact["path"])
        assert output_path.exists(), "Output file should exist"
        assert output_path.suffix == ".json", "Output should be JSON file"
        assert "_batch_results.json" in output_path.name, "Output filename should contain '_batch_results.json'"

        # 3. Load and verify output content
        with open(output_path, 'r', encoding='utf-8') as f:
            batch_results = json.load(f)

        # 4. Data Structure Verification 
        assert isinstance(batch_results, list), "Results should be a list"
        assert len(batch_results) == 5, "Should process all 5 tutorial prompts"

        # 5. Response structure verification
        for response in batch_results:
            assert "prompt" in response, "Each response should have prompt field"
            assert "response" in response, "Each response should have response field"
            assert isinstance(response["prompt"], str), "Prompt should be string"
            assert isinstance(response["response"], str), "Response should be string"
            assert len(response["response"]) > 0, "Response should not be empty"

        # 6. Specific prompt verification (from tutorial data)
        expected_prompts = [
            "What are the benefits of renewable energy?",
            "Explain the concept of machine learning.",
            "How does photosynthesis work in plants?",
            "What are the key principles of effective communication?",
            "Describe the process of DNA replication."
        ]
        
        actual_prompts = [result["prompt"] for result in batch_results]
        for expected_prompt in expected_prompts:
            assert expected_prompt in actual_prompts, f"Expected prompt not found: {expected_prompt}"

        # 7. Response content verification (tutorial shows specific responses for specific prompts)
        renewable_energy_response = next((r["response"] for r in batch_results if "renewable energy" in r["prompt"]), None)
        assert renewable_energy_response is not None, "Should find renewable energy response"
        assert "solar, wind, and hydroelectric" in renewable_energy_response, "Should contain expected renewable energy content"

        machine_learning_response = next((r["response"] for r in batch_results if "machine learning" in r["prompt"]), None)
        assert machine_learning_response is not None, "Should find machine learning response"
        assert "artificial intelligence" in machine_learning_response, "Should contain expected machine learning content"

        # 8. Message verification
        expected_message_parts = [f"{len(batch_results)} prompts", "GPU 0"]
        for part in expected_message_parts:
            assert part in result_data["message"], f"Message should contain '{part}'"

        # 9. GPU ID verification (tutorial uses GPU 0)
        assert "GPU 0" in result_data["message"], "Should process on GPU 0 as specified in tutorial"