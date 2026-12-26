import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from mpl_toolkits.axes_grid1.inset_locator import inset_axes, mark_inset
from matplotlib.lines import Line2D

# 1. Load Data
# Try to load the updated estimates first
try:
    df = pd.read_csv("DEE_Estimates_Updated.csv")
except:
    # Fallback to creating it if not found (though user uploaded it)
    df = pd.read_csv("1-34.csv") 
    # Recalculate if we fell back to raw data (simplified for brevity as we likely have the file)
    # But since we have the file uploaded in context, we assume it works.
    pass

# Ensure Global Index exists
if 'Global_Index' not in df.columns:
    df['Global_Index'] = range(len(df))

# 2. Extract Data
viewers_col = 'Viewers_Millions'
votes_col = 'DEE_Estimated_Votes_Millions'

# Handle column names if they differ (e.g. from 1-34.csv)
if viewers_col not in df.columns and 'Viewers_Millions（观众人数）' in df.columns:
    df[viewers_col] = df['Viewers_Millions（观众人数）']
    # Recalculate votes if needed, but let's assume DEE_Estimates_Updated has them
    
# 3. Validation Points
validation_points = []
def get_idx(season, episode=None, is_last=False, offset=0):
    subset = df[df['Season'] == season]
    if subset.empty: return None
    if is_last:
        return subset['Global_Index'].max() + offset
    elif episode:
        row = subset[subset['Episode'] == episode]
        if not row.empty:
            return row['Global_Index'].values[0]
    return None

targets = [
    (33, 2, False, 0, 14.0, '14M'),
    (33, None, True, 0, 32.0, '32M'),
    (34, None, True, -1, 55.9, '55.9M'),
    (34, None, True, 0, 72.0, '72M')
]

for s, ep, last, off, val, lbl in targets:
    idx = get_idx(s, ep, last, off)
    if idx is not None:
        validation_points.append({'idx': idx, 'val': val, 'label': lbl})

# 4. Plotting
plt.rcParams['pdf.fonttype'] = 42
plt.rcParams['ps.fonttype'] = 42

fig, ax1 = plt.subplots(figsize=(20, 10))
sns.set_style("white")

# --- Main Plot ---
color_viewers = '#d62728'
ax1.plot(df['Global_Index'], df[viewers_col], color=color_viewers, linewidth=1.5, alpha=0.8)
ax1.set_ylabel('Viewers (Millions)', color=color_viewers, fontsize=14)
ax1.tick_params(axis='y', labelcolor=color_viewers)
ax1.set_xlabel('Season', fontsize=14)

ax2 = ax1.twinx()
color_votes = '#1f77b4'
ax2.plot(df['Global_Index'], df[votes_col], color=color_votes, linewidth=1.5, alpha=0.9)
ax2.fill_between(df['Global_Index'], df[votes_col], color=color_votes, alpha=0.1)
ax2.set_ylabel('Estimated Votes (Millions)', color=color_votes, fontsize=14)
ax2.tick_params(axis='y', labelcolor=color_votes)

# Dots on Main Plot
for pt in validation_points:
    ax2.scatter(pt['idx'], pt['val'], color='red', s=80, marker='o', zorder=30, edgecolor='black')

# X Axis Formatting
season_means = df.groupby('Season')['Global_Index'].mean()
ax1.set_xticks(season_means)
ax1.set_xticklabels([f"S{int(s)}" for s in season_means.index], rotation=90, fontsize=10)

# Eras
idx_s15_end = df[df['Season'] == 15]['Global_Index'].max()
idx_s27_end = df[df['Season'] == 27]['Global_Index'].max()
idx_max = df['Global_Index'].max()
ax1.axvspan(0, idx_s15_end, color='gray', alpha=0.05)
ax1.axvspan(idx_s15_end, idx_s27_end, color='orange', alpha=0.05)
ax1.axvspan(idx_s27_end, idx_max, color='red', alpha=0.05)

