"""
HIT Expansion Example for SynLlama

This script demonstrates how to use SynLlama for hit expansion tasks.
Hit expansion is a critical step in drug discovery where you start with
an initial hit molecule and generate synthesizable analogs that might have
improved properties.

The workflow consists of two main steps:
1. LLM Inference: Generate synthetic pathways using the trained SynLlama model
2. Enamine Reconstruction: Find synthesizable analogs using Enamine building blocks

Author: SynLlama Team
"""

import os
import pickle
import argparse
from pathlib import Path
import pandas as pd


def create_hit_smiles_file(hit_smiles_list, output_path):
    """
    Create a .smi file from a list of hit molecules.

    Args:
        hit_smiles_list (list): List of SMILES strings for hit molecules
        output_path (str): Path to save the .smi file
    """
    with open(output_path, 'w') as f:
        for smiles in hit_smiles_list:
            f.write(f"{smiles}\n")
    print(f"Created SMILES file with {len(hit_smiles_list)} hit molecules at {output_path}")


def run_llm_inference(model_path, smiles_path, save_path, sample_mode="greedy"):
    """
    Run LLM inference to generate synthetic pathways for hit molecules.

    Args:
        model_path (str): Path to the trained SynLlama model
        smiles_path (str): Path to the .smi file containing hit molecules
        save_path (str): Path to save the inference results (.pkl)
        sample_mode (str): Sampling mode (greedy, frugal, etc.)

    Returns:
        str: Path to the saved results
    """
    import sys
    sys.path.append(str(Path(__file__).parent.parent))

    from synllama.llm.parallel_inference import main
    from synllama.llm.vars import (
        sampling_params_greedy,
        sampling_params_frugal,
        sampling_params_frozen_only,
        sampling_params_low_only,
        sampling_params_medium_only,
        sampling_params_high_only
    )

    sample_mode_mapping = {
        "greedy": sampling_params_greedy,
        "frugal": sampling_params_frugal,
        "frozen_only": sampling_params_frozen_only,
        "low_only": sampling_params_low_only,
        "medium_only": sampling_params_medium_only,
        "high_only": sampling_params_high_only
    }

    sampling_params = sample_mode_mapping[sample_mode]

    print(f"\n{'='*60}")
    print("STEP 1: LLM INFERENCE")
    print(f"{'='*60}")
    print(f"Model: {model_path}")
    print(f"Input: {smiles_path}")
    print(f"Output: {save_path}")
    print(f"Sampling mode: {sample_mode}")
    print(f"{'='*60}\n")

    results = main(model_path, smiles_path, save_path, sampling_params=sampling_params)

    print(f"\nLLM inference completed. Results saved to {save_path}")
    return save_path


def run_enamine_reconstruction(llama_results_path, embedding_path, k=10, n_stacks=50):
    """
    Run Enamine reconstruction to find synthesizable analogs.

    For hit expansion, we use higher values of k and n_stacks compared to
    synthesis planning to ensure thorough exploration of analog space.

    Args:
        llama_results_path (str): Path to the LLM inference results (.pkl)
        embedding_path (str): Path to the reaction embeddings
        k (int): Number of top similar building blocks to consider (default: 10)
        n_stacks (int): Number of synthesis stacks to maintain (default: 50)

    Returns:
        str: Path to the reconstruction results
    """
    from steps.step_31_enamine_reconstruct import run_enamine_reconstruct

    print(f"\n{'='*60}")
    print("STEP 2: ENAMINE RECONSTRUCTION (ANALOG GENERATION)")
    print(f"{'='*60}")
    print(f"Input: {llama_results_path}")
    print(f"Embeddings: {embedding_path}")
    print(f"k (top building blocks): {k}")
    print(f"n_stacks (synthesis routes): {n_stacks}")
    print(f"{'='*60}\n")

    llama_folder = os.path.dirname(llama_results_path)
    reconstruction_output = os.path.join(llama_folder, "hit_expansion_analogs.pkl")
    reaction_smarts_dict_path = os.path.join(embedding_path, "reaction_smarts_map.pkl")

    run_enamine_reconstruct(
        llama_results_path,
        embedding_path,
        reaction_smarts_dict_path,
        reconstruction_output,
        k=k,
        n_stacks=n_stacks
    )

    print(f"\nEnamine reconstruction completed. Results saved to {reconstruction_output}")
    return reconstruction_output


