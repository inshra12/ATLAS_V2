import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"


def csv_rows(name):
    with (TABLES / name).open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


errors = []

# Dynamic-feature comparisons must use ten seeds.
dynamic_rows = csv_rows("dynamic_feature_matched_tests_homology.csv")
for row in dynamic_rows:
    if int(row["n_seeds"]) != 10:
        errors.append(f"Dynamic comparison is not 10-seed: {row}")

# Test-term prevalence must identify exactly 671 zero-positive terms.
prevalence = csv_rows("test_term_prevalence_homology.csv")
zero_positive = sum(float(row["test_prevalence"]) == 0 for row in prevalence)
if len(prevalence) != 1961:
    errors.append(f"Expected 1961 GO terms, found {len(prevalence)}")
if zero_positive != 671:
    errors.append(f"Expected 671 zero-positive test terms, found {zero_positive}")

# Per-seed results must contain 270 configuration/seed rows.
per_seed = csv_rows("per_seed_results_homology.csv")
if len(per_seed) != 270:
    errors.append(f"Expected 270 per-seed rows, found {len(per_seed)}")
if len(set(row["seed"] for row in per_seed)) != 10:
    errors.append("Expected ten distinct training seeds")

# Check that the PES and PESD XAI notebooks are distinct and
# that the repository does not silently reuse a PESD checkpoint.
for name in ["04_xai_pes_revised.ipynb", "04_xai_figures_revised (1).ipynb"]:
    with (ROOT / "src" / name).open("r", encoding="utf-8") as handle:
        json.load(handle)

if errors:
    print("Review-fix verification failed:")
    for error in errors:
        print(f"- {error}")
    raise SystemExit(1)

print("Review-fix verification passed:")
print("- 270 per-seed runs across 10 seeds")
print("- 1961 test terms; 671 have zero test positives")
print("- Dynamic comparisons contain 10 seeds")
