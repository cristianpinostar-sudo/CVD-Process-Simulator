import math
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Model constants
A = 27000
Ea = 50000
R = 8.314

# Dark theme
BG = "#1e1e1e"
PANEL = "#252526"
FG = "#d4d4d4"
MUTED = "#969696"
BLUE = "#569cd6"
GREEN = "#89d185"
RED = "#f48771"
ORANGE = "#ce9178"

FONT = ("Segoe UI", 10)
MONO = ("Consolas", 11)


# CVD model
def reaction_rate(T):
    return A * math.exp(-Ea / (R * T))


def deposition_rate(T, limit):
    return 1 / (1 / reaction_rate(T) + 1 / limit)


# Rotary knob
class Knob(tk.Frame):

    def __init__(self, parent, label, unit, low,
                 high, value, step, callback):

        super().__init__(parent, bg=PANEL, padx=5, pady=5)

        self.low = low
        self.high = high
        self.value = value
        self.step = step
        self.callback = callback

        tk.Label(
            self, text=label,
            bg=PANEL, fg=FG, font=FONT
        ).pack()

        self.dial = tk.Canvas(
            self, width=112, height=94,
            bg=PANEL, highlightthickness=0
        )
        self.dial.pack()

        self.dial.bind("<Button-1>", self.turn)
        self.dial.bind("<B1-Motion>", self.turn)
        self.dial.bind("<MouseWheel>", self.scroll)

        row = tk.Frame(self, bg=PANEL)
        row.pack()

        self.text = tk.StringVar()

        self.entry = tk.Entry(
            row,
            textvariable=self.text,
            width=7,
            justify="center",
            font=MONO,
            bg=BG,
            fg=FG,
            insertbackground=FG,
            relief="flat"
        )
        self.entry.pack(side="left", ipady=4)

        tk.Label(
            row, text=unit,
            bg=PANEL, fg=MUTED, font=FONT
        ).pack(side="left", padx=4)

        self.entry.bind("<Return>", self.commit)
        self.entry.bind("<FocusOut>", self.commit)

        self.error = tk.Label(
            self, bg=PANEL, fg=RED,
            font=("Segoe UI", 8)
        )
        self.error.pack()

        self.draw()

    def draw(self):

        c = self.dial
        c.delete("all")

        fraction = (
            (self.value - self.low) /
            (self.high - self.low)
        )

        c.create_arc(
            16, 3, 96, 83,
            start=225, extent=-270,
            style="arc",
            outline="#444444", width=5
        )

        if fraction > 0:
            c.create_arc(
                16, 3, 96, 83,
                start=225,
                extent=-270 * fraction,
                style="arc",
                outline=BLUE, width=5
            )

        c.create_oval(
            26, 13, 86, 73,
            fill="#333333",
            outline="#555555", width=2
        )

        angle = math.radians(225 - 270 * fraction)

        c.create_line(
            56, 43,
            56 + 23 * math.cos(angle),
            43 - 23 * math.sin(angle),
            fill=BLUE, width=4,
            capstyle="round"
        )

        c.create_text(
            56, 89,
            text=f"{self.low:g} - {self.high:g}",
            fill=MUTED,
            font=("Consolas", 8)
        )

        self.text.set(f"{self.value:g}")

    def set(self, value, notify=True):

        self.value = min(
            self.high, max(self.low, value)
        )

        self.error.config(text="")
        self.draw()

        if notify:
            self.callback()

    def turn(self, event):

        angle = math.degrees(
            math.atan2(43 - event.y, event.x - 56)
        ) % 360

        sweep = (225 - angle) % 360

        if sweep > 270:
            sweep = 270 if sweep < 315 else 0

        value = self.low + (
            self.high - self.low
        ) * sweep / 270

        value = round(value / self.step) * self.step

        self.set(round(value, 6))

    def scroll(self, event):

        direction = 1 if event.delta > 0 else -1

        self.set(
            round(self.value + direction * self.step, 6)
        )

        return "break"

    def commit(self, event=None):

        try:
            value = float(self.text.get())

            if not math.isfinite(value):
                raise ValueError

            if not self.low <= value <= self.high:
                raise ValueError

        except ValueError:

            self.text.set(f"{self.value:g}")

            self.error.config(
                text=f"Enter {self.low:g}-{self.high:g}"
            )
            return

        if value != self.value:
            self.set(value)
        else:
            self.error.config(text="")
            self.draw()


# Main window
root = tk.Tk()
root.title("CVD Process Simulator")
root.geometry("1100x680")
root.minsize(850, 480)
root.configure(bg=BG)

root.grid_columnconfigure(0, weight=1)
root.grid_rowconfigure(1, weight=1)


# Scrollbar styling
style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Dark.Vertical.TScrollbar",
    background="#454545",
    troughcolor=PANEL,
    bordercolor=PANEL,
    arrowcolor=MUTED,
    lightcolor="#454545",
    darkcolor="#454545",
    width=10
)

style.map(
    "Dark.Vertical.TScrollbar",
    background=[("active", "#606060")]
)


# Header
header = tk.Frame(root, bg=BG)

header.grid(
    row=0, column=0, sticky="ew",
    padx=20, pady=12
)

tk.Label(
    header,
    text="CVD Process Simulator",
    bg=BG, fg=FG,
    font=("Segoe UI Semibold", 23)
).pack(anchor="w")


# Main content
body = tk.Frame(root, bg=BG)

body.grid(
    row=1, column=0, sticky="nsew",
    padx=20, pady=(0, 20)
)

body.grid_columnconfigure(1, weight=1)
body.grid_rowconfigure(0, weight=1)


# Scrollable sidebar
sidebar = tk.Frame(body, bg=PANEL)

sidebar.grid(
    row=0, column=0,
    sticky="ns", padx=(0, 12)
)

sidebar.grid_rowconfigure(0, weight=1)

sidebar_canvas = tk.Canvas(
    sidebar,
    width=310,
    bg=PANEL,
    highlightthickness=0,
    yscrollincrement=18
)

sidebar_canvas.grid(
    row=0, column=0, sticky="ns"
)

scrollbar = ttk.Scrollbar(
    sidebar,
    orient="vertical",
    command=sidebar_canvas.yview,
    style="Dark.Vertical.TScrollbar"
)

scrollbar.grid(
    row=0, column=1, sticky="ns"
)

sidebar_canvas.configure(
    yscrollcommand=scrollbar.set
)

controls = tk.Frame(
    sidebar_canvas,
    bg=PANEL,
    padx=12,
    pady=12
)

sidebar_window = sidebar_canvas.create_window(
    (0, 0),
    window=controls,
    anchor="nw"
)


# Keep sidebar dimensions synchronized
def resize_sidebar(event=None):

    sidebar_canvas.configure(
        scrollregion=sidebar_canvas.bbox("all")
    )


def resize_sidebar_width(event):

    sidebar_canvas.itemconfigure(
        sidebar_window,
        width=event.width
    )

    resize_sidebar()


controls.bind("<Configure>", resize_sidebar)

sidebar_canvas.bind(
    "<Configure>",
    resize_sidebar_width
)


# Mouse-wheel scrolling inside sidebar
def scroll_sidebar(event):

    widget = event.widget

    while widget is not None:

        if widget == sidebar:

            sidebar_canvas.yview_scroll(
                -int(event.delta / 120),
                "units"
            )

            return "break"

        widget = getattr(widget, "master", None)


root.bind_all("<MouseWheel>", scroll_sidebar)


# Process parameters
tk.Label(
    controls,
    text="Process Parameters",
    bg=PANEL, fg=FG,
    font=("Segoe UI Semibold", 14)
).pack(anchor="w", pady=(0, 8))

knobs = tk.Frame(controls, bg=PANEL)
knobs.pack()


# Graph
fig = Figure(
    figsize=(6, 4),
    dpi=100,
    facecolor=BG
)

ax = fig.add_subplot(111)

canvas = FigureCanvasTkAgg(
    fig, master=body
)

canvas.get_tk_widget().configure(
    bg=BG,
    highlightthickness=0
)

canvas.get_tk_widget().grid(
    row=0, column=1,
    sticky="nsew"
)


# Update calculations and graph
def update():

    optimization.config(text="")

    T, limit, thickness, time = [
        k.value for k in inputs
    ]

    rate = deposition_rate(T, limit)
    required = thickness / rate
    achievable = rate * time

    rate_result.config(
        text=f"{rate:.2f} nm/min"
    )

    time_result.config(
        text=f"{required:.2f} min"
    )

    film_result.config(
        text=f"{achievable:.2f} nm"
    )

    ok = required <= time

    status_result.config(
        text="Target satisfied" if ok
        else "Target not satisfied",
        fg=GREEN if ok else RED
    )

    temperatures = list(range(600, 901))

    reaction_rates = [
        reaction_rate(t) for t in temperatures
    ]

    combined_rates = [
        deposition_rate(t, limit)
        for t in temperatures
    ]

    ax.clear()
    ax.set_facecolor(PANEL)

    ax.plot(
        temperatures,
        reaction_rates,
        color=BLUE,
        linewidth=2,
        label="Reaction kinetics"
    )

    ax.plot(
        temperatures,
        combined_rates,
        color=ORANGE,
        linewidth=2,
        label="Combined model"
    )

    ax.axhline(
        limit,
        color=RED,
        linestyle="--",
        label="Transport limit"
    )

    ax.axhline(
        thickness / time,
        color=GREEN,
        linestyle=":",
        label="Required rate"
    )

    ax.scatter(
        T, rate,
        color="white",
        s=55,
        zorder=5,
        label="Operating point"
    )

    ax.set_xlabel(
        "Temperature (K)", color=FG
    )

    ax.set_ylabel(
        "Deposition Rate (nm/min)", color=FG
    )

    ax.set_title(
        "CVD Process Performance",
        color=FG,
        fontsize=13,
        pad=10
    )

    ax.tick_params(colors=MUTED)

    for spine in ax.spines.values():
        spine.set_color("#505050")

    ax.grid(
        color="#404040",
        alpha=0.5
    )

    ax.legend(
        facecolor=PANEL,
        edgecolor="#404040",
        labelcolor=FG,
        fontsize=8
    )

    fig.tight_layout(pad=1.5)
    canvas.draw_idle()


# Create knobs
temperature = Knob(
    knobs, "Temperature", "K",
    600, 900, 885, 1, update
)

transport = Knob(
    knobs, "Transport Limit", "nm/min",
    5, 50, 15, 0.1, update
)

target = Knob(
    knobs, "Target Thickness", "nm",
    50, 500, 200, 1, update
)

max_time = Knob(
    knobs, "Maximum Time", "min",
    5, 60, 20, 0.1, update
)

temperature.grid(row=0, column=0)
transport.grid(row=0, column=1)
target.grid(row=1, column=0)
max_time.grid(row=1, column=1)

inputs = [
    temperature,
    transport,
    target,
    max_time
]


# Temperature optimization
def optimize():

    for T in range(600, 901):

        rate = deposition_rate(
            T, transport.value
        )

        if target.value / rate <= max_time.value:

            temperature.set(T)

            optimization.config(
                text=f"Optimal temperature: {T} K",
                fg=GREEN
            )

            return

    optimization.config(
        text="No feasible temperature in range.",
        fg=RED
    )


tk.Button(
    controls,
    text="Optimize Temperature",
    command=optimize,
    font=("Segoe UI Semibold", 10),
    bg="#0e639c",
    fg="white",
    activebackground="#1177bb",
    activeforeground="white",
    relief="flat",
    cursor="hand2",
    pady=8
).pack(fill="x", pady=(12, 6))

optimization = tk.Label(
    controls,
    bg=PANEL,
    fg=GREEN,
    font=MONO,
    wraplength=260
)

optimization.pack()


# Divider
tk.Frame(
    controls,
    bg="#404040",
    height=1
).pack(fill="x", pady=12)


# Process results inside sidebar
tk.Label(
    controls,
    text="Process Results",
    bg=PANEL,
    fg=FG,
    font=("Segoe UI Semibold", 14)
).pack(anchor="w")


def result_box(label):

    tk.Label(
        controls,
        text=label,
        bg=PANEL,
        fg=MUTED,
        font=FONT
    ).pack(anchor="w", pady=(10, 0))

    value = tk.Label(
        controls,
        text="--",
        bg=PANEL,
        fg=FG,
        font=("Consolas", 15)
    )

    value.pack(anchor="w")

    return value


rate_result = result_box(
    "Deposition Rate"
)

time_result = result_box(
    "Required Time"
)

film_result = result_box(
    "Achievable Thickness"
)

status_result = tk.Label(
    controls,
    bg=PANEL,
    font=("Segoe UI Semibold", 11)
)

status_result.pack(
    anchor="w",
    pady=(14, 8)
)


# Start application
update()
root.update_idletasks()
resize_sidebar()
root.mainloop()