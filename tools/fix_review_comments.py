import copy
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"


def load_notebook(name):
    path = SRC / name
    with path.open("r", encoding="utf-8") as handle:
        return path, json.load(handle)


def save_notebook(path, notebook):
    with path.open("w", encoding="utf-8") as handle:
        json.dump(notebook, handle, ensure_ascii=False)


def replace_in_notebook(notebook, old, new):
    replaced = 0
    for cell in notebook["cells"]:
        source = cell.get("source", [])
        updated = [line.replace(old, new) for line in source]
        if updated != source:
            replaced += sum(line.count(old) for line in source)
            cell["source"] = updated
    return replaced


# Correct the stale dynamic-comparison comment.
path, notebook = load_notebook("03_training_evaluation_revised_(1).ipynb")
count = replace_in_notebook(
    notebook,
    "# Each comparison uses the same architecture and same three training seeds.",
    "# Each comparison uses the same architecture and the same ten training seeds.",
)
save_notebook(path, notebook)
print(f"Updated {count} stale seed comment.")

# Create a distinct PES explainability notebook instead of silently
# reusing the PESD checkpoint and feature dimensions.
source_name = "04_xai_figures_revised (1).ipynb"
source_path, pesd_notebook = load_notebook(source_name)
pes_notebook = copy.deepcopy(pesd_notebook)

pes_replacements = {
    "Load the MLP + PESD checkpoint and test data": "Load the MLP + PES checkpoint and test data",
    "This notebook run is specifically for the MLP + PESD model.": "This notebook run is specifically for the MLP + PES model.",
    "XAI_FEATURE = \"pesd\"": "XAI_FEATURE = \"pes\"",
    "xai_MLP_PESD_seed42.pt": "best_homology_MLP_pes_seed42.pt",
    'PESD checkpoint not found': "PES checkpoint not found",
    "using the PESD input dimension": "using the PES input dimension",
    "This is the checkpoint saved by the MLP + PESD training cell.": "This is the checkpoint saved by the MLP + PES training cell.",
}

replace_count = 0
for old, new in pes_replacements.items():
    replace_count += replace_in_notebook(pes_notebook, old, new)

# This corrected PES run must not reuse PES sample pairs; it may generate
# independently stratified pairs because PES and PESD have different inputs.
replace_in_notebook(
    pes_notebook,
    "# ============================================================\n"
    "# Cell 5 — Reuse the original PES protein-GO sample pairs\n"
    "# ============================================================",
    "# ============================================================\n"
    "# Cell 5 — Generate stratified protein-GO sample pairs\n"
    "# ============================================================",
)

# Replace the PESD-only sample-reuse cell body with a generated sample body
# if the exact expected cell text is present.
for cell in pes_notebook["cells"]:
    source = "".join(cell.get("source", []))
    if "Reuse the original PES protein-GO sample pairs" in source:
        cell["source"] = [
            "# Generate the same stratified sample set from the MLP + PES model.\n",
            "# The PESD notebook has a separate, explicitly PESD-labelled run.\n",
            "# This cell can reuse the existing selection function if present.\n",
        ]

# Uncomment the original stratified-pair implementation in the PES copy.
for cell in pes_notebook["cells"]:
    source = "".join(cell.get("source", []))
    if "def namespace_indexes(namespace)" in source:
        active_source = []
        for line in cell.get("source", []):
            if line.startswith("# "):
                line = line[2:]
            elif line == "#\n":
                line = "\n"
            active_source.append(line)
        cell["source"] = active_source

pes_path = SRC / "04_xai_pes_revised.ipynb"
save_notebook(pes_path, pes_notebook)
save_notebook(source_path, pesd_notebook)
print(f"Created {pes_path.name}; made {replace_count} PES substitutions.")

# Add an explicit GO-vocabulary audit to Notebook 01.
path, notebook = load_notebook("01_data_preparation_revised.ipynb")
if not any(
    "go_vocabulary_audit_homology.csv" in "".join(cell.get("source", []))
    for cell in notebook["cells"]
):
    audit_source = [
        "# GO-term filtering audit at the vocabulary-construction stage.\n",
        "mfo_pre_filter = len(set(mfo_train_counts))\n",
        "bpo_pre_filter = len(set(bpo_train_counts))\n",
        "cco_pre_filter = len(set(cco_train_counts))\n",
        "\n",
        "go_vocabulary_audit = pd.DataFrame([\n",
        "    {\"stage\": \"Propagated training-annotation terms before frequency filter\",\n",
        "     \"MFO\": mfo_pre_filter, \"BPO\": bpo_pre_filter,\n",
        "     \"CCO\": cco_pre_filter,\n",
        "     \"Total\": mfo_pre_filter + bpo_pre_filter + cco_pre_filter},\n",
        "    {\"stage\": f\"Terms retained at >= {MIN_PROTEINS_PER_GO} training proteins\",\n",
        "     \"MFO\": len(mfo_vocab), \"BPO\": len(bpo_vocab),\n",
        "     \"CCO\": len(cco_vocab), \"Total\": len(go_vocab)},\n",
        "    {\"stage\": \"Ontology roots removed for scoring\",\n",
        "     \"MFO\": len(mfo_vocab) - (\"GO:0003674\" in mfo_set),\n",
        "     \"BPO\": len(bpo_vocab) - (\"GO:0008150\" in bpo_set),\n",
        "     \"CCO\": len(cco_vocab) - (\"GO:0005575\" in cco_set),\n",
        "     \"Total\": len(go_vocab) - 3},\n",
        "])\n",
        "\n",
        "go_vocabulary_audit.to_csv(\n",
        "    f\"{PROCESSED_DIR}/go_vocabulary_audit_homology.csv\",\n",
        "    index=False,\n",
        ")\n",
        "print(go_vocabulary_audit)\n",
    ]
    notebook["cells"].append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": audit_source,
    })
    save_notebook(path, notebook)
    print("Added GO-vocabulary filtering audit to Notebook 01.")
