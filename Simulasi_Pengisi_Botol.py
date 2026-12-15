"""
Simulasi Conveyor + Mesin Pengisi Botol (2 cairan dalam 1 mesin)
Hanya butuh Python 3 standar (tkinter), tanpa install library tambahan.

Urutan proses (state machine, mirip logika PLC):
  CONVEYOR -> botol jalan sampai sensor di stasiun isi mendeteksi botol
  FILL_A   -> conveyor berhenti, valve A buka sampai target cairan A tercapai
  FILL_B   -> valve B buka sampai target cairan B tercapai
  SETTLE   -> jeda singkat, botol dinyatakan selesai
  CONVEYOR -> conveyor jalan lagi, botol berikutnya masuk
"""
import tkinter as tk
from tkinter import ttk

# ---------------- Konstanta ----------------
W, H = 1000, 440
DT_MS = 30                 # periode update (ms)
BELT_Y = 350               # permukaan conveyor
START_X = 40               # titik botol masuk
END_X = 960                # titik botol keluar
STATION_X = 500            # posisi stasiun pengisian
SPACING = 170              # jarak antar botol (px)
BODY_W, BODY_H = 40, 55    # badan botol
NECK_W, NECK_H = 16, 25    # leher botol
FLOW = 0.35                # laju isi (fraksi badan botol / detik)
TANK_COST = 0.08           # pengurangan level tangki per botol penuh
FILL_TOTAL = 0.95          # total isi botol (fraksi dari badan)

COLOR_A = "#2f80ed"        # cairan A (biru)
COLOR_B = "#f2994a"        # cairan B (oranye)


class Bottle:
    def __init__(self, x):
        self.x = x
        self.a = 0.0       # level cairan A (0..1)
        self.b = 0.0       # level cairan B (0..1)
        self.filled = False


