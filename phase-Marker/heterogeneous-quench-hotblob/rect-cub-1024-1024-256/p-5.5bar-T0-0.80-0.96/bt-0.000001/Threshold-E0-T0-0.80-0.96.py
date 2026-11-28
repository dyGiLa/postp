import os
import glob
import re

import numpy as np
import pandas as pd
from scipy.optimize import curve_fit
import matplotlib.pyplot as plt


############################################################
# FIT FUNCTION 1
# fixed Tc = 1
############################################################

def critical_fit_fixedTc(T0, A, gamma):
    return A / ((1.0 - T0) ** gamma)

############################################################
# FIT FUNCTION 2
# free Tc
############################################################

def critical_fit_freeTc(T0, A, Tc, gamma):
    return A / ((Tc - T0) ** gamma)

############################################################
# INITIAL GUESSES of FIT PARAMETERS
############################################################

initial_guess_fixed = [
    1.0,   # A
    1.0    # gamma
]

initial_guess_free = [
    1.0,   # A
    1.0,   # Tc
    1.0    # gamma
]



############################################################
# CONFIG
############################################################

ROOT_DIR = "/home/heidi/ReHD3/dyGiLa-project/project_462000960/heterogenouos-quench/rect-cub-1024-1024-256/p-5.5bar-T0-0.80-0.96/bt-0.000001"

CSV_DIR = os.path.join(
    ROOT_DIR,
    "BSucSeeding_Probability_CSV"
)

OUTPUT_PLOT = os.path.join(
    ROOT_DIR,
    "Threshold_E0_vs_T0.png"
)

OUTPUT_CSV = os.path.join(
    ROOT_DIR,
    "Threshold_E0_vs_T0.csv"
)

############################################################
# FIND ALL PROBABILITY CSV FILES
############################################################

pattern = os.path.join(
    CSV_DIR,
    "BSucSeedingProbability-T0-*.csv"
)

csv_files = sorted(glob.glob(pattern))

print("\nFound probability CSV files =", len(csv_files))

############################################################
# STORAGE
############################################################

T0_list = []
threshold_E0_list = []

############################################################
# PROCESS EACH CSV
############################################################

for csv_file in csv_files:

    print("\nProcessing:")
    print(csv_file)

    ########################################################
    # EXTRACT T0 FROM FILE NAME
    ########################################################

    # example:
    # BSucSeedingProbability-T0-0.84.csv

    filename = os.path.basename(csv_file)
    match = re.search(r"T0-(\d+\.\d+)",filename)

    if match is None:
        print("Cannot parse T0.")
        continue

    T0 = float(match.group(1))

    ########################################################
    # READ CSV
    ########################################################

    df = pd.read_csv(csv_file)
    print("df : ", df)
    
    if df.empty:
        print("Empty CSV.")
        continue

    ########################################################
    # SORT BY E0
    ########################################################

    df = df.sort_values(by="E0_value")
    print("df : ", df)    

    ########################################################
    # FIND THRESHOLD
    ########################################################

    # threshold =
    # smallest R_iniBlob with probability > 0

    positive_df = df[df["BSucSeedingProbability"] > 0]
    print("positive_df : ", positive_df)
    
    if len(positive_df) == 0:
        print("No nonzero probability found.")
        threshold_E0 = np.nan

    else:
        threshold_E0 = positive_df.iloc[0]["E0_value"]

    ########################################################
    # SAVE
    ########################################################

    T0_list.append(T0)
    threshold_E0_list.append(threshold_E0)

    ########################################################
    # PRINT
    ########################################################

    print(f"T0 = {T0:.2f}")
    print(f"threshold E0_value = {threshold_E0}")

print("T0_list: ", T0_list)
print("threshold_E0_list: ", threshold_E0_list)    
############################################################
# SAVE THRESHOLD CSV
############################################################

threshold_df = pd.DataFrame({
    "T0": T0_list,
    "Threshold_E0_value": threshold_E0_list
})

threshold_df = threshold_df.sort_values(by="T0")
threshold_df.to_csv(OUTPUT_CSV, index=False)

print("\nSaved threshold CSV:")
print(OUTPUT_CSV)

############################################################
# PLOT
############################################################

fig, ax = plt.subplots(figsize=(10, 7))

############################################################
# SORT DATA
############################################################

sorted_pairs = sorted(
    zip(T0_list, threshold_E0_list),
    key=lambda x: x[0]
)

T0_fit = np.array([x[0] for x in sorted_pairs])
E0_fit = np.array([x[1] for x in sorted_pairs])

############################################################
# REMOVE NaN VALUES
############################################################

mask = ~np.isnan(E0_fit)

T0_fit = T0_fit[mask]
E0_fit = E0_fit[mask]

############################################################
# SCATTER POINTS
############################################################

ax.scatter(T0_fit, E0_fit, s=100, color='crimson', zorder=3,
    label='Measured E0-Thresholds from Sims.'
)

############################################################
# LABELS
############################################################

ax.set_xlabel(r'$T_0/T_c$', fontsize=22)
ax.set_ylabel(r'Injected Energy Threshold $E_0/eV$', fontsize=22)

ax.set_title(r'Threshold Injected $E_0$ vs. $T_0$ in $3.32\mu m$ Slab at $5.5$bar',
    fontsize=20, pad=18
)

############################################################
# GRID & TICKs & LEGEND & LAYOUT
############################################################

ax.minorticks_on()

ax.grid(True, which='major', linestyle='-', linewidth=0.8)
ax.grid(True, which='minor', linestyle=':', linewidth=0.5, color='gray')
ax.tick_params(axis='both', which='major', labelsize=16)
ax.legend(fontsize=14,loc='best')

fig.subplots_adjust(left=0.16, bottom=0.15, top=0.88)

############################################################
# SAVE FIGURE
############################################################

fig.savefig(OUTPUT_PLOT, dpi=300, pad_inches=0.02)

plt.close(fig)

print("\nSaved plot:")
print(OUTPUT_PLOT)
