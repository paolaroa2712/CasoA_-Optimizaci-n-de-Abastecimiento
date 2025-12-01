# metrics_visualization.py
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# Set up the visualization style
sns.set_style("whitegrid")
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'

# Create output directory
output_dir = "reports/figures"
Path(output_dir).mkdir(parents=True, exist_ok=True)

# Data
data = {
    "Métrica": [
        "Días de inventario", 
        "Nivel de servicio (%)", 
        "Costo de almacenamiento (M$)"
    ],
    "Antes": [2.1, 88, 2.1],
    "Después": [0.3, 95, 1.7],
    "Mejora (%)": [-85, 7, -19]
}

# Create DataFrame
df = pd.DataFrame(data)

# Create figure with two subplots
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 8))

# Color palette
colors_before = ["#1f77b4", "#1f77b4", "#1f77b4"]  # Blue
colors_after = ["#ff7f0e", "#ff7f0e", "#ff7f0e"]    # Orange
colors_improve = ["#2ca02c" if x > 0 else "#d62728" for x in df["Mejora (%)"]]

# Subplot 1: Before and After comparison
x = range(len(df))
width = 0.35

bars1 = ax1.bar([i - width/2 for i in x], df["Antes"], width, 
               label='Antes', color=colors_before)
bars2 = ax1.bar([i + width/2 for i in x], df["Después"], width, 
               label='Después', color=colors_after)

# Add value labels
def add_labels(bars, ax, offset=0.1):
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height + offset,
                f'{height:.1f}',
                ha='center', va='bottom', fontsize=10)

add_labels(bars1, ax1)
add_labels(bars2, ax1)

ax1.set_xticks(x)
ax1.set_xticklabels(df["Métrica"], rotation=45, ha='right')
ax1.legend()
ax1.set_title("Comparación de Métricas Clave\nAntes vs. Después de la Implementación", 
             fontsize=14, pad=20)
ax1.set_ylabel("Valor", fontsize=12)

# Subplot 2: Improvement
bars3 = ax2.bar(x, df["Mejora (%)"], color=colors_improve)

# Add value labels
for i, bar in enumerate(bars3):
    height = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width()/2., 
             height + (0.5 if height > 0 else -2),
             f'{height:+.1f}%',
             ha='center', va='bottom' if height > 0 else 'top',
             fontsize=10, 
             color='green' if height > 0 else 'red')

ax2.axhline(0, color='black', linewidth=0.8)
ax2.set_xticks(x)
ax2.set_xticklabels(df["Métrica"], rotation=45, ha='right')
ax2.set_title("Mejora Porcentual por Métrica", fontsize=14, pad=20)
ax2.set_ylabel("Cambio Porcentual (%)", fontsize=12)

# Add grid and adjust layout
ax1.grid(True, linestyle='--', alpha=0.7)
ax2.grid(True, linestyle='--', alpha=0.7)

plt.tight_layout()

# Save figure
output_path = f"{output_dir}/metricas_claves_optimizacion.png"
plt.savefig(output_path, dpi=300, bbox_inches='tight')
print(f"Visualización guardada en: {output_path}")

# Show plot
plt.show()