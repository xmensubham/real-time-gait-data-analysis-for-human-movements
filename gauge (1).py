# ui/gauge.py

import tkinter as tk
import math


class GaugeTile(tk.Frame):
    """
    Clean circular gauge tile without alerts
    """
    def __init__(self, parent, title, units, min_val, max_val, show_alerts=False):
        super().__init__(parent, bg='#1e1e1e', bd=1, relief='solid')
        
        self.title = title
        self.units = units
        self.min_val = min_val
        self.max_val = max_val
        self.current_value = 0
        
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = tk.Label(self, text=title, fg='#888888', bg='#1e1e1e',
                               font=('Segoe UI', 9, 'bold'))
        title_label.pack(pady=(5,0))
        
        # Canvas for gauge
        self.canvas = tk.Canvas(self, width=130, height=130, 
                                bg='#1e1e1e', highlightthickness=0)
        self.canvas.pack(pady=2)
        
        # Digital readout with units
        readout_frame = tk.Frame(self, bg='#1e1e1e')
        readout_frame.pack()
        
        self.digital_label = tk.Label(readout_frame, text='0', 
                                      fg='#00ffcc', bg='#1e1e1e',
                                      font=('Segoe UI', 16, 'bold'))
        self.digital_label.pack(side='left')
        
        unit_label = tk.Label(readout_frame, text=units, fg='#888888',
                              bg='#1e1e1e', font=('Segoe UI', 9))
        unit_label.pack(side='left', padx=(2,0))
        
        # Range indicator (small)
        range_label = tk.Label(self, text=f"{min_val}-{max_val}", fg='#444444',
                               bg='#1e1e1e', font=('Segoe UI', 7))
        range_label.pack()
        
        # Draw gauge
        self.draw_gauge()
        
    def draw_gauge(self):
        """Draw the gauge background"""
        self.canvas.delete("gauge")
        
        center_x = 65
        center_y = 65
        radius = 50
        
        # Outer arc
        self.canvas.create_arc(center_x - radius, center_y - radius,
                              center_x + radius, center_y + radius,
                              start=0, extent=180,
                              outline='#333333', width=2, style='arc',
                              tags="gauge")
        
        # Tick marks at 30° intervals
        for i in range(0, 181, 30):
            angle = math.radians(i - 90)
            x1 = center_x + (radius - 8) * math.cos(angle)
            y1 = center_y + (radius - 8) * math.sin(angle)
            x2 = center_x + (radius - 2) * math.cos(angle)
            y2 = center_y + (radius - 2) * math.sin(angle)
            
            self.canvas.create_line(x1, y1, x2, y2,
                                   fill='#444444', width=1,
                                   tags="gauge")
        
        # Min/max labels
        self.canvas.create_text(center_x - radius - 5, center_y,
                               text=str(self.min_val), fill='#666666',
                               font=('Segoe UI', 7), anchor='e',
                               tags="gauge")
        self.canvas.create_text(center_x + radius + 5, center_y,
                               text=str(self.max_val), fill='#666666',
                               font=('Segoe UI', 7), anchor='w',
                               tags="gauge")
        
        # Center point
        self.canvas.create_oval(center_x - 4, center_y - 4,
                               center_x + 4, center_y + 4,
                               fill='#00ffcc', outline='#ffffff',
                               tags="gauge")
        
    def update_value(self, value):
        """Update gauge with new value"""
        try:
            self.current_value = float(value)
            
            # Clamp to range
            self.current_value = max(self.min_val, min(self.max_val, self.current_value))
            
            # Update digital display
            if self.units in ['°', '%']:
                self.digital_label.config(text=f"{self.current_value:.0f}")
            else:
                self.digital_label.config(text=f"{self.current_value:.1f}")
            
            # Draw needle
            self.draw_needle()
            
        except (ValueError, TypeError):
            self.digital_label.config(text="--")
            
    def draw_needle(self):
        """Draw the moving needle"""
        self.canvas.delete("needle")
        
        center_x = 65
        center_y = 65
        radius = 45
        
        # Calculate angle
        if self.max_val > self.min_val:
            normalized = (self.current_value - self.min_val) / (self.max_val - self.min_val)
            normalized = max(0, min(1, normalized))
            angle = math.radians(normalized * 180 - 90)
        else:
            angle = math.radians(-90)
        
        # Needle endpoint
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        
        # Draw needle
        self.canvas.create_line(center_x, center_y, x, y,
                               fill='#00ffcc', width=2,
                               tags="needle")
        
        # Needle base
        self.canvas.create_oval(center_x - 3, center_y - 3,
                               center_x + 3, center_y + 3,
                               fill='#00ffcc', outline='#ffffff',
                               tags="needle")