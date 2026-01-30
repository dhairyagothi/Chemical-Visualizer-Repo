"""
Matplotlib Charts for Desktop Application
Embeddable chart widgets using Matplotlib.
"""
import matplotlib
matplotlib.use('Qt5Agg')

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np


class MplCanvas(FigureCanvas):
    """Base Matplotlib canvas for embedding in PyQt5."""
    
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='white')
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        
        # Modern styling
        self.fig.tight_layout(pad=3.0)
        self.axes.set_facecolor('#fafafa')
        self.axes.spines['top'].set_visible(False)
        self.axes.spines['right'].set_visible(False)
        self.axes.spines['left'].set_color('#e0e0e0')
        self.axes.spines['bottom'].set_color('#e0e0e0')
        self.axes.tick_params(colors='#666666')


class PieChart(MplCanvas):
    """Pie/Doughnut chart for type distribution."""
    
    def __init__(self, parent=None, width=5, height=4):
        super().__init__(parent, width, height)
    
    def plot(self, data: dict, title: str = "Equipment Distribution"):
        """Plot pie chart with given data."""
        self.axes.clear()
        
        if not data:
            self.axes.text(0.5, 0.5, 'No data available', 
                          ha='center', va='center', fontsize=12, color='#888888')
            self.draw()
            return
        
        labels = list(data.keys())
        sizes = list(data.values())
        
        # Color palette
        colors = ['#3b82f6', '#10b981', '#f97316', '#8b5cf6', '#ec4899', '#06b6d4']
        
        # Create doughnut chart
        wedges, texts, autotexts = self.axes.pie(
            sizes, 
            labels=labels, 
            autopct='%1.1f%%',
            startangle=90,
            colors=colors[:len(labels)],
            pctdistance=0.75,
            wedgeprops=dict(width=0.5, edgecolor='white')
        )
        
        # Style text
        for text in texts:
            text.set_fontsize(10)
            text.set_color('#374151')
        
        for autotext in autotexts:
            autotext.set_fontsize(9)
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        self.axes.set_title(title, fontsize=14, fontweight='bold', color='#1f2937', pad=20)
        self.fig.tight_layout()
        self.draw()


class BarChart(MplCanvas):
    """Bar chart for comparing values."""
    
    def __init__(self, parent=None, width=6, height=4):
        super().__init__(parent, width, height)
    
    def plot_count(self, data: dict, title: str = "Equipment Count by Type"):
        """Plot bar chart showing counts."""
        self.axes.clear()
        
        if not data:
            self.axes.text(0.5, 0.5, 'No data available', 
                          ha='center', va='center', fontsize=12, color='#888888')
            self.draw()
            return
        
        labels = list(data.keys())
        values = list(data.values())
        
        colors = ['#3b82f6', '#10b981', '#f97316', '#8b5cf6', '#ec4899', '#06b6d4']
        
        x = np.arange(len(labels))
        bars = self.axes.bar(x, values, color=colors[:len(labels)], 
                             width=0.6, edgecolor='white', linewidth=1)
        
        self.axes.set_xticks(x)
        self.axes.set_xticklabels(labels, fontsize=10, color='#374151')
        self.axes.set_ylabel('Count', fontsize=11, color='#374151')
        self.axes.set_title(title, fontsize=14, fontweight='bold', color='#1f2937', pad=15)
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            height = bar.get_height()
            self.axes.text(bar.get_x() + bar.get_width()/2., height,
                          f'{int(value)}',
                          ha='center', va='bottom', fontsize=10, fontweight='bold',
                          color='#374151')
        
        # Grid
        self.axes.yaxis.grid(True, linestyle='--', alpha=0.3)
        self.axes.set_axisbelow(True)
        
        self.fig.tight_layout()
        self.draw()
    
    def plot_parameters(self, data: dict, title: str = "Average Parameters by Type"):
        """Plot grouped bar chart for parameters."""
        self.axes.clear()
        
        if not data:
            self.axes.text(0.5, 0.5, 'No data available', 
                          ha='center', va='center', fontsize=12, color='#888888')
            self.draw()
            return
        
        labels = list(data.keys())
        
        # Extract parameters
        flowrates = [data[t].get('avg_flowrate', 0) or 0 for t in labels]
        pressures = [data[t].get('avg_pressure', 0) or 0 for t in labels]
        temperatures = [data[t].get('avg_temperature', 0) or 0 for t in labels]
        
        x = np.arange(len(labels))
        width = 0.25
        
        bars1 = self.axes.bar(x - width, flowrates, width, label='Flowrate', color='#3b82f6')
        bars2 = self.axes.bar(x, pressures, width, label='Pressure', color='#10b981')
        bars3 = self.axes.bar(x + width, temperatures, width, label='Temperature', color='#f97316')
        
        self.axes.set_xticks(x)
        self.axes.set_xticklabels(labels, fontsize=9, color='#374151')
        self.axes.set_ylabel('Value', fontsize=11, color='#374151')
        self.axes.set_title(title, fontsize=14, fontweight='bold', color='#1f2937', pad=15)
        self.axes.legend(loc='upper right', framealpha=0.9, fontsize=9)
        
        # Grid
        self.axes.yaxis.grid(True, linestyle='--', alpha=0.3)
        self.axes.set_axisbelow(True)
        
        self.fig.tight_layout()
        self.draw()


class LineChart(MplCanvas):
    """Line chart for trend visualization."""
    
    def __init__(self, parent=None, width=6, height=4):
        super().__init__(parent, width, height)
    
    def plot(self, x_data, y_data, title: str = "Trend", 
             x_label: str = "X", y_label: str = "Y"):
        """Plot line chart."""
        self.axes.clear()
        
        if not x_data or not y_data:
            self.axes.text(0.5, 0.5, 'No data available', 
                          ha='center', va='center', fontsize=12, color='#888888')
            self.draw()
            return
        
        self.axes.plot(x_data, y_data, marker='o', color='#3b82f6', 
                       linewidth=2, markersize=6, markerfacecolor='white',
                       markeredgewidth=2, markeredgecolor='#3b82f6')
        
        self.axes.fill_between(x_data, y_data, alpha=0.1, color='#3b82f6')
        
        self.axes.set_xlabel(x_label, fontsize=11, color='#374151')
        self.axes.set_ylabel(y_label, fontsize=11, color='#374151')
        self.axes.set_title(title, fontsize=14, fontweight='bold', color='#1f2937', pad=15)
        
        # Grid
        self.axes.grid(True, linestyle='--', alpha=0.3)
        self.axes.set_axisbelow(True)
        
        self.fig.tight_layout()
        self.draw()
