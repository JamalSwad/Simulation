"""Tampilan: menggambar kondisi proses ke canvas (hanya membaca state)."""
from config import (BELT_Y, STATION_X, BODY_W, BODY_H, NECK_W, NECK_H,
                    COLOR_A, COLOR_B)


class Renderer:
    def __init__(self, canvas):
        self.canvas = canvas

    def draw(self, p):
        c = self.canvas
        c.delete("all")
        self._conveyor()
        self._machine(p)

        # sensor
        hx = STATION_X
        sensing = p.cur is not None
        c.create_oval(hx - 6, BELT_Y - 8, hx + 6, BELT_Y + 4,
                      fill="#27ae60" if sensing else "#999", outline="")
        c.create_text(hx, BELT_Y + 40, text="Sensor botol",
                      font=("Segoe UI", 8), fill="#555")

        for b in p.bottles:
            self._bottle(b)

        # aliran cairan
        if p.cur is not None:
            surface = BELT_Y - BODY_H * (p.cur.a + p.cur.b)
            if p.valve_a:
                c.create_rectangle(hx - 7, 250, hx - 3, surface, fill=COLOR_A, outline="")
            if p.valve_b:
                c.create_rectangle(hx + 3, 250, hx + 7, surface, fill=COLOR_B, outline="")

        self._info(p)

    # ---------- Bagian-bagian gambar ----------
    def _conveyor(self):
        c = self.canvas
        c.create_rectangle(20, BELT_Y, 980, BELT_Y + 20, fill="#555", outline="")
        for x in range(30, 980, 40):
            c.create_oval(x - 6, BELT_Y + 4, x + 6, BELT_Y + 16, fill="#888", outline="")
        c.create_rectangle(40, BELT_Y + 20, 60, 420, fill="#777", outline="")
        c.create_rectangle(940, BELT_Y + 20, 960, 420, fill="#777", outline="")

    def _machine(self, p):
        c = self.canvas
        hx = STATION_X
        self._tank(110, 60, "A", COLOR_A, p.tank_a)
        self._tank(790, 60, "B", COLOR_B, p.tank_b)
        c.create_line(220, 150, hx - 30, 115, width=8, fill=COLOR_A if p.valve_a else "#bbb")
        c.create_line(790, 150, hx + 30, 115, width=8, fill=COLOR_B if p.valve_b else "#bbb")
        c.create_rectangle(hx - 40, 90, hx + 40, 160, fill="#cfd8dc", outline="#37474f", width=2)
        c.create_text(hx, 125, text="MESIN ISI", font=("Segoe UI", 9, "bold"), fill="#37474f")
        # nozzle A & B
        c.create_rectangle(hx - 8, 160, hx - 2, 250, fill=COLOR_A, outline="")
        c.create_rectangle(hx + 2, 160, hx + 8, 250, fill=COLOR_B, outline="")
        c.create_text(hx - 20, 175, text="A", fill=COLOR_A, font=("Segoe UI", 9, "bold"))
        c.create_text(hx + 20, 175, text="B", fill=COLOR_B, font=("Segoe UI", 9, "bold"))

    def _info(self, p):
        c = self.canvas
        c.create_text(20, 20, anchor="w", font=("Segoe UI", 11, "bold"),
                      text=f"Botol selesai: {p.count}")
        c.create_text(20, 42, anchor="w", font=("Segoe UI", 10),
                      text=f"State: {p.state}   |   Valve A: {'ON' if p.valve_a else 'OFF'}"
                           f"   Valve B: {'ON' if p.valve_b else 'OFF'}"
                           f"   Conveyor: {'JALAN' if p.conveyor_on else 'BERHENTI'}")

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