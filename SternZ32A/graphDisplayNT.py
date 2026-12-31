from collections import deque
import tkinter as tk


class GraphicalDisplay:
    def __init__(self, master_root):
        self.window = tk.Toplevel(master_root)
        self.window.title("SternZ32G - Graphical Display Peripheral")
        self.window.configure(bg="#1a1a1a")

        self.width = 640
        self.height = 480
        self.command_cache = deque()

        self.palette = {
            0: "#000000",
            1: "#000055",
            2: "#0000BB",
            3: "#0055FF",
            4: "#00AAFF",
            5: "#00FFCC",
            6: "#00CC00",
            7: "#88FF00",
            8: "#FFFF00",
            9: "#FFBB00",
            10: "#FF7700",
            11: "#FF3300",
            12: "#D00000",
            13: "#FF0055",
            14: "#FFAA55",
            15: "#FFFFFF",
        }

        self.canvas = tk.Canvas(
            self.window,
            width=self.width,
            height=self.height,
            bg="#000000",
            highlightthickness=0,
        )
        self.canvas.pack(padx=10, pady=10)

        self.image = tk.PhotoImage(width=self.width, height=self.height)
        self.image.put("#000000", to=(0, 0, self.width, self.height))
        self.canvas.create_image(0, 0, anchor=tk.NW, image=self.image)

    def receive_command(self, instruction, value1, value2, value3):
        self.command_cache.append(
            {
                "instruction": instruction,
                "value1": value1,
                "value2": value2,
                "value3": value3,
            }
        )

    def tick(self):
        if not self.command_cache:
            return

        pending_rows = {}  # y -> {x: hex_color}
        cleared = False

        while self.command_cache:
            cmd = self.command_cache.popleft()
            inst = cmd["instruction"]

            if inst == "clear":
                pending_rows.clear()
                cleared = True
            elif inst == "plot":
                x = cmd["value2"]
                y = cmd["value3"]
                if 0 <= x < self.width and 0 <= y < self.height:
                    color = self.palette[cmd["value1"] % 16]
                    pending_rows.setdefault(y, {})[x] = color

            if cleared:
                self.image.put("#000000", to=(0, 0, self.width, self.height))

        # Groepeer aangrenzende pixels op dezelfde scanline tot één PhotoImage.put()-regel
        for y in sorted(pending_rows):
            row_map = pending_rows[y]
            xs = sorted(row_map)
            run_start = xs[0]
            run_colors = [row_map[xs[0]]]
            prev_x = xs[0]

            for x in xs[1:]:
                color = row_map[x]
                if x == prev_x + 1:
                    run_colors.append(color)
                else:
                    self._put_run(run_start, y, run_colors)
                    run_start = x
                    run_colors = [color]
                prev_x = x
            self._put_run(run_start, y, run_colors)

    def _put_run(self, x0, y, colors):
        if len(colors) == 1:
            self.image.put(colors[0], to=(x0, y, x0 + 1, y + 1))
        else:
            row_spec = "{" + " ".join(colors) + "}"
            self.image.put(row_spec, to=(x0, y))