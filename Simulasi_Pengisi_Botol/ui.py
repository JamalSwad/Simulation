"""Panel kontrol (tombol, slider, label status). Tidak berisi logika proses."""
import tkinter as tk
from tkinter import ttk

from config import (DEFAULT_SPEED, SPEED_MIN, SPEED_MAX,
                    DEFAULT_RATIO, RATIO_MIN, RATIO_MAX)


class ControlPanel(ttk.Frame):
    def __init__(self, parent, on_start, on_stop, on_reset, on_refill):
        super().__init__(parent, padding=8)

        ttk.Button(self, text="START", command=on_start).grid(row=0, column=0, padx=4)
        ttk.Button(self, text="STOP", command=on_stop).grid(row=0, column=1, padx=4)
        ttk.Button(self, text="RESET", command=on_reset).grid(row=0, column=2, padx=4)
        ttk.Button(self, text="Isi Tangki", command=on_refill).grid(row=0, column=3, padx=4)

        ttk.Label(self, text="Kecepatan conveyor").grid(row=0, column=4, padx=(20, 2))
        self._speed = tk.DoubleVar(value=DEFAULT_SPEED)
        ttk.Scale(self, from_=SPEED_MIN, to=SPEED_MAX, variable=self._speed,
                  length=130).grid(row=0, column=5)

        ttk.Label(self, text="Rasio cairan A (%)").grid(row=0, column=6, padx=(20, 2))
        self._ratio = tk.DoubleVar(value=DEFAULT_RATIO)
        ttk.Scale(self, from_=RATIO_MIN, to=RATIO_MAX, variable=self._ratio,
                  length=130).grid(row=0, column=7)
        self._ratio_lbl = ttk.Label(self, text="A 50% / B 50%", width=14)
        self._ratio_lbl.grid(row=0, column=8, padx=4)

        self._status = ttk.Label(self, text="", font=("Segoe UI", 10, "bold"))
        self._status.grid(row=1, column=0, columnspan=9, sticky="w", pady=(6, 0))

    # ---------- Setpoint dari operator ----------
    @property
    def speed(self):
        return self._speed.get()

    @property
    def ratio(self):
        return self._ratio.get()

    # ---------- Tampilan label ----------
    def show_ratio(self):
        r = round(self._ratio.get())
        self._ratio_lbl.config(text=f"A {r}% / B {100 - r}%")

    def show_status(self, text, color):
        self._status.config(text=text, foreground=color)