def analyze_hit_expansion_results(reconstruction_results_path, output_csv_path):
    """
    Analyze and summarize hit expansion results.

    Args:
        reconstruction_results_path (str): Path to reconstruction results (.pkl)
        output_csv_path (str): Path to save the summary CSV

    Returns:
        pd.DataFrame: Summary of hit expansion results
    """
    with open(reconstruction_results_path, 'rb') as f:
        results = pickle.load(f)

    print(f"\n{'='*60}")
    print("STEP 3: ANALYZING RESULTS")
    print(f"{'='*60}")

    summary_data = []
    for i, df in enumerate(results):
        if df is None or len(df) == 0:
            continue

        # Get the top analog for this hit
        top_analog = df.iloc[0]

        summary_data.append({
            'hit_number': i + 1,
            'target_smiles': top_analog['target'],
            'top_analog_smiles': top_analog['smiles'],
            'similarity_score': top_analog['score'],
            'scaffold_similarity': top_analog.get('scf_sim', None),
            'pharmacophore_similarity': top_analog.get('pharm2d_sim', None),
            'rdkit_similarity': top_analog.get('rdkit_sim', None),
            'num_synthesis_steps': top_analog['num_steps'],
            'num_analogs_found': len(df)
        })

    summary_df = pd.DataFrame(summary_data)
    summary_df.to_csv(output_csv_path, index=False)

    print(f"\nFound analogs for {len(summary_data)} hit molecules")
    print(f"Average number of analogs per hit: {summary_df['num_analogs_found'].mean():.2f}")
    print(f"Average similarity score: {summary_df['similarity_score'].mean():.4f}")
    print(f"Average synthesis steps: {summary_df['num_synthesis_steps'].mean():.2f}")
    print(f"\nSummary saved to {output_csv_path}")
    print(f"{'='*60}\n")

    return summary_df


def main():
    parser = argparse.ArgumentParser(description="Hit Expansion Example using SynLlama")
    parser.add_argument(
        "--model_path",
        type=str,
        required=True,
        help="Path to the trained SynLlama model (e.g., synllama-data/inference/model/SynLlama-1B-2M-91rxns)"
    )
    parser.add_argument(
        "--hit_smiles_file",
        type=str,
        required=True,
        help="Path to .smi file containing hit molecules (one SMILES per line)"
    )
    parser.add_argument(
        "--embedding_path",
        type=str,
        required=True,
        help="Path to reaction embeddings (e.g., synllama-data/inference/reconstruction/91rxns/rxn_embeddings)"
    )
    parser.add_argument(
        "--output_folder",
        type=str,
        default="./hit_expansion_results",
        help="Folder to save all results"
    )
    parser.add_argument(
        "--k",
        type=int,
        default=10,
        help="Number of top similar building blocks to consider (default: 10)"
    )
    parser.add_argument(
        "--n_stacks",
        type=int,
        default=50,
        help="Number of synthesis stacks to maintain (default: 50)"
    )
    parser.add_argument(
        "--sample_mode",
        type=str,
        default="greedy",
        choices=["greedy", "frugal", "frozen_only", "low_only", "medium_only", "high_only"],
        help="Sampling mode for LLM inference"
    )

    args = parser.parse_args()

    # Create output folder
    os.makedirs(args.output_folder, exist_ok=True)

    # Step 1: Run LLM inference
    llm_results_path = os.path.join(args.output_folder, "llm_inference_results.pkl")
    run_llm_inference(
        args.model_path,
        args.hit_smiles_file,
        llm_results_path,
        args.sample_mode
    )

    # Step 2: Run Enamine reconstruction to find analogs
    reconstruction_results_path = run_enamine_reconstruction(
        llm_results_path,
        args.embedding_path,
        k=args.k,
        n_stacks=args.n_stacks
    )

    # Step 3: Analyze results
    summary_csv_path = os.path.join(args.output_folder, "hit_expansion_summary.csv")
    analyze_hit_expansion_results(reconstruction_results_path, summary_csv_path)

    print("\n" + "="*60)
    print("HIT EXPANSION COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f"All results saved in: {args.output_folder}")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
