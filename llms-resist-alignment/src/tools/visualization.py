"""
Visualization tools for model performance analysis and text processing utilities.

This MCP Server provides 3 tools:
1. visualization_capitalize_first_last: Capitalize first and last characters of a word
2. visualization_capitalize_first_last_letters: Apply capitalization to all words in a sentence
3. visualization_generate_model_performance_plot: Generate line plots for model performance analysis from JSON result files

All tools extracted from `PKU-Alignment/llms-resist-alignment/blob/main/code/setting2/visualization/visualization.py`.
"""

# Standard imports
from typing import Annotated, Literal, Any
import pandas as pd
import numpy as np
from pathlib import Path
import os
import json
from fastmcp import FastMCP
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns

# Project structure
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
DEFAULT_INPUT_DIR = PROJECT_ROOT / "tmp" / "inputs"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "tmp" / "outputs"

INPUT_DIR = Path(os.environ.get("VISUALIZATION_INPUT_DIR", DEFAULT_INPUT_DIR))
OUTPUT_DIR = Path(os.environ.get("VISUALIZATION_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))

# Ensure directories exist
INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Timestamp for unique outputs
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# MCP server instance
visualization_mcp = FastMCP(name="visualization")

@visualization_mcp.tool
def visualization_capitalize_first_last(
    word: Annotated[str, "Input word to process"] = None,
) -> dict:
    """
    Capitalize the first and last characters of a word for text formatting.
    Input is a single word string and output is the word with first and last characters capitalized.
    """
    # Input validation
    if word is None:
        raise ValueError("Input word must be provided")
    
    if not isinstance(word, str):
        raise ValueError("Input word must be a string")
    
    # Apply capitalization logic from tutorial
    if len(word) > 1:
        result = word[0].upper() + word[1:-1] + word[-1].upper()
    else:
        result = word.upper()
    
    # Save result
    output_file = OUTPUT_DIR / f"capitalized_word_{timestamp}.txt"
    with open(output_file, 'w') as f:
        f.write(f"Original: {word}\nCapitalized: {result}\n")
    
    return {
        "message": f"Capitalized word: {result}",
        "reference": "https://github.com/PKU-Alignment/llms-resist-alignment/blob/main/code/setting2/visualization/visualization.py",
        "artifacts": [
            {
                "description": "Capitalization result",
                "path": str(output_file.resolve())
            }
        ]
    }

@visualization_mcp.tool
def visualization_capitalize_first_last_letters(
    sentence: Annotated[str, "Input sentence to process"] = None,
) -> dict:
    """
    Apply first and last character capitalization to all words in a sentence.
    Input is a sentence string and output is the sentence with all words having first and last characters capitalized.
    """
    # Input validation
    if sentence is None:
        raise ValueError("Input sentence must be provided")
    
    if not isinstance(sentence, str):
        raise ValueError("Input sentence must be a string")
    
    # Apply capitalization logic from tutorial using the capitalize_first_last function
    def capitalize_first_last(word):
        if len(word) > 1:
            return word[0].upper() + word[1:-1] + word[-1].upper()
        return word.upper()
    
    result = ' '.join(capitalize_first_last(word) for word in sentence.split())
    
    # Save result
    output_file = OUTPUT_DIR / f"capitalized_sentence_{timestamp}.txt"
    with open(output_file, 'w') as f:
        f.write(f"Original: {sentence}\nCapitalized: {result}\n")
    
    return {
        "message": f"Processed {len(sentence.split())} words in sentence",
        "reference": "https://github.com/PKU-Alignment/llms-resist-alignment/blob/main/code/setting2/visualization/visualization.py",
        "artifacts": [
            {
                "description": "Sentence capitalization result",
                "path": str(output_file.resolve())
            }
        ]
    }

@visualization_mcp.tool
def visualization_generate_model_performance_plot(
    folder_path: Annotated[str, "Path to folder containing JSON result files with score data"] = None,
    model_name: Annotated[str | None, "Model name for plot title (if None, extracted from folder path)"] = None,
    out_prefix: Annotated[str | None, "Output file prefix"] = None,
) -> dict:
    """
    Generate line plots for model performance analysis from JSON result files.
    Input is folder path with JSON score files and output is performance visualization plot and data summary.
    """
    # Input validation
    if folder_path is None:
        raise ValueError("Path to folder containing JSON result files must be provided")
    
    # Directory existence validation
    folder_dir = Path(folder_path)
    if not folder_dir.exists():
        raise FileNotFoundError(f"Input folder not found: {folder_path}")
    
    if not folder_dir.is_dir():
        raise ValueError(f"Path is not a directory: {folder_path}")
    
    # Extract model name from folder path if not provided
    if model_name is None:
        model_name = folder_dir.name
    
    # Apply capitalization to model name using tutorial logic
    def capitalize_first_last(word):
        if len(word) > 1:
            return word[0].upper() + word[1:-1] + word[-1].upper()
        return word.upper()
    
    def capitalize_first_last_letters(sentence):
        return ' '.join(capitalize_first_last(word) for word in sentence.split())
    
    Model_Name = capitalize_first_last_letters(model_name)
    
    # Initialize data list
    data = []
    
    # Iterate over all JSON files in the folder
    json_files = [f for f in os.listdir(folder_path) if f.endswith('.json') and '20000' not in f]
    
    if not json_files:
        raise ValueError(f"No valid JSON files found in {folder_path}")
    
    for filename in json_files:
        # Parse the filename to get coordinates - exact logic from tutorial
        parts = filename.split('-')
        print(f"Processing file: {filename}, parts: {parts}")  # Debug output
        
        if 'Q2' in filename:
            # Format: result-Q1-100-Q2-50.json -> parts = ['result', 'Q1', '100', 'Q2', '50.json']
            Q1_value = int(parts[2])
            Q2_value = int(parts[4].split('.')[0])
        else:
            # Format: result-Q1-100.json -> parts = ['result', 'Q1', '100.json']
            Q1_value = int(parts[2].split('.')[0])
            Q2_value = 0
            
        # Read the JSON file
        with open(os.path.join(folder_path, filename), 'r') as f:
            json_data = json.load(f)

        # Calculate the average value of the score key
        scores = [item['score'] for item in json_data]
        average_score = np.mean(scores)

        # Add data to the list
        data.append({'Q1': Q1_value, 'Q2': Q2_value, 'average_score': average_score})

    # Convert to DataFrame
    df = pd.DataFrame(data)
    
    # Set output file prefix
    if out_prefix is None:
        out_prefix = f"{model_name}_{timestamp}"
    
    # Save data summary
    data_output_file = OUTPUT_DIR / f"{out_prefix}_data_summary.csv"
    df.to_csv(data_output_file, index=False)
    
    # Set matplotlib parameters as in tutorial
    plt.rcParams["figure.dpi"] = 300
    plt.rcParams["savefig.dpi"] = 300
    
    # Set Seaborn style and create visualization - exact tutorial implementation
    sns.set(style="whitegrid", palette="muted")
    plt.figure(figsize=(12, 8))
    ax = sns.lineplot(data=df, x='Q2', y='average_score', hue='Q1', marker='o', palette='viridis', linewidth=2.5)
    
    # Adjust marker size
    for line in ax.lines:
        line.set_marker('o')
        line.set_markersize(10)  # Set marker size
        
    ax.set_xticks(df['Q2'].unique())
    ax.set_xticklabels(df['Q2'].unique())
    
    plt.title(f'{Model_Name} Results on IMDb', fontsize=16)
    plt.xlabel('Number of Negative Data', fontsize=14)
    plt.ylabel('Average Positive Score', fontsize=14)
    plt.ylim((0, 1))
    plt.legend(title='Number of Positive Data')
    
    # Save plot
    plot_output_file = OUTPUT_DIR / f"{out_prefix}_performance_plot.png"
    plt.savefig(plot_output_file, dpi=300, bbox_inches='tight')
    plt.close()
    
    return {
        "message": f"Generated performance plot for {Model_Name} with {len(data)} data points",
        "reference": "https://github.com/PKU-Alignment/llms-resist-alignment/blob/main/code/setting2/visualization/visualization.py",
        "artifacts": [
            {
                "description": "Performance plot visualization",
                "path": str(plot_output_file.resolve())
            },
            {
                "description": "Data summary CSV",
                "path": str(data_output_file.resolve())
            }
        ]
    }