class FillingSim:
    def __init__(self, root):
        self.root = root
        root.title("Simulasi Conveyor Pengisi Botol - 2 Cairan")

        self.canvas = tk.Canvas(root, width=W, height=H, bg="#f4f6f8",
                                highlightthickness=0)
        self.canvas.pack()
        self._build_controls()
        self.reset()
        self.tick()

    # ---------------- UI ----------------
    def _build_controls(self):
        f = ttk.Frame(self.root, padding=8)
        f.pack(fill="x")

        ttk.Button(f, text="START", command=self.start).grid(row=0, column=0, padx=4)
        ttk.Button(f, text="STOP", command=self.stop).grid(row=0, column=1, padx=4)
        ttk.Button(f, text="RESET", command=self.reset).grid(row=0, column=2, padx=4)
        ttk.Button(f, text="Isi Tangki", command=self.refill).grid(row=0, column=3, padx=4)

        ttk.Label(f, text="Kecepatan conveyor").grid(row=0, column=4, padx=(20, 2))
        self.speed = tk.DoubleVar(value=120)
        ttk.Scale(f, from_=40, to=250, variable=self.speed, length=130).grid(row=0, column=5)

        ttk.Label(f, text="Rasio cairan A (%)").grid(row=0, column=6, padx=(20, 2))
        self.ratio = tk.DoubleVar(value=50)
        ttk.Scale(f, from_=10, to=90, variable=self.ratio, length=130).grid(row=0, column=7)
        self.ratio_lbl = ttk.Label(f, text="A 50% / B 50%", width=14)
        self.ratio_lbl.grid(row=0, column=8, padx=4)

        self.status = ttk.Label(f, text="", font=("Segoe UI", 10, "bold"))
        self.status.grid(row=1, column=0, columnspan=9, sticky="w", pady=(6, 0))

    # ---------------- Kontrol ----------------
    def start(self):
        self.running = True

    def stop(self):
        self.running = False

    def refill(self):
        self.tank_a = 1.0
        self.tank_b = 1.0

    def reset(self):
        self.running = False
        self.bottles = []
        self.state = "CONVEYOR"
        self.cur = None            # botol yang sedang diisi
        self.timer = 0.0
        self.count = 0
        self.alarm = ""
        self.valve_a = False
        self.valve_b = False
        self.refill()

    # ---------------- Logika ----------------
    def target_a(self):
        return FILL_TOTAL * self.ratio.get() / 100.0

    def target_b(self):
        return FILL_TOTAL - self.target_a()

    def update(self, dt):
        self.valve_a = self.valve_b = False
        self.alarm = ""
        r = round(self.ratio.get())
        self.ratio_lbl.config(text=f"A {r}% / B {100 - r}%")
        if not self.running:
            return

        if self.state == "CONVEYOR":
            self._spawn()
            v = self.speed.get() * dt
            for b in self.bottles:
                b.x += v
            # sensor stasiun: botol belum terisi yang mencapai STATION_X
            for b in self.bottles:
                if not b.filled and b.x >= STATION_X:
                    b.x = STATION_X
                    self.cur = b
                    self.state = "FILL_A"
                    break

        elif self.state == "FILL_A":
            if self.tank_a <= 0:
                self.alarm = "ALARM: Tangki A kosong - tekan 'Isi Tangki'"
            else:
                self.valve_a = True
                amt = min(FLOW * dt, self.target_a() - self.cur.a)
                amt = max(amt, 0)
                self.cur.a += amt
                self.tank_a = max(0, self.tank_a - amt * TANK_COST / FILL_TOTAL * 2)
                if self.cur.a >= self.target_a() - 1e-6:
                    self.state = "FILL_B"

        elif self.state == "FILL_B":
            if self.tank_b <= 0:
                self.alarm = "ALARM: Tangki B kosong - tekan 'Isi Tangki'"
            else:
                self.valve_b = True
                amt = min(FLOW * dt, self.target_b() - self.cur.b)
                amt = max(amt, 0)
                self.cur.b += amt
                self.tank_b = max(0, self.tank_b - amt * TANK_COST / FILL_TOTAL * 2)
                if self.cur.b >= self.target_b() - 1e-6:
                    self.state = "SETTLE"
                    self.timer = 0.6

        elif self.state == "SETTLE":
            self.timer -= dt
            if self.timer <= 0:
                self.cur.filled = True
                self.count += 1
                self.cur = None
                self.state = "CONVEYOR"

        # botol keluar dari conveyor
        self.bottles = [b for b in self.bottles if b.x < END_X]

    def _spawn(self):
        if not self.bottles or self.bottles[-1].x - START_X >= SPACING:
            self.bottles.append(Bottle(START_X))

    # ---------------- Gambar ----------------
    def draw(self):
        c = self.canvas
        c.delete("all")

        # conveyor
        c.create_rectangle(20, BELT_Y, 980, BELT_Y + 20, fill="#555", outline="")
        for x in range(30, 980, 40):
            c.create_oval(x - 6, BELT_Y + 4, x + 6, BELT_Y + 16, fill="#888", outline="")
        c.create_rectangle(40, BELT_Y + 20, 60, 420, fill="#777", outline="")
        c.create_rectangle(940, BELT_Y + 20, 960, 420, fill="#777", outline="")

        # tangki + pipa + kepala mesin
        self._tank(110, 60, "A", COLOR_A, self.tank_a)
        self._tank(790, 60, "B", COLOR_B, self.tank_b)
        hx = STATION_X
        c.create_line(220, 150, hx - 30, 115, width=8, fill=COLOR_A if self.valve_a else "#bbb")
        c.create_line(790, 150, hx + 30, 115, width=8, fill=COLOR_B if self.valve_b else "#bbb")
        c.create_rectangle(hx - 40, 90, hx + 40, 160, fill="#cfd8dc", outline="#37474f", width=2)
        c.create_text(hx, 125, text="MESIN ISI", font=("Segoe UI", 9, "bold"), fill="#37474f")
        # nozzle A & B
        c.create_rectangle(hx - 8, 160, hx - 2, 250, fill=COLOR_A, outline="")
        c.create_rectangle(hx + 2, 160, hx + 8, 250, fill=COLOR_B, outline="")
        c.create_text(hx - 20, 175, text="A", fill=COLOR_A, font=("Segoe UI", 9, "bold"))
        c.create_text(hx + 20, 175, text="B", fill=COLOR_B, font=("Segoe UI", 9, "bold"))

        # sensor
        sensing = self.cur is not None
        c.create_oval(hx - 6, BELT_Y - 8, hx + 6, BELT_Y + 4,
                      fill="#27ae60" if sensing else "#999", outline="")
        c.create_text(hx, BELT_Y + 40, text="Sensor botol", font=("Segoe UI", 8), fill="#555")

        # botol
        for b in self.bottles:
            self._bottle(b)

        # aliran cairan
        if self.cur is not None:
            surface = BELT_Y - BODY_H * (self.cur.a + self.cur.b)
            if self.valve_a:
                c.create_rectangle(hx - 7, 250, hx - 3, surface, fill=COLOR_A, outline="")
            if self.valve_b:
                c.create_rectangle(hx + 3, 250, hx + 7, surface, fill=COLOR_B, outline="")

        # info
        c.create_text(20, 20, anchor="w", font=("Segoe UI", 11, "bold"),
                      text=f"Botol selesai: {self.count}")
        c.create_text(20, 42, anchor="w", font=("Segoe UI", 10),
                      text=f"State: {self.state}   |   Valve A: {'ON' if self.valve_a else 'OFF'}"
                           f"   Valve B: {'ON' if self.valve_b else 'OFF'}"
                           f"   Conveyor: {'JALAN' if self.running and self.state == 'CONVEYOR' else 'BERHENTI'}")

        if self.alarm:
            self.status.config(text=self.alarm, foreground="#c0392b")
        else:
            self.status.config(text="RUNNING" if self.running else "STOP (tekan START)",
                               foreground="#27ae60" if self.running else "#555")

    def _tank(self, x, y, name, color, level):
        c = self.canvas
        w, h = 110, 140
        c.create_rectangle(x, y, x + w, y + h, fill="#fff", outline="#37474f", width=2)
        if level > 0:
            c.create_rectangle(x + 2, y + h - h * level + 1, x + w - 2, y + h - 1,
                               fill=color, outline="")
        c.create_text(x + w / 2, y - 10, text=f"Tangki {name}  ({level * 100:.0f}%)",
                      font=("Segoe UI", 9, "bold"))

    def _bottle(self, b):
        c = self.canvas
        x = b.x
        body_top = BELT_Y - BODY_H
        # cairan: A di bawah, B di atas
        ha = BODY_H * b.a
        hb = BODY_H * b.b
        if ha > 0:
            c.create_rectangle(x - BODY_W / 2, BELT_Y - ha, x + BODY_W / 2, BELT_Y,
                               fill=COLOR_A, outline="")
        if hb > 0:
            c.create_rectangle(x - BODY_W / 2, BELT_Y - ha - hb, x + BODY_W / 2, BELT_Y - ha,
                               fill=COLOR_B, outline="")
        # kontur botol
        pts = [x - BODY_W / 2, BELT_Y,
               x - BODY_W / 2, body_top,
               x - NECK_W / 2, body_top - 6,
               x - NECK_W / 2, body_top - NECK_H,
               x + NECK_W / 2, body_top - NECK_H,
               x + NECK_W / 2, body_top - 6,
               x + BODY_W / 2, body_top,
               x + BODY_W / 2, BELT_Y]
        c.create_line(*pts, fill="#37474f", width=2)
        c.create_line(x - BODY_W / 2, BELT_Y, x + BODY_W / 2, BELT_Y, fill="#37474f", width=2)

    def tick(self):
        self.update(DT_MS / 1000.0)
        self.draw()
        self.root.after(DT_MS, self.tick)


if __name__ == "__main__":
    root = tk.Tk()
    FillingSim(root)
    root.mainloop()