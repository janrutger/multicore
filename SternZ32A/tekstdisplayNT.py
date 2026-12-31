from collections import deque
import sys
import tkinter as tk


class textDisplay:
    def __init__(self, master_root=None):
        self.window = tk.Toplevel(master_root) if master_root else tk.Tk()
        self.window.title("SternZ32G - Character Display Peripheral")
        self.window.configure(bg="#111111")

        self.master_root = master_root
        self.window.protocol("WM_DELETE_WINDOW", self.hardware_power_down)

        self.rows = 24
        self.cols = 80

        self.command_cache = deque()
        self.screen_buffer = [[" " for _ in range(self.cols)] for _ in range(self.rows)]
        self._last_rendered_text = None
        self._dirty = True

        self.cursor_x = 0
        self.cursor_y = 0

        self.text_area = tk.Text(
            self.window,
            width=self.cols,
            height=self.rows,
            bg="#000000",
            fg="#00ff00",
            insertbackground="#00ff00",
            font=("Courier", 16, "bold"),
            padx=10,
            pady=10,
            state=tk.DISABLED,
        )
        self.text_area.pack(padx=15, pady=15)

        self.render_buffer()

    def hardware_power_down(self):
        print("[HARDWARE] Power-down gedetecteerd op display peripheral. Systeem stopt...")
        if self.master_root:
            self.master_root.destroy()
        else:
            self.window.destroy()
        sys.exit(0)

    def receive_command(self, instruction, value1=None, value2=None, value3=None):
        self.command_cache.append(
            {
                "instruction": instruction,
                "value1": value1,
                "value2": value2,
                "value3": value3,
            }
        )

    def write_char(self, char):
        if isinstance(char, int):
            char_code = char
            char_str = chr(char)
        else:
            char_str = str(char)
            char_code = ord(char_str) if len(char_str) == 1 else 0

        if char_code == 13 or char_str == "\r":
            self.cursor_x = 0
            self.cursor_y += 1
            if self.cursor_y >= self.rows:
                self.scroll_screen()
            self._dirty = True
            return

        if char_code == 10 or char_str == "\n":
            self.cursor_y += 1
            if self.cursor_y >= self.rows:
                self.scroll_screen()
            self._dirty = True
            return

        if self.cursor_y >= self.rows:
            self.scroll_screen()

        self.screen_buffer[self.cursor_y][self.cursor_x] = char_str
        self.cursor_x += 1

        if self.cursor_x >= self.cols:
            self.cursor_x = 0
            self.cursor_y += 1

        if self.cursor_y >= self.rows:
            self.scroll_screen()

        self._dirty = True

    def scroll_screen(self):
        self.screen_buffer.pop(0)
        self.screen_buffer.append([" " for _ in range(self.cols)])
        self.cursor_y = self.rows - 1
        self._dirty = True

    def clear_screen(self):
        self.screen_buffer = [[" " for _ in range(self.cols)] for _ in range(self.rows)]
        self.cursor_x = 0
        self.cursor_y = 0
        self._dirty = True

    def move_cursor(self, x, y):
        try:
            nx = int(x) if x is not None else 0
            ny = int(y) if y is not None else 0
            self.cursor_x = max(0, min(nx, self.cols - 1))
            self.cursor_y = max(0, min(ny, self.rows - 1))
            self._dirty = True
        except ValueError:
            pass

    def render_buffer(self):
        full_text = "\n".join("".join(row) for row in self.screen_buffer)
        if full_text == self._last_rendered_text:
            self._dirty = False
            return
        try:
            self.text_area.config(state=tk.NORMAL)
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert(tk.END, full_text)
            self.text_area.config(state=tk.DISABLED)
            self._last_rendered_text = full_text
            self._dirty = False
        except tk.TclError:
            pass

    def tick(self):
        had_cmds = bool(self.command_cache)
        while self.command_cache:
            cmd = self.command_cache.popleft()
            inst = cmd["instruction"]
            if inst == "print":
                self.write_char(cmd["value1"])
            elif inst == "clear":
                self.clear_screen()
            elif inst == "move_cursor":
                self.move_cursor(cmd["value2"], cmd["value3"])

        if had_cmds or self._dirty:
            self.render_buffer()