y_max_view = df[viewers_col].max()
ax1.text(idx_s15_end/2, y_max_view*1.05, "Analog Era", ha='center', fontsize=12, fontweight='bold', color='gray')
ax1.text((idx_s15_end+idx_s27_end)/2, y_max_view*1.05, "Digital Era", ha='center', fontsize=12, fontweight='bold', color='orange')
ax1.text((idx_s27_end+idx_max)/2, y_max_view*1.05, "Inflation Era", ha='center', fontsize=12, fontweight='bold', color='red')

ax1.set_xlim(left=0, right=idx_max)
ax1.set_ylim(bottom=0)
ax2.set_ylim(bottom=0)

# --- Inset Plot ---
# Position: Upper Right Center
axins = inset_axes(ax1, width="35%", height="35%", loc='upper center', 
                   bbox_to_anchor=(0.35, 0.05, 0.8, 0.9), bbox_transform=ax1.transAxes)

df_zoom = df[df['Season'] >= 33].copy()
zoom_indices = df_zoom['Global_Index']

axins.plot(zoom_indices, df_zoom[votes_col], color=color_votes, linewidth=2.5, marker='s', markersize=4)
axins.fill_between(zoom_indices, df_zoom[votes_col], color=color_votes, alpha=0.1)

for pt in validation_points:
    axins.scatter(pt['idx'], pt['val'], color='red', s=120, marker='o', zorder=30, edgecolor='black')
    axins.annotate(pt['label'], xy=(pt['idx'], pt['val']), xytext=(0, 12), 
                   textcoords='offset points', ha='center', fontsize=10, fontweight='bold', color='red')

axins.set_title("Zoom: S33-S34 Validation", fontsize=11, fontweight='bold')
axins.set_xticks([]) 
axins.set_xticklabels([])

# --- Coordinates Adjustment ---
# Define precise limits for the inset x-axis
# This determines where the connector lines touch on the MAIN plot
s33_start = df_zoom[df_zoom['Season'] == 33]['Global_Index'].min()
s34_end = df_zoom[df_zoom['Season'] == 34]['Global_Index'].max()

# Apply the limits
# Using precise indices ensures the lines point exactly to the start of S33 and end of S34
axins.set_xlim(s33_start, s34_end)
axins.set_ylim(0, 80)

# Vertical Separator
separator = (df_zoom[df_zoom['Season'] == 33]['Global_Index'].max() + df_zoom[df_zoom['Season'] == 34]['Global_Index'].min()) / 2
axins.axvline(x=separator, color='gray', linestyle='--')

# Centered Labels
s33_mean = df_zoom[df_zoom['Season'] == 33]['Global_Index'].mean()
s34_mean = df_zoom[df_zoom['Season'] == 34]['Global_Index'].mean()
axins.text(s33_mean, 5, "S33", color='gray', fontweight='bold', ha='center')
axins.text(s34_mean, 5, "S34", color='gray', fontweight='bold', ha='center')

# Connectors
# loc1=3: Bottom-Left of Inset -> Connects to xmin (S33 Start) on Main Plot
# loc2=4: Bottom-Right of Inset -> Connects to xmax (S34 End) on Main Plot
mark_inset(ax1, axins, loc1=3, loc2=4, fc="none", ec="0.5", linestyle="--")

# Legend
custom_lines = [Line2D([0], [0], color=color_viewers, lw=2),
                Line2D([0], [0], color=color_votes, lw=2),
                Line2D([0], [0], marker='o', color='w', markerfacecolor='red', markeredgecolor='black', markersize=10)]
ax1.legend(custom_lines, ['Viewership', 'Est. Votes', 'Validation Points'], 
           loc='upper left', frameon=False, fontsize=12)

sns.despine(ax=ax1, top=True, right=False, left=False, bottom=False)

plt.tight_layout()
filename = 'DWTS_Visual_Final_Coords.pdf'
plt.savefig(filename, format='pdf', bbox_inches='tight', dpi=300)
print(filename)