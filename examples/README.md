# Examples for synllama

This directory contains example scripts demonstrating the usage of the `synllama` library and related concepts.

## `example_reaction.py`

This script demonstrates a simple chemical reaction (methane chlorination) using RDKit directly.
It showcases:
- Reading reactant molecules from a CSV file (`building_blocks.csv`).
- Reading a reaction rule (SMARTS string) from another CSV file (`reaction_rules.csv`).
- Using RDKit to perform the reaction.
- Displaying the SMILES strings of the products.

### Data Files

*   **`building_blocks.csv`**: Defines the reactant molecules.
    *   Format: `name,smiles` (e.g., `methane,C`)
*   **`reaction_rules.csv`**: Defines the chemical reaction rules.
    *   Format: `name,smarts` (e.g., `chlorination,"[C:1]-[H].[Cl:2]-[Cl:3]>>[C:1]-[Cl:2].[H]-[Cl:3]"`)

The script `example_reaction.py` reads the first two entries from `building_blocks.csv` as reactants and the first entry from `reaction_rules.csv` as the reaction to perform.

## Running the Example

To run the example, ensure you have followed the installation instructions for the `synllama` project, have the necessary environment activated, and have RDKit installed.

You can then execute the Python script:

```bash
python examples/example_reaction.py
```

This will run the simple chemical reaction example, loading data from the CSV files, and print the SMILES strings of the reactants and products.

## `advanced_reaction_synthesis.py`

This script performs a multi-step chemical synthesis simulation. It starts with a set of initial building blocks and applies a series of reaction rules over a specified number of steps to generate novel molecules. The process involves random selection of reactions and reactants, and it tracks the lineage of each generated product back to the initial building blocks.

### Features:

*   Loads initial building blocks from a pickled `ReactantReactionMatrix` file (e.g., containing SMILES strings from the repository's datasets).
*   Loads reaction rules (SMARTS strings) from one or more text files.
*   Performs synthesis for a user-defined number of steps (`n_steps`).
*   Aims to generate a target number of unique final products (`num_target_products`).
*   Controls the number of reaction attempts per step (`max_attempts_per_step`).
*   Displays the full reaction lineage for each of the final generated products.

### Command-Line Arguments:

*   `--matrix_path`: Path to the reactant-reaction matrix pickle file (e.g., `data/91_rxns/processed/test/reaction_matrix_test.pkl`). Source of initial building blocks.
*   `--rule_files`: Space-separated list of paths to reaction rule template text files (e.g., `data/91_rxns/91_rxn_templates.txt data/115_rxns/115_rxn_templates.txt`).
*   `--n_steps`: Maximum number of reaction steps to perform (default: 3).
*   `--num_target_products`: Desired number of unique final products to generate (default: 5).
*   `--max_attempts_per_step`: Maximum number of random reaction attempts in each synthesis step (default: 1000).

### Running the Example:

Ensure your environment is set up with `synllama` and `rdkit`.

Example command (using default values, run from the repository root):
```bash
python examples/advanced_reaction_synthesis.py
```

To specify parameters:
```bash
python examples/advanced_reaction_synthesis.py \
    --matrix_path data/91_rxns/processed/test/reaction_matrix_test.pkl \
    --rule_files data/91_rxns/91_rxn_templates.txt data/115_rxns/115_rxn_templates.txt \
    --n_steps 4 \
    --num_target_products 10 \
    --max_attempts_per_step 2000
```

The script will print progress for each step and then display the lineage for each of the generated final products.
