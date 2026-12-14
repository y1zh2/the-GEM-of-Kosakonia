import os
import shutil
import tempfile

import cobra
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_FILE = os.path.join(HERE, "The model of strain K12.xml")
OUT_FILE = os.path.join(HERE, "cs_knockdown.csv")

MEDIUM_EXCHANGES = ["EX_o2_e", "EX_nh4_e", "EX_pi_e", "EX_h2o_e", "EX_h_e", "EX_stfrnA_e"]


def load_model():
    tmpdir = tempfile.mkdtemp(prefix="cs_")
    tmp_model = os.path.join(tmpdir, "model.xml")
    shutil.copyfile(MODEL_FILE, tmp_model)
    model = cobra.io.read_sbml_model(tmp_model)
    shutil.rmtree(tmpdir, ignore_errors=True)
    return model


def rid(model, reaction_id):
    return reaction_id if reaction_id in model.reactions else "R_" + reaction_id


model = load_model()

for reaction_id in MEDIUM_EXCHANGES:
    model.reactions.get_by_id(rid(model, reaction_id)).bounds = (-1000.0, 1000.0)

model.reactions.get_by_id(rid(model, "ATPM")).lower_bound = 0.0

metabolite = model.metabolites.get_by_id("gdpfuc_c")
demand = cobra.Reaction("DM_gdpfuc_c")
demand.add_metabolites({metabolite: -1})
demand.bounds = (0.0, 1000.0)
model.add_reactions([demand])

glucose = model.reactions.get_by_id(rid(model, "EX_glc__D_e"))
glucose.bounds = (-7.16, 1000.0)

cs = model.reactions.get_by_id(rid(model, "CS"))

model.objective = demand
model.objective_direction = "max"

base_solution = model.optimize()
cs_reference = float(base_solution.fluxes[cs.id])

rows = []
for knockdown in range(0, 101, 5):
    cs_upper_bound = (1.0 - knockdown / 100.0) * cs_reference
    cs.upper_bound = cs_upper_bound
    solution = model.optimize()
    glucose_uptake = -solution.fluxes[glucose.id]
    gdpfuc_flux = solution.fluxes[demand.id]
    rows.append({
        "cs_knockdown_percent": knockdown,
        "cs_remaining_percent": 100 - knockdown,
        "cs_upper_bound": cs_upper_bound,
        "glucose_uptake": glucose_uptake,
        "gdpfuc_flux": gdpfuc_flux,
        "product_yield": gdpfuc_flux / glucose_uptake if glucose_uptake > 1e-9 else np.nan,
    })

try:
    pd.DataFrame(rows).to_csv(OUT_FILE, index=False, encoding="utf-8-sig")
except PermissionError:
    pd.DataFrame(rows).to_csv(os.path.join(HERE, "cs_knockdown_clean.csv"), index=False, encoding="utf-8-sig")
