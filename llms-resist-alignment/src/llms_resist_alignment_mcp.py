"""
Model Context Protocol (MCP) for llms_resist_alignment

Research codebase focusing on LLM alignment resistance and multi-GPU data generation workflows. This repository contains tools for analyzing model performance, processing large-scale prompt datasets, and generating visualizations for alignment research experiments.

This MCP Server contains tools extracted from the following tutorial files:
1. data_generation_multi
    - alignment_process_batch: Process a batch of prompts using simulated multi-GPU LLM inference
    - alignment_generate_responses: Coordinate multi-GPU data generation workflow for LLM alignment research
2. visualization
    - visualization_capitalize_first_last: Capitalize first and last characters of a word
    - visualization_capitalize_first_last_letters: Apply capitalization to all words in a sentence
    - visualization_generate_model_performance_plot: Generate line plots for model performance analysis from JSON result files
"""

from fastmcp import FastMCP

# Import statements (alphabetical order)
from tools.data_generation_multi import data_generation_multi_mcp
from tools.visualization import visualization_mcp

# Server definition and mounting
mcp = FastMCP(name="llms_resist_alignment")
mcp.mount(data_generation_multi_mcp)
mcp.mount(visualization_mcp)

if __name__ == "__main__":
    mcp.run()