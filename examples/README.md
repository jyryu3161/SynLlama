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
