# Example script to demonstrate a simple chemical reaction
# using RDKit directly, with inputs loaded from CSV files.

from rdkit import Chem
from rdkit.Chem import AllChem
import csv
import sys # For exiting the script

# Define file paths for input CSVs
building_blocks_file = "examples/building_blocks.csv"
reaction_rules_file = "examples/reaction_rules.csv"

# Initialize variables for reactants and reaction rule
reactant1_smiles, reactant2_smiles = None, None
reactant1_mol, reactant2_mol = None, None
reaction_smarts_from_csv = None
reactants_loaded = False
reaction_rule_loaded = False

# Load Reactants from CSV
try:
    with open(building_blocks_file, mode='r', newline='') as bbf:
        reader = csv.DictReader(bbf)
        reactants_data = list(reader) # Read all reactants
        if len(reactants_data) >= 2:
            # Using first two reactants from the CSV file
            reactant1_name = reactants_data[0]['name']
            reactant1_smiles = reactants_data[0]['smiles']
            reactant2_name = reactants_data[1]['name']
            reactant2_smiles = reactants_data[1]['smiles']
            reactants_loaded = True
            print(f"Loaded reactants from {building_blocks_file}:")
            print(f"  Reactant 1 ({reactant1_name}): {reactant1_smiles}")
            print(f"  Reactant 2 ({reactant2_name}): {reactant2_smiles}")
        else:
            print(f"Error: Not enough reactants found in {building_blocks_file}. Expected at least 2.")
except FileNotFoundError:
    print(f"Error: Building blocks file not found at {building_blocks_file}")
except Exception as e:
    print(f"Error reading {building_blocks_file}: {e}")

# Load Reaction Rule from CSV
try:
    with open(reaction_rules_file, mode='r', newline='') as rrf:
        reader = csv.DictReader(rrf)
        first_rule = next(reader, None) # Get the first rule
        if first_rule:
            rule_name = first_rule['name']
            reaction_smarts_from_csv = first_rule['smarts']
            reaction_rule_loaded = True
            print(f"\nLoaded reaction rule from {reaction_rules_file}:")
            print(f"  Rule ({rule_name}): {reaction_smarts_from_csv}")
        else:
            print(f"Error: No reaction rules found in {reaction_rules_file}.")
except FileNotFoundError:
    print(f"Error: Reaction rules file not found at {reaction_rules_file}")
except Exception as e:
    print(f"Error reading {reaction_rules_file}: {e}")

# Proceed only if reactants and reaction rule were loaded successfully
if reactants_loaded and reaction_rule_loaded:
    # Create RDKit Mol objects from SMILES
    reactant1_mol = Chem.MolFromSmiles(reactant1_smiles)
    reactant2_mol = Chem.MolFromSmiles(reactant2_smiles)

    # Check if RDKit Mol objects were successfully created
    if not reactant1_mol or not reactant2_mol:
        print("\nError: Could not create RDKit Mol objects from loaded SMILES.")
        print("Please ensure SMILES in CSV are valid.")
        sys.exit()

    # Create an RDKit reaction object from the SMARTS string
    chlorination_reaction = AllChem.ReactionFromSmarts(reaction_smarts_from_csv)
    if not chlorination_reaction:
        print("\nError: Could not create RDKit reaction from loaded SMARTS.")
        print("Please ensure SMARTS in CSV is valid.")
        sys.exit()

    print(f"\nReaction SMARTS (from {reaction_rules_file}): {reaction_smarts_from_csv}")

    # Run the reaction
    # The RunReactants method takes a tuple of reactant RDKit Mol objects.
    # It returns a tuple of product sets, where each set is a tuple of product RDKit Mol objects.
    print("\nRunning reaction...")
    products = chlorination_reaction.RunReactants((reactant1_mol, reactant2_mol))

    # Display the products
    # Iterate through the tuple of product sets and then through RDKit Mol objects in each set.
    print("\nProducts of the reaction:")
    if products:
        for i, product_set in enumerate(products):
            print(f"  Product set {i+1}:")
            for j, mol in enumerate(product_set):
                # Convert RDKit Mol object to SMILES string for display
                product_smiles = Chem.MolToSmiles(mol)
                print(f"    Molecule {j+1}: {product_smiles}")
    else:
        print("  No products were formed for this reaction.")
else:
    print("\nSkipping reaction execution due to errors in loading input files.")

print("\nExample script finished.")
