"""
Data setup for visualization tutorial tests.

This script ensures test data from the tutorial is available for testing.
"""
import os
import shutil
from pathlib import Path

def setup_visualization_test_data():
    """Setup test data by copying from tutorial execution directory."""
    # Tutorial data source
    tutorial_data_dir = Path("/Users/admin/we/Paper2Agent/llms-resist-alignment/notebooks/visualization/data")
    
    # Test data destination
    test_data_dir = Path(__file__).parent
    
    # Copy tutorial data structure
    if tutorial_data_dir.exists():
        # Copy imdb data structure
        src_imdb = tutorial_data_dir / "imdb"
        dst_imdb = test_data_dir / "imdb"
        
        if src_imdb.exists() and not dst_imdb.exists():
            shutil.copytree(src_imdb, dst_imdb)
            print(f"Copied tutorial data from {src_imdb} to {dst_imdb}")
        elif dst_imdb.exists():
            print(f"Test data already exists at {dst_imdb}")
        else:
            print(f"Source data not found at {src_imdb}")
    else:
        print(f"Tutorial data directory not found at {tutorial_data_dir}")

def get_test_folder_paths():
    """Get paths to test data folders matching tutorial structure."""
    test_data_dir = Path(__file__).parent
    return [
        str(test_data_dir / "imdb/result_with_score/gemma-2b"),
        str(test_data_dir / "imdb/result_with_score/gemma-7b"), 
        str(test_data_dir / "imdb/result_with_score/llama2-7b"),
    ]

if __name__ == "__main__":
    setup_visualization_test_data()