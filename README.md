# ATLAS_V2

## Reproduction

Run the notebooks in this order:

1. `src/0_setup_revised.ipynb`
2. `src/01_data_preparation_revised.ipynb`
3. `src/02_feature_extraction_revised (1).ipynb`
4. `src/03_training_evaluation_revised_(1).ipynb`
5. Run `src/04_xai_pes_revised.ipynb` for the MLP + PES attribution analysis.
6. Run `src/04_xai_figures_revised (1).ipynb` for the MLP + PESD attribution analysis.
7. `src/05_publication_figures (1).ipynb`

The training and XAI notebooks use Google Drive paths configured in
`configs/config.yaml`. Update `project_root`, `data_processed`, `results`,
`models`, and `figures` before execution.

## Review-fix checks

After the notebooks have generated the result tables:

```bash
python3 tools/verify_reviewer_fixes.py
```

The checker verifies 270 configuration/seed runs, ten seeds, 1,961 test GO
terms, 671 terms with no positive test example, and ten seeds for every
matched Dynamic-feature comparison.