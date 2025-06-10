import argparse
import pickle
import random
from rdkit import Chem
from rdkit.Chem import AllChem
import os
import sys # Added for sys.path manipulation if necessary, and sys.exit
from synllama.chem.mol import Molecule # For loading from matrix.reactants
# from synllama.chem.reaction import Reaction # Less critical if using SMARTS txt files primarily
from synllama.chem.matrix import ReactantReactionMatrix # For loading matrix

def load_building_blocks(matrix_pkl_path: str) -> list[str]:
    """Loads building block SMILES from a ReactantReactionMatrix pickle file."""
    try:
        if not os.path.exists(matrix_pkl_path):
            print(f"Error: Matrix PKL file not found at {matrix_pkl_path}")
            return []

        # Commented out sys.path manipulation, assuming environment is correctly set up
        # current_script_dir = os.path.dirname(os.path.abspath(__file__))
        # synllama_parent_dir = os.path.abspath(os.path.join(current_script_dir, '..'))
        # original_sys_path = list(sys.path)
        # if synllama_parent_dir not in sys.path:
        #    sys.path.insert(0, synllama_parent_dir)

        matrix = ReactantReactionMatrix.load(matrix_pkl_path)
        building_block_smiles = [mol.smiles for mol in matrix.reactants]

        # sys.path = original_sys_path

        print(f"Loaded {len(building_block_smiles)} unique building block SMILES from {matrix_pkl_path} (after deduplication).")
        return list(set(building_block_smiles)) # Ensure uniqueness
    except Exception as e:
        print(f"Error loading building blocks from {matrix_pkl_path}: {e}")
        if isinstance(e, pickle.UnpicklingError) or isinstance(e, ModuleNotFoundError) or isinstance(e, AttributeError):
            print("This might be due to an environment mismatch or missing classes for unpickling.")
            print("Ensure that the synllama library and its dependencies are correctly installed and accessible in your PYTHONPATH.")
        return []

def load_reaction_rules(rule_files: list[str]) -> list[tuple[str, Chem.rdChemReactions.ChemicalReaction]]:
    """Loads reaction SMARTS from text files and returns them as (SMARTS, RDKit reaction) tuples."""
    all_smarts_set = set()
    for rule_file in rule_files:
        try:
            if not os.path.exists(rule_file):
                print(f"Warning: Reaction rule file not found: {rule_file}")
                continue
            with open(rule_file, 'r') as f:
                for line in f:
                    smarts = line.strip()
                    if smarts and not smarts.startswith("#"):
                        all_smarts_set.add(smarts)
        except Exception as e:
            print(f"Error reading or processing file {rule_file}: {e}")

    reactions_with_smarts = []
    for smarts in all_smarts_set:
        try:
            rxn = AllChem.ReactionFromSmarts(smarts)
            if rxn.GetNumReactantTemplates() > 0 and rxn.GetNumProductTemplates() > 0:
                 reactions_with_smarts.append((smarts, rxn))
            # else:
            #     print(f"Warning: Skipping SMARTS with 0 reactants or products: {smarts}")
        except Exception:
            # print(f"Warning: Could not parse SMARTS: {smarts}. Error: {e}")
            pass
    print(f"Loaded {len(reactions_with_smarts)} valid RDKit reaction objects from {len(all_smarts_set)} unique SMARTS strings.")
    return reactions_with_smarts

