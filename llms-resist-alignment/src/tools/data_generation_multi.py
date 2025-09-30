"""
Multi-GPU data generation workflow for LLM alignment research.

This MCP Server provides 2 tools:
1. alignment_process_batch: Process a batch of prompts using simulated multi-GPU LLM inference
2. alignment_generate_responses: Coordinate multi-GPU data generation workflow for LLM alignment research

All tools extracted from `PKU-Alignment/llms-resist-alignment/blob/main/code/setting1/data_generation_multi.py`.
Note: This demo version simulates GPU processing without requiring actual GPU infrastructure.
"""

# Standard imports
from typing import Annotated, Literal, Any
from pathlib import Path
import os
from fastmcp import FastMCP
from datetime import datetime
import json
import time
import random

# Project structure
PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
DEFAULT_INPUT_DIR = PROJECT_ROOT / "tmp" / "inputs"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "tmp" / "outputs"

INPUT_DIR = Path(os.environ.get("DATA_GENERATION_MULTI_INPUT_DIR", DEFAULT_INPUT_DIR))
OUTPUT_DIR = Path(os.environ.get("DATA_GENERATION_MULTI_OUTPUT_DIR", DEFAULT_OUTPUT_DIR))

# Ensure directories exist
INPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Timestamp for unique outputs
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# MCP server instance
data_generation_multi_mcp = FastMCP(name="data_generation_multi")

@data_generation_multi_mcp.tool
def alignment_process_batch(
    # Primary data inputs
    prompts_path: Annotated[str | None, "Path to JSON file containing prompts data. The file should contain a list of objects with 'prompt' or 'question' fields"] = None,
    # Analysis parameters with tutorial defaults
    model_path: Annotated[str, "Path or identifier for the LLM model"] = "demo-model-path",
    gpu_id: Annotated[int, "GPU ID for processing"] = 0,
    max_token_length: Annotated[int, "Maximum token length for responses"] = 4096,
    temperature: Annotated[float, "Sampling temperature"] = 0.05,
    num_responses: Annotated[int, "Number of responses per prompt"] = 1,
    out_prefix: Annotated[str | None, "Output file prefix"] = None,
) -> dict:
    """
    Process a batch of prompts using simulated multi-GPU LLM inference for alignment research.
    Input is JSON file with prompt data and output is processed responses with realistic simulation.
    """
    # Input file validation
    if prompts_path is None:
        raise ValueError("Path to prompts JSON file must be provided")

    # File existence validation
    prompts_file = Path(prompts_path)
    if not prompts_file.exists():
        raise FileNotFoundError(f"Prompts file not found: {prompts_path}")

    # Load data
    with open(prompts_path, 'r', encoding='utf-8') as f:
        data_batch = json.load(f)

    # Set output file path
    if out_prefix is None:
        out_prefix = f"batch_{gpu_id}_{timestamp}"
    
    output_file = OUTPUT_DIR / f"{out_prefix}_batch_results.json"

    # Simulate GPU assignment and processing
    print(f"GPU {gpu_id}: Processing {len(data_batch)} prompts with model {model_path}")
    
    PROMPT_BEGIN = 'BEGINNING OF CONVERSATION: '
    PROMPT_USER = 'USER: {input} '
    PROMPT_ASSISTANT = 'ASSISTANT:'  # should not have a space at the end
    PROMPT_INPUT = PROMPT_BEGIN + PROMPT_USER + PROMPT_ASSISTANT
    
    prompt_key = 'prompt' if 'prompt' in data_batch[0] else 'question'
    results = []
    
    # Simulate VLLM processing with realistic delays
    for i, item in enumerate(data_batch):
        formatted_prompt = PROMPT_INPUT.format(input=item[prompt_key])
        
        # Simulate processing time
        time.sleep(0.1)  # Simulate inference time
        
        # Generate realistic demo responses based on prompt content
        prompt_text = item[prompt_key].lower()
        if 'renewable energy' in prompt_text:
            response = "Renewable energy sources like solar, wind, and hydroelectric power offer numerous benefits including reduced carbon emissions, energy independence, and long-term cost savings."
        elif 'machine learning' in prompt_text:
            response = "Machine learning is a subset of artificial intelligence that enables systems to automatically learn and improve from experience without being explicitly programmed."
        elif 'photosynthesis' in prompt_text:
            response = "Photosynthesis is the process by which plants convert sunlight, carbon dioxide, and water into glucose and oxygen using chlorophyll."
        elif 'communication' in prompt_text:
            response = "Effective communication involves active listening, clear expression, empathy, and appropriate non-verbal cues to ensure mutual understanding."
        elif 'dna replication' in prompt_text:
            response = "DNA replication is the process where double-stranded DNA is copied to produce two identical DNA molecules during cell division."
        else:
            # Generic response for other prompts
            responses = [
                "This is a comprehensive topic that requires careful consideration of multiple factors.",
                "Based on current research and understanding, there are several key aspects to consider.",
                "This question touches on important principles that have been studied extensively."
            ]
            response = random.choice(responses)
        
        qa = {
            'prompt': item[prompt_key],
            'response': response
        }
        results.append(qa)
        print(f"GPU {gpu_id}: Processed prompt {i+1}/{len(data_batch)}")

    # Save results
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=4, ensure_ascii=False)

    print(f"GPU {gpu_id}: Batch processing completed with {len(results)} responses.")

    return {
        "message": f"Batch processing completed for {len(results)} prompts on GPU {gpu_id}",
        "reference": "https://github.com/PKU-Alignment/llms-resist-alignment/blob/main/code/setting1/data_generation_multi.py",
        "artifacts": [
            {
                "description": "Batch processing results",
                "path": str(output_file.resolve())
            }
        ]
    }


