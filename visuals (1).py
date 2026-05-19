# ui/visuals.py - SIMPLIFIED VERSION

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib
matplotlib.use("TkAgg")

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import csv
from datetime import datetime
import numpy as np


class ChartWindow(tk.Toplevel):
    def __init__(self, parent, data_source):
        super().__init__(parent)

        self.title("Live Gait Analyzer Using Mobile Camera")
        self.geometry("1300x800")
        self.configure(bg="#0a0a0a")

        self.data_source = data_source
        self.updating = True
        self.max_points = 100

        # Top toolbar
        toolbar = tk.Frame(self, bg="#1a1a1a", height=40)
        toolbar.pack(fill="x")
        toolbar.pack_propagate(False)

        tk.Label(toolbar, text="📊 LIVE GAIT ANALYSIS", 
                fg="#00cc88", bg="#1a1a1a",
                font=("Segoe UI", 11, "bold")).pack(side="left", padx=20)

        # Auto-scale checkbox
        self.auto_scale_var = tk.BooleanVar(value=True)
        tk.Checkbutton(toolbar, text="Auto-scale", variable=self.auto_scale_var,
                      bg="#1a1a1a", fg="white", selectcolor="#2a2a2a",
                      command=self.toggle_autoscale).pack(side="right", padx=10)

        # Main container
        container = tk.Frame(self, bg="#0a0a0a")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        # Create figure
        self.fig = Figure(figsize=(14, 8), dpi=100, facecolor="#0a0a0a")
        
        # 2x2 Grid
        self.ax1 = self.fig.add_subplot(221)
        self.ax2 = self.fig.add_subplot(222)
        self.ax3 = self.fig.add_subplot(223)
        self.ax4 = self.fig.add_subplot(224)

        self._style_axes()
        self.canvas = FigureCanvasTkAgg(self.fig, master=container)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.update_chart()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def _style_axes(self):
        """Apply professional dark theme to axes"""
        axes = [self.ax1, self.ax2, self.ax3, self.ax4]
        titles = [
            "KNEE ANGLES (°)", 
            "HIP ANGLES (°)",
            "STRIDE LENGTH (m)", 
            "CADENCE & SPEED"
        ]
        ylabels = ["Angle (°)", "Angle (°)", "Length (m)", "Value"]

        for ax, title, ylabel in zip(axes, titles, ylabels):
            ax.set_facecolor("#1a1a1a")
            ax.set_title(title, color="#00cc88", fontsize=11, fontweight='bold', pad=10)
            ax.set_xlabel("Time (s)", color="#888888", fontsize=9)
            ax.set_ylabel(ylabel, color="#888888", fontsize=9)
            ax.tick_params(colors="#888888", labelsize=8)
            ax.grid(True, alpha=0.2, linestyle='--', color='#444444')
            
            # Style spines
            for spine in ax.spines.values():
                spine.set_color('#333333')

    def toggle_autoscale(self):
        """Toggle auto-scaling on/off"""
        self.update_chart()

    def update_chart(self):
        """Live update chart data with auto-scaling"""
        if not self.updating:
            return

        try:
            data = self.data_source()
            
            if data and len(data) > 5:
                # Get last N points
                display_data = data[-self.max_points:] if len(data) > self.max_points else data
                times = [d.get('time', i) for i, d in enumerate(display_data)]
                
                # Clear axes
                for ax in [self.ax1, self.ax2, self.ax3, self.ax4]:
                    ax.clear()
                
                self._style_axes()

                # Plot 1: Knee Angles
                if times:
                    knee_l = [d.get('knee_l', 0) for d in display_data]
                    knee_r = [d.get('knee_r', 0) for d in display_data]
                    
                    line1 = self.ax1.plot(times, knee_l, color='#00ffaa', linewidth=2, label='Left Knee')[0]
                    line2 = self.ax1.plot(times, knee_r, color='#ffaa00', linewidth=2, label='Right Knee')[0]
                    
                    if self.auto_scale_var.get():
                        self.ax1.relim()
                        self.ax1.autoscale_view()
                    else:
                        self.ax1.set_ylim(0, 180)
                    
                    self.ax1.legend(handles=[line1, line2], loc='upper right', 
                                   facecolor='#1a1a1a', labelcolor='white', fontsize=8)

                    # Plot 2: Hip Angles
                    hip_l = [d.get('hip_l', 0) for d in display_data]
                    hip_r = [d.get('hip_r', 0) for d in display_data]
                    
                    line3 = self.ax2.plot(times, hip_l, color='#00ffaa', linewidth=2, label='Left Hip')[0]
                    line4 = self.ax2.plot(times, hip_r, color='#ffaa00', linewidth=2, label='Right Hip')[0]
                    
                    if self.auto_scale_var.get():
                        self.ax2.relim()
                        self.ax2.autoscale_view()
                    else:
                        self.ax2.set_ylim(0, 180)
                    
                    self.ax2.legend(handles=[line3, line4], loc='upper right',
                                   facecolor='#1a1a1a', labelcolor='white', fontsize=8)

                    # Plot 3: Stride Length
                    stride = [d.get('stride_length', 0) for d in display_data]
                    self.ax3.plot(times, stride, color='#aa88ff', linewidth=2, label='Stride Length')
                    
                    if self.auto_scale_var.get():
                        self.ax3.relim()
                        self.ax3.autoscale_view()
                    else:
                        max_stride = max(stride) if stride else 1
                        self.ax3.set_ylim(0, max(1, max_stride * 1.2))
                    
                    self.ax3.legend(loc='upper right', facecolor='#1a1a1a', 
                                   labelcolor='white', fontsize=8)

                    # Plot 4: Cadence & Speed
                    cadence = [d.get('cadence', 0) for d in display_data]
                    speed = [d.get('walking_speed', 0) for d in display_data]
                    
                    line5 = self.ax4.plot(times, cadence, color='#ff6666', linewidth=2, label='Cadence')[0]
                    self.ax4.set_ylabel("Cadence (steps/min)", color="#888888", fontsize=9)
                    
                    # Create twin axis for speed
                    ax4b = self.ax4.twinx()
                    line6 = ax4b.plot(times, speed, color='#66ccff', linewidth=2, label='Speed')[0]
                    ax4b.set_ylabel("Speed (m/s)", color="#888888", fontsize=9)
                    ax4b.tick_params(colors="#888888")
                    
                    if self.auto_scale_var.get():
                        self.ax4.relim()
                        self.ax4.autoscale_view()
                        ax4b.relim()
                        ax4b.autoscale_view()
                    else:
                        self.ax4.set_ylim(0, 200)
                        ax4b.set_ylim(0, 3)
                    
                    # Combine legends
                    lines = [line5, line6]
                    labels = [l.get_label() for l in lines]
                    self.ax4.legend(lines, labels, loc='upper right', 
                                   facecolor='#1a1a1a', labelcolor='white', fontsize=8)

                self.canvas.draw()

        except Exception as e:
            print(f"Chart error: {e}")

        self.after(500, self.update_chart)

    def on_closing(self):
        self.updating = False
        self.destroy()