def run_synthesis(building_blocks_smiles: list[str],
                    reactions_with_smarts: list[tuple[str, Chem.rdChemReactions.ChemicalReaction]],
                    n_steps: int,
                    num_target_products: int,
                    max_reaction_attempts_per_step: int = 1000):
    """Performs multi-step reaction synthesis."""
    if not building_blocks_smiles:
        print("Error: No building blocks loaded. Aborting synthesis.")
        return [], []
    if not reactions_with_smarts:
        print("Error: No reaction rules loaded. Aborting synthesis.")
        return [], []

    available_molecules_smiles = set(building_blocks_smiles)
    current_molecules_pool = list(available_molecules_smiles)

    all_products_with_lineage = []
    # Structure: (product_smiles, step, tuple_of_reactant_smiles, reaction_smarts_string)

    final_products_pool = set()

    print(f"\nStarting synthesis with {len(current_molecules_pool)} initial molecules, {len(reactions_with_smarts)} rules, for {n_steps} steps, targeting {num_target_products} products.")

    total_steps_run = 0
    for step in range(1, n_steps + 1):
        total_steps_run = step
        print(f"--- Step {step} ---")
        generated_in_this_step_smiles = set()
        reactions_performed_count = 0
        actual_attempts_this_step = 0

        if not current_molecules_pool:
            print("  INFO: No molecules available in the pool to react. Stopping synthesis.")
            break

        if not reactions_with_smarts:
            print("  INFO: No reaction rules available. Stopping synthesis.")
            break

        # Threshold for breaking a step early if no reactions occur
        # At least 500 attempts, or 1/4 of total, whichever is larger, up to max_reaction_attempts_per_step
        unproductive_threshold_for_early_break = min(max(500, max_reaction_attempts_per_step // 4), max_reaction_attempts_per_step)


        for attempt_idx in range(max_reaction_attempts_per_step):
            actual_attempts_this_step = attempt_idx + 1
            selected_smarts, selected_rdkit_reaction = random.choice(reactions_with_smarts)
            num_reactants_required = selected_rdkit_reaction.GetNumReactantTemplates()

            if num_reactants_required == 0:
                continue

            if len(current_molecules_pool) < num_reactants_required:
                continue

            reactant_smiles_candidates = random.sample(current_molecules_pool, num_reactants_required)

            reactant_mols = []
            valid_reactants = True
            for smiles in reactant_smiles_candidates:
                mol = Chem.MolFromSmiles(smiles)
                if mol:
                    reactant_mols.append(mol)
                else:
                    valid_reactants = False
                    break
            if not valid_reactants:
                continue

            try:
                outcome = selected_rdkit_reaction.RunReactants(tuple(reactant_mols))
            except Exception:
                continue

            if outcome:
                for product_set in outcome:
                    for product_mol in product_set:
                        try:
                            Chem.SanitizeMol(product_mol)
                            product_smiles = Chem.MolToSmiles(product_mol, canonical=True)

                            if product_smiles and product_smiles not in available_molecules_smiles:
                                available_molecules_smiles.add(product_smiles)
                                generated_in_this_step_smiles.add(product_smiles)
                                final_products_pool.add(product_smiles)

                                all_products_with_lineage.append((
                                    product_smiles,
                                    step,
                                    tuple(sorted(reactant_smiles_candidates)),
                                    selected_smarts
                                ))
                                reactions_performed_count += 1

                            if len(final_products_pool) >= num_target_products:
                                break
                        except Exception:
                            pass
                    if len(final_products_pool) >= num_target_products:
                        break
            if len(final_products_pool) >= num_target_products:
                break

            # Early exit for this step if it's unproductive
            if attempt_idx >= unproductive_threshold_for_early_break and reactions_performed_count == 0:
                print(f"  INFO: Step {step} - No successful reactions after {actual_attempts_this_step} attempts. Breaking step early.")
                break

        # After the attempts loop for the current step:
        print(f"Step {step} summary: {len(generated_in_this_step_smiles)} new unique molecules generated from {reactions_performed_count} successful reactions in {actual_attempts_this_step} attempts.")
        print(f"Total unique molecules in pool: {len(available_molecules_smiles)}")
        print(f"Total final products generated so far: {len(final_products_pool)}")

        if generated_in_this_step_smiles:
            current_molecules_pool.extend(list(generated_in_this_step_smiles))
        # Only print warning if the step completed fully (or broke early) with no new products
        elif reactions_performed_count == 0:
             print(f"  WARNING: Step {step} concluded with no new products after {actual_attempts_this_step} attempts.")

        if len(final_products_pool) >= num_target_products:
            print(f"\nTarget number of products ({num_target_products}) reached.")
            break

    print(f"\nSynthesis finished. Generated {len(final_products_pool)} unique products over {total_steps_run} steps.")
    return list(final_products_pool), all_products_with_lineage

def display_lineage(product_smiles: str, all_products_with_lineage: list, initial_bbs: set[str], indent: str = ""):
    """Recursively displays the lineage of a product."""
    print(f"{indent}Product: {product_smiles}")
    if product_smiles in initial_bbs:
        print(f"{indent}  (Initial Building Block)")
        return

    found_reaction = False
    # Search in reverse to find the most recent formation of the product if multiple exist
    for p_s, p_step, p_reactants, p_rxn_smarts in reversed(all_products_with_lineage):
        if p_s == product_smiles:
            found_reaction = True
            print(f"{indent}  <= Step {p_step} via Rule: {p_rxn_smarts}")
            print(f"{indent}     Reactants: {', '.join(p_reactants)}")
            for reactant in p_reactants:
                # Avoid infinite recursion if a reactant is also a product in a cycle (though less likely with SMILES)
                # and the lineage list shows its own formation earlier.
                if reactant != product_smiles: # Basic cycle check
                    display_lineage(reactant, all_products_with_lineage, initial_bbs, indent + "       ")
            break

    if not found_reaction and product_smiles not in initial_bbs:
         print(f"{indent}  (Lineage details not found in the provided list. It might be an intermediate not directly requested or an issue in lineage tracking.)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Advanced Multi-Step Reaction Synthesis Script")

    repo_root_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))

    parser.add_argument("--matrix_path", type=str,
                        default=os.path.join(repo_root_path, "data/91_rxns/processed/test/reaction_matrix_test.pkl"),
                        help="Path to the reactant-reaction matrix pickle file for building blocks.")
    parser.add_argument("--rule_files", type=str, nargs='+',
                        default=[
                            os.path.join(repo_root_path, "data/91_rxns/91_rxn_templates.txt"),
                            os.path.join(repo_root_path, "data/115_rxns/115_rxn_templates.txt")
                        ],
                        help="List of paths to reaction rule template text files (SMARTS).")
    parser.add_argument("--n_steps", type=int, default=3, help="Maximum number of reaction steps.")
    parser.add_argument("--num_target_products", type=int, default=5, help="Desired number of unique final products.")
    parser.add_argument("--max_attempts_per_step", type=int, default=1000,
                        help="Max reaction attempts per synthesis step.")

    args = parser.parse_args()

    print("--- Advanced Reaction Synthesis ---")
    print(f"Building Block Matrix: {args.matrix_path}")
    print(f"Reaction Rule Files: {', '.join(args.rule_files)}")
    print(f"N Steps: {args.n_steps}, Target Products: {args.num_target_products}, Max Attempts/Step: {args.max_attempts_per_step}")

    initial_bbs_list = load_building_blocks(args.matrix_path)
    if not initial_bbs_list:
        print("Exiting due to failure in loading building blocks.")
        sys.exit(1) # Use sys.exit for clearer exit status

    reactions_with_smarts_list = load_reaction_rules(args.rule_files)
    if not reactions_with_smarts_list:
        print("Exiting due to failure in loading reaction rules.")
        sys.exit(1)

    final_product_smiles_list, full_lineage = run_synthesis(
        initial_bbs_list,
        reactions_with_smarts_list,
        args.n_steps,
        args.num_target_products,
        args.max_attempts_per_step
    )

    print("\n--- Synthesis Complete ---")
    if not final_product_smiles_list:
        print("No final products were generated that met the criteria.")
    else:
        print(f"Generated {len(final_product_smiles_list)} unique final products (actual number may be less than target if synthesis stopped early).")

        initial_bbs_set = set(initial_bbs_list) # For efficient lookup in display_lineage

        # Display lineage for a subset if too many, or all if few.
        # For now, displaying all.
        for i, product in enumerate(final_product_smiles_list):
            print(f"\nLineage for Final Product {i+1}:")
            display_lineage(product, full_lineage, initial_bbs_set)

    print("\n-----------------------------")
    print("Script finished.")