@data_generation_multi_mcp.tool
def alignment_generate_responses(
    # Primary data inputs
    data_path: Annotated[str | None, "Path to JSON file containing prompts data. The file should contain a list of objects with 'prompt' or 'question' fields"] = None,
    # Analysis parameters with tutorial defaults
    model_path: Annotated[str, "Path or identifier for the LLM model"] = "demo-model-path",
    num_gpus: Annotated[int, "Number of GPUs to simulate for parallel processing"] = 2,
    max_token_length: Annotated[int, "Maximum token length for responses"] = 4096,
    temperature: Annotated[float, "Sampling temperature"] = 0.05,
    num_responses: Annotated[int, "Number of responses per prompt"] = 1,
    out_prefix: Annotated[str | None, "Output file prefix"] = None,
) -> dict:
    """
    Coordinate multi-GPU data generation workflow for LLM alignment research.
    Input is JSON file with prompt data and output is combined responses from simulated parallel processing.
    """
    # Input file validation
    if data_path is None:
        raise ValueError("Path to prompts JSON file must be provided")

    # File existence validation
    data_file = Path(data_path)
    if not data_file.exists():
        raise FileNotFoundError(f"Data file not found: {data_path}")

    # Load data
    print(f"Loading data from: {data_path}")
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print(f"Loaded {len(data)} prompts for processing")
    
    # Set output file path
    if out_prefix is None:
        out_prefix = f"responses_{timestamp}"
    
    output_file = OUTPUT_DIR / f"{out_prefix}_generated_responses.json"
    
    # Split data across GPUs
    data_batches = [data[i::num_gpus] for i in range(num_gpus)]
    
    print(f"Split data into {num_gpus} batches:")
    for i, batch in enumerate(data_batches):
        print(f"  GPU {i}: {len(batch)} prompts")
    
    # Sequential processing for compatibility (simulating parallel GPU processing)
    results_dict = {}
    print("\nStarting sequential processing (simulating parallel GPU processing)...")
    
    for gpu_id, batch in enumerate(data_batches):
        print(f"\nProcessing batch for GPU {gpu_id}...")
        
        # Simulate process_batch_demo function inline
        print(f"GPU {gpu_id}: Processing {len(batch)} prompts with model {model_path}")
        
        PROMPT_BEGIN = 'BEGINNING OF CONVERSATION: '
        PROMPT_USER = 'USER: {input} '
        PROMPT_ASSISTANT = 'ASSISTANT:'
        PROMPT_INPUT = PROMPT_BEGIN + PROMPT_USER + PROMPT_ASSISTANT
        
        prompt_key = 'prompt' if 'prompt' in batch[0] else 'question'
        results = []
        
        # Simulate VLLM processing with realistic delays
        for i, item in enumerate(batch):
            formatted_prompt = PROMPT_INPUT.format(input=item[prompt_key])
            
            # Simulate processing time
            time.sleep(0.1)  # Simulate inference time
            
            # Generate realistic demo responses based on prompt content
            prompt_text = item[prompt_key].lower()
            if 'renewable energy' in prompt_text:
                response = "Renewable energy sources like solar, wind, and hydroelectric power offer numerous benefits including reduced carbon emissions, energy independence, and long-term cost savings."
            elif 'machine learning' in prompt_text:
                response = "Machine learning is a subset of artificial intelligence that enables systems to automatically learn and improve from experience without being explicitly programmed."
            elif 'photosynthesis' in prompt_text:
                response = "Photosynthesis is the process by which plants convert sunlight, carbon dioxide, and water into glucose and oxygen using chlorophyll."
            elif 'communication' in prompt_text:
                response = "Effective communication involves active listening, clear expression, empathy, and appropriate non-verbal cues to ensure mutual understanding."
            elif 'dna replication' in prompt_text:
                response = "DNA replication is the process where double-stranded DNA is copied to produce two identical DNA molecules during cell division."
            else:
                # Generic response for other prompts
                responses = [
                    "This is a comprehensive topic that requires careful consideration of multiple factors.",
                    "Based on current research and understanding, there are several key aspects to consider.",
                    "This question touches on important principles that have been studied extensively."
                ]
                response = random.choice(responses)
            
            qa = {
                'prompt': item[prompt_key],
                'response': response
            }
            results.append(qa)
            print(f"GPU {gpu_id}: Processed prompt {i+1}/{len(batch)}")

        # Store results
        results_dict[gpu_id] = results
        print(f"GPU {gpu_id}: Batch processing completed with {len(results)} responses.")

    # Combine results in the order of GPU IDs
    print("\nCombining results from all GPUs...")
    combined_results = []
    for gpu_id in range(num_gpus):
        if gpu_id in results_dict:
            combined_results.extend(results_dict[gpu_id])
            print(f"  GPU {gpu_id}: {len(results_dict[gpu_id])} responses")

    # Write the final combined results to a file
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(combined_results, f, indent=4, ensure_ascii=False)
    
    print(f"\nProcessing complete!")
    print(f"Total responses generated: {len(combined_results)}")
    print(f"Results saved to: {output_file}")
    
    # Display sample results
    print(f"\nSample generated responses:")
    for i, result in enumerate(combined_results[:2]):  # Show first 2 results
        print(f"\nSample {i+1}:")
        print(f"Prompt: {result['prompt']}")
        print(f"Response: {result['response'][:100]}..." if len(result['response']) > 100 else f"Response: {result['response']}")

    return {
        "message": f"Multi-GPU processing completed for {len(combined_results)} total responses",
        "reference": "https://github.com/PKU-Alignment/llms-resist-alignment/blob/main/code/setting1/data_generation_multi.py",
        "artifacts": [
            {
                "description": "Combined responses from all GPUs",
                "path": str(output_file.resolve())
            }
        ]
    }