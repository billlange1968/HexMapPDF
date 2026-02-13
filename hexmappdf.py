# Requires matplotlib

import turtle
import math
import os

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.backends.backend_pdf import PdfPages

# Store all hex cells and current selection
hex_cells = []
selected_cell = [None]


def point_in_hex(px, py, cx, cy, size):
    """Check if point (px, py) is inside a regular hexagon centered at (cx, cy)."""
    dx = abs(px - cx)
    dy = abs(py - cy)
    h = size * math.sqrt(3) / 2  # apothem
    if dx > size or dy > h:
        return False
    return h * dx + size * 0.5 * dy <= size * h


def draw_hex(t, cx, cy, size, fill_color, outline_color="#0f3460", pen_size=2):
    """Draw a filled hexagon centered at (cx, cy)."""
    t.penup()
    t.goto(cx + size, cy)
    t.setheading(120)
    t.pendown()
    t.pencolor(outline_color)
    t.pensize(pen_size)
    t.fillcolor(fill_color)
    t.begin_fill()
    for _ in range(6):
        t.forward(size)
        t.left(60)
    t.end_fill()


def draw_status(label_t, text):
    """Draw a status bar at the bottom of the screen."""
    label_t.clear()
    label_t.penup()
    label_t.goto(0, -320)
    label_t.pencolor("#f7dc6f")
    label_t.write(text, align="center", font=("Consolas", 13, "bold"))


def draw_hex_grid(rows=5, cols=5, size=40):
    """Draw a clickable honeycomb hex grid."""
    screen = turtle.Screen()
    screen.title("Clickable Hex Map")
    screen.bgcolor("#1a1a2e")
    screen.setup(width=800, height=700)
    screen.tracer(0)

    t = turtle.Turtle()
    t.hideturtle()
    t.speed(0)

    label_t = turtle.Turtle()
    label_t.hideturtle()
    label_t.speed(0)

    # Color palette
    colors = [
        "#e94560", "#f5a623", "#f7dc6f", "#58d68d",
        "#3498db", "#8e44ad", "#e74c3c", "#1abc9c",
        "#e67e22", "#9b59b6", "#2ecc71", "#e91e63",
    ]

    # Hex geometry
    hex_h = size * math.sqrt(3)

    # Center the grid
    offset_x = -(cols * 1.5 * size) / 2 + size * 0.75
    offset_y = (rows * hex_h) / 2 + 20

    color_index = 0
    for row in range(rows):
        for col in range(cols):
            cx = offset_x + col * 1.5 * size
            cy = offset_y - row * hex_h
            if col % 2 == 1:
                cy -= hex_h / 2

            color = colors[color_index % len(colors)]
            draw_hex(t, cx, cy, size, fill_color=color)
            hex_cells.append({
                "cx": cx, "cy": cy,
                "row": row, "col": col,
                "color": color, "size": size,
            })
            color_index += 1

    draw_status(label_t, "Click any hexagon!")
    screen.update()

    # --- Click handler ---
    def on_click(x, y):
        clicked = None
        for cell in hex_cells:
            if point_in_hex(x, y, cell["cx"], cell["cy"], cell["size"]):
                clicked = cell
                break
        if clicked is None:
            return

        screen.tracer(0)

        # Restore previous selection to original color
        if selected_cell[0] is not None:
            prev = selected_cell[0]
            draw_hex(t, prev["cx"], prev["cy"], prev["size"],
                     fill_color=prev["color"])

        # Highlight clicked cell
        draw_hex(t, clicked["cx"], clicked["cy"], clicked["size"],
                 fill_color="#ffffff", outline_color="#e94560", pen_size=4)

        # Draw a marker dot at center
        t.penup()
        t.goto(clicked["cx"], clicked["cy"] - 5)
        t.pendown()
        t.pencolor("#e94560")
        t.fillcolor("#e94560")
        t.begin_fill()
        t.circle(5)
        t.end_fill()

        selected_cell[0] = clicked

        draw_status(
            label_t,
            f"Selected: Row {clicked['row']}, Col {clicked['col']}  "
            f"| Color: {clicked['color']}  "
            f"| Pos: ({clicked['cx']:.0f}, {clicked['cy']:.0f})"
        )
        screen.update()

    screen.onclick(on_click)
    screen.mainloop()


def hex_vertices(cx, cy, size):
    """Return the 6 vertices of a flat-top hexagon centered at (cx, cy)."""
    return [
        (cx + size * math.cos(math.radians(60 * i)),
         cy + size * math.sin(math.radians(60 * i)))
        for i in range(6)
    ]


def save_hex_pdf(filepath="hex_map.pdf", rows=5, cols=5, size=40):
    """Render the hex map to a PDF file using matplotlib."""
    colors = [
        "#e94560", "#f5a623", "#f7dc6f", "#58d68d",
        "#3498db", "#8e44ad", "#e74c3c", "#1abc9c",
        "#e67e22", "#9b59b6", "#2ecc71", "#e91e63",
    ]

    hex_h = size * math.sqrt(3)
    offset_x = -(cols * 1.5 * size) / 2 + size * 0.75
    offset_y = (rows * hex_h) / 2 + 20

    fig, ax = plt.subplots(figsize=(10, 9))
    fig.patch.set_facecolor("#1a1a2e")
    ax.set_facecolor("#1a1a2e")

    color_index = 0
    for row in range(rows):
        for col in range(cols):
            cx = offset_x + col * 1.5 * size
            cy = offset_y - row * hex_h
            if col % 2 == 1:
                cy -= hex_h / 2

            color = colors[color_index % len(colors)]
            verts = hex_vertices(cx, cy, size)
            hexagon = patches.Polygon(
                verts, closed=True,
                facecolor=color, edgecolor="#0f3460", linewidth=2
            )
            ax.add_patch(hexagon)

            # Row, Col label inside each cell
            ax.text(cx, cy, f"{row},{col}",
                    ha="center", va="center",
                    fontsize=7, color="#1a1a2e", fontweight="bold")

            color_index += 1

    # Title
    ax.text(
        (offset_x + (offset_x + (cols - 1) * 1.5 * size)) / 2,
        offset_y + hex_h * 0.9,
        "HEX MAP",
        ha="center", va="center",
        fontsize=24, color="#f7dc6f", fontweight="bold",
    )

    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.axis("off")
    plt.tight_layout()

    with PdfPages(filepath) as pdf:
        pdf.savefig(fig, facecolor=fig.get_facecolor())

    plt.close(fig)
    full_path = os.path.abspath(filepath)
    print(f"PDF saved to: {full_path}")
    return full_path


if __name__ == "__main__":
    save_hex_pdf()
    draw_hex_grid()
