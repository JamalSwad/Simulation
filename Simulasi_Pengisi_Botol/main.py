"""Program utama: menyatukan proses, tampilan, dan kontrol.

Jalankan:  python main.py
"""
import tkinter as tk

from config import W, H, DT_MS
from process import FillingProcess
from renderer import Renderer
from ui import ControlPanel


class FillingApp:
    def __init__(self, root):
        root.title("Simulasi Conveyor Pengisi Botol - 2 Cairan")
        self.root = root
        self.process = FillingProcess()

        self.canvas = tk.Canvas(root, width=W, height=H, bg="#f4f6f8",
                                highlightthickness=0)
        self.canvas.pack()
        self.renderer = Renderer(self.canvas)

        self.panel = ControlPanel(
            root,
            on_start=self.process.start,
            on_stop=self.process.stop,
            on_reset=self.process.reset,
            on_refill=self.process.refill,
        )
        self.panel.pack(fill="x")

        self.tick()

    def tick(self):
        p = self.process
        # setpoint operator -> proses
        p.speed = self.panel.speed
        p.ratio = self.panel.ratio

        p.update(DT_MS / 1000.0)
        self.renderer.draw(p)

        # umpan balik ke panel
        self.panel.show_ratio()
        if p.alarm:
            self.panel.show_status(p.alarm, "#c0392b")
        elif p.running:
            self.panel.show_status("RUNNING", "#27ae60")
        else:
            self.panel.show_status("STOP (tekan START)", "#555")

        self.root.after(DT_MS, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    FillingApp(root)
    root.mainloop()