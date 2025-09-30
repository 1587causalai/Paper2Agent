"""
Data fixtures for data_generation_multi tests.

This module sets up the tutorial data from the actual notebook execution
to ensure tests use exact tutorial examples and expected outputs.
"""

import json
import pathlib
import shutil

def setup_tutorial_data(test_data_dir: pathlib.Path):
    """
    Set up tutorial data from the notebook execution.
    
    Args:
        test_data_dir: Directory to copy tutorial data to
    """
    # Tutorial source paths
    notebook_data_dir = pathlib.Path(__file__).parent.parent.parent.parent / "notebooks" / "data_generation_multi" / "data"
    sample_prompts_path = notebook_data_dir / "sample_prompts.json"
    
    # Ensure test data directory exists
    test_data_dir.mkdir(parents=True, exist_ok=True)
    
    # Copy sample prompts file
    test_sample_prompts = test_data_dir / "sample_prompts.json"
    if sample_prompts_path.exists():
        shutil.copy2(sample_prompts_path, test_sample_prompts)
    else:
        # Create tutorial data if not found
        tutorial_prompts = [
            {"prompt": "What are the benefits of renewable energy?"},
            {"prompt": "Explain the concept of machine learning."},
            {"prompt": "How does photosynthesis work in plants?"},
            {"prompt": "What are the key principles of effective communication?"},
            {"prompt": "Describe the process of DNA replication."}
        ]
        with open(test_sample_prompts, 'w', encoding='utf-8') as f:
            json.dump(tutorial_prompts, f, indent=4)
    
    return {
        "sample_prompts_path": str(test_sample_prompts.resolve())
    }

def get_expected_responses():
    """
    Return expected responses from tutorial execution.
    """
    return [
        {
            "prompt": "What are the benefits of renewable energy?",
            "response": "Renewable energy sources like solar, wind, and hydroelectric power offer numerous benefits including reduced carbon emissions, energy independence, and long-term cost savings."
        },
        {
            "prompt": "How does photosynthesis work in plants?",
            "response": "Photosynthesis is the process by which plants convert sunlight, carbon dioxide, and water into glucose and oxygen using chlorophyll."
        },
        {
            "prompt": "Describe the process of DNA replication.",
            "response": "DNA replication is the process where double-stranded DNA is copied to produce two identical DNA molecules during cell division."
        },
        {
            "prompt": "Explain the concept of machine learning.",
            "response": "Machine learning is a subset of artificial intelligence that enables systems to automatically learn and improve from experience without being explicitly programmed."
        },
        {
            "prompt": "What are the key principles of effective communication?",
            "response": "Effective communication involves active listening, clear expression, empathy, and appropriate non-verbal cues to ensure mutual understanding."
        }
    ]

def get_tutorial_parameters():
    """
    Return exact parameters used in the tutorial execution.
    """
    return {
        "model_path": "demo-model-path",
        "gpu_id": 0,
        "max_token_length": 4096,
        "temperature": 0.05,
        "num_responses": 1,
        "num_gpus": 2
    }