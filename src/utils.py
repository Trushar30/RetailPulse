"""
utils.py - Common helper functions used across the project.

Handles things like setting plot styles, formatting numbers,
and other small utilities that I kept needing in multiple places.
"""

import matplotlib.pyplot as plt
import seaborn as sns
import warnings
import os

# suppress warnings in notebooks — keeps output clean
warnings.filterwarnings('ignore')


def set_plot_style():
    """
    Sets a consistent, clean plotting style for all our charts.
    I went with a minimal look — white background, no gridlines on top.
    """
    plt.rcParams.update({
        'figure.figsize': (12, 6),
        'figure.dpi': 100,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'axes.titlesize': 14,
        'axes.titleweight': 'bold',
        'axes.labelsize': 11,
        'xtick.labelsize': 10,
        'ytick.labelsize': 10,
        'legend.fontsize': 10,
        'font.family': 'sans-serif',
        'axes.grid': True,
        'grid.alpha': 0.3,
        'grid.linestyle': '--',
    })
    sns.set_palette("husl")


def format_currency(value):
    """Formats a number as currency string (e.g., $1,234.56)"""
    if abs(value) >= 1_000_000:
        return f"${value/1_000_000:.1f}M"
    elif abs(value) >= 1_000:
        return f"${value/1_000:.1f}K"
    else:
        return f"${value:.2f}"


def format_number(value):
    """Formats large numbers with K/M suffix"""
    if abs(value) >= 1_000_000:
        return f"{value/1_000_000:.1f}M"
    elif abs(value) >= 1_000:
        return f"{value/1_000:.1f}K"
    else:
        return f"{value:,.0f}"


def format_pct(value):
    """Formats a decimal as percentage string"""
    return f"{value * 100:.1f}%"


def ensure_dir(path):
    """Creates directory if it doesn't exist — used for saving outputs"""
    os.makedirs(path, exist_ok=True)
    return path


def save_figure(fig, filename, folder='reports/figures'):
    """
    Saves a matplotlib figure to the reports folder.
    Creates the folder if needed.
    """
    ensure_dir(folder)
    filepath = os.path.join(folder, filename)
    fig.savefig(filepath, bbox_inches='tight', dpi=150, facecolor='white')
    print(f"  -> Figure saved: {filepath}")
    return filepath


def print_section(title):
    """Prints a formatted section header — makes notebook output easier to scan"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}\n")


def print_metric(name, value, target=None):
    """Prints a metric with optional target comparison"""
    status = ""
    if target is not None:
        if value <= target:
            status = " ✓ (meets target)"
        else:
            status = " ✗ (above target)"
    print(f"  {name}: {value:.4f}{status}")
