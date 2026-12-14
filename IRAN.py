import tkinter as tk
import math
def draw_shining_iran_flag():
    root = tk.Tk()
    root.title("Iran Flag - Minimalist Radiant Edition")
    width = 1000
    height = 600
    root.geometry(f"{width}x{height+80}")
    root.resizable(False, False)
    canvas = tk.Canvas(root, width=width, height=height, bg="white", highlightthickness=0)
    canvas.pack()
    GREEN = "#006400"
    WHITE = "#ffffff"
    RED = "#b22222"
    GOLD_BRIGHT = "#FFD700"
    GOLD_DEEP = "#B8860B"
    SUN_RAY = "#FF8C00"
    canvas.create_rectangle(0, 0, width, height/3, fill=GREEN, outline="")
    canvas.create_rectangle(0, height/3, width, 2*height/3, fill=WHITE, outline="")
    canvas.create_rectangle(0, 2*height/3, width, height, fill=RED, outline="")
    cx, cy = width/2, height/2
    sun_radius = 75
    canvas.create_oval(cx - sun_radius, cy - sun_radius, 
                       cx + sun_radius, cy + sun_radius, 
                       fill=GOLD_BRIGHT, outline=GOLD_DEEP, width=3)
    for i in range(36):
        angle = math.radians(i * 10) 
        r_inner = sun_radius
        r_outer = sun_radius + (30 if i % 2 == 0 else 12)
        x1 = cx + r_inner * math.cos(angle)
        y1 = cy + r_inner * math.sin(angle)
        x2 = cx + r_outer * math.cos(angle)
        y2 = cy + r_outer * math.sin(angle) 
        line_width = 3 if i % 2 == 0 else 1
        canvas.create_line(x1, y1, x2, y2, fill=SUN_RAY, width=line_width)
    status_msg = "STATUS: MINIMALIST MASTERPIECE | DESIGN: RADIANT SUN | ERROR: ZERO"
    canvas.create_text(width/2, height + 40, text=status_msg,                  fill="#222222", font=("Segoe UI", 14, "bold"))
    root.mainloop()
draw_shining_iran_flag()