class DataTableWindow(tk.Toplevel):
    def __init__(self, parent, data_source):
        super().__init__(parent)

        self.title("Live Gait Analyzer - Real-Time Data Monitor")
        self.geometry("1400x700")
        self.configure(bg="#0a0a0a")

        self.data_source = data_source
        self.updating = True

        # Top toolbar
        toolbar = tk.Frame(self, bg="#1a1a1a", height=40)
        toolbar.pack(fill="x")

        tk.Label(toolbar, text="📋 REAL-TIME GAIT DATA", 
                fg="#00cc88", bg="#1a1a1a",
                font=("Segoe UI", 11, "bold")).pack(side="left", padx=20)

        tk.Button(toolbar, text="📥 Export CSV", 
                 command=self.export_csv,
                 bg="#2a2a2a", fg="white", padx=15).pack(side="right", padx=10)

        # Table
        container = tk.Frame(self, bg="#0a0a0a")
        container.pack(fill="both", expand=True, padx=20, pady=20)

        columns = ("Time (s)", "Knee L (°)", "Knee R (°)", "Hip L (°)", "Hip R (°)",
                   "Stride (m)", "Cadence", "Speed (m/s)", "Steps", "Phase")

        self.tree = ttk.Treeview(container, columns=columns, show="headings", height=20)
        
        # Configure column headings with units
        col_widths = [80, 70, 70, 70, 70, 80, 80, 80, 60, 100]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor='center')

        # Add scrollbar
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.update_table()
        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def update_table(self):
        if not self.updating:
            return

        try:
            data = self.data_source()
            
            if data and len(data) > 0:
                latest = data[-1]
                
                values = (
                    f"{latest.get('time', 0):.2f}",
                    f"{latest.get('knee_l', 0):.1f}",
                    f"{latest.get('knee_r', 0):.1f}",
                    f"{latest.get('hip_l', 0):.1f}",
                    f"{latest.get('hip_r', 0):.1f}",
                    f"{latest.get('stride_length', 0):.2f}",
                    f"{latest.get('cadence', 0):.1f}",
                    f"{latest.get('walking_speed', 0):.2f}",
                    str(latest.get('step_count', 0)),
                    latest.get('phase', '--')
                )
                
                self.tree.insert("", 0, values=values)
                
                if len(self.tree.get_children()) > 100:
                    self.tree.delete(self.tree.get_children()[-1])

        except Exception as e:
            print(f"Table error: {e}")

        self.after(1000, self.update_table)

    def export_csv(self):
        data = self.data_source()
        if not data:
            messagebox.showwarning("No Data", "No data to export!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")],
            initialfile=f"gait_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        
        if file_path:
            try:
                with open(file_path, 'w', newline='') as f:
                    writer = csv.DictWriter(f, fieldnames=data[0].keys())
                    writer.writeheader()
                    writer.writerows(data)
                messagebox.showinfo("Success", f"Exported to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def on_closing(self):
        self.updating = False
        self.destroy()