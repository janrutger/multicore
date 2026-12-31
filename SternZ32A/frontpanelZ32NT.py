import tkinter as tk


class FrontPanel:
    def __init__(self, master_root, num_cores=32):
        self.root = master_root
        self.root.title("STERN-Z32 Central Dashboard & Frontpanel")

        self.leds = []
        self._last_status = [None] * num_cores
        kolommen = 8

        for i in range(num_cores):
            row = i // kolommen
            col = i % kolommen

            frame = tk.Frame(self.root, bg="#1e1e1e", padx=10, pady=10)
            frame.grid(row=row, column=col)

            canvas = tk.Canvas(
                frame, width=30, height=30, bg="#1e1e1e", highlightthickness=0
            )
            canvas.pack()

            circle = canvas.create_oval(
                2, 2, 28, 28, fill="#ff0000", outline="#3a3a3a"
            )

            label = tk.Label(
                frame,
                text=f"Core {i:02d}",
                fg="#888888",
                bg="#1e1e1e",
                font=("Courier", 8),
            )
            label.pack()

            self.leds.append((canvas, circle))

    def update_cores(self, cores):
        color_map = {
            "IDLE": "#ff0000",
            "WORKING": "#ffaa00",
            "VALID": "#00ff00",
        }

        limit = min(len(cores), len(self.leds))
        for i in range(limit):
            status = cores[i].coreStatus
            if status == self._last_status[i]:
                continue
            self._last_status[i] = status
            canvas, circle = self.leds[i]
            canvas.itemconfig(circle, fill=color_map.get(status, "#555555"))