# Simulation files for the GDP-L-fucose FBA analysis

This folder contains the workflow for the three GDP-L-fucose production simulations (Model-1, Model-2 and Model-3) of the *Kosakonia* sp. K12 genome-scale reconstruction. The notebook runs from the SBML model through to the flux tables listed below.

## Contents

| File | Description |
|---|---|
| `simulation_workflow.ipynb` | Workflow: model overview and the Model-1/2/3 FBA simulations. |
| `simulation_conditions.csv` | Simulation conditions, one row per model: strain background, medium, objective, growth and maintenance requirements, key numerical bounds, solver settings and objective value. |
| `reaction_bounds.csv` | Numerical lower and upper bounds for every constrained reaction in each model, including glucose, oxygen, gcd (`GLCDpp`) and citrate synthase (`CS`). |
| `input/The_model_of_strain_K12.xml` | SBML model (CarveMe v1.6.2 reconstruction; 3056 reactions, 1929 metabolites, 1530 genes). |
| `input/model-1-cave.tsv`, `model-2-cave.tsv`, `model-3-cave.tsv` | Flux exports from the CAVE web interface. |
| `outputs/` | Flux tables written by the notebook. |
| `requirements.txt` | Python dependencies. |

## Requirements and solver settings

Software versions: Python 3.13, COBRApy 0.32.1 (swiglpk 5.0.13), pandas 2.3.3 and numpy 2.5.5. The notebook prints the versions and the solver interface at run time. All linear programmes are solved with GLPK through COBRApy; the feasibility tolerance is set to 1e-9 and GLPK has no separate optimality tolerance parameter. The demand reaction `DM_gdpfuc_c` is added to the reconstruction and set as the maximised objective in every simulation.

## Strain background and growth conditions

All three simulations use the same wild-type K12 background and the same reaction set; no gene is deleted or added. The differences between models are imposed flux constraints only. The biomass reaction (`Growth`) is left at its model default lower bound of 0, so growth is not required in any simulation. ATP maintenance (`ATPM`) has its lower bound relaxed to 0. The medium is aerobic minimal glucose medium: `EX_glc__D_e` is capped at a lower bound of -7.16 mmol/gDW/h and `EX_o2_e`, `EX_nh4_e`, `EX_pi_e`, `EX_h2o_e`, `EX_h_e` and `EX_stfrnA_e` are opened to -1000..1000 mmol/gDW/h. Model-2 additionally enforces gcd (`GLCDpp`, glucose dehydrogenase with ubiquinone-8 as acceptor, periplasm; `orf02904 or orf02906 or orf03554`) at a lower bound of 2.0 mmol/gDW/h. Model-3 caps citrate synthase (`CS`, `gltA`) at an upper bound of 1.0 mmol/gDW/h.

## Running the workflow

From this folder:

```
python -m pip install -r requirements.txt
jupyter nbconvert --to notebook --execute simulation_workflow.ipynb --inplace
```

Alternatively, open `simulation_workflow.ipynb` and run all cells. The notebook writes its results to `outputs/`.

## Results

| Simulation | Objective (`DM_gdpfuc_c`) | Glucose uptake | O2 uptake | Additional constrained flux |
|---|---|---|---|---|
| Model-1 | 0.4410952084629738 | -7.16 | -6.382514001244626 | gcd (`GLCDpp`) 0 |
| Model-2 | 0.10350597609561746 | -7.16 | -6.332868525896417 | gcd (`GLCDpp`) 2.0 |
| Model-3 | 0.07760927743085914 | -1.3898305084744629 | -1.2377341659231802 | `CS` 1.0 |

All fluxes are in mmol/gDW/h. In the exported tables the glucose uptake is labelled `SK_glc__D_e`; the value is read from the exchange reaction `EX_glc__D_e` in the model.
