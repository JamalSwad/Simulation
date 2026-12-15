"""Logika proses (state machine pengisian). Tidak bergantung pada tkinter.

CONVEYOR -> botol jalan sampai sensor di stasiun isi mendeteksi botol
FILL_A   -> conveyor berhenti, valve A buka sampai target cairan A tercapai
FILL_B   -> valve B buka sampai target cairan B tercapai
SETTLE   -> jeda singkat, botol dinyatakan selesai
CONVEYOR -> conveyor jalan lagi, botol berikutnya masuk
"""
from config import (END_X, START_X, STATION_X, SPACING, FLOW, TANK_COST,
                    FILL_TOTAL, SETTLE_TIME, DEFAULT_SPEED, DEFAULT_RATIO)
from models import Bottle


class FillingProcess:
    def __init__(self):
        self.speed = DEFAULT_SPEED     # px / detik (setpoint dari UI)
        self.ratio = DEFAULT_RATIO     # persen cairan A (setpoint dari UI)
        self.reset()

    # ---------- Aksi operator ----------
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

    # ---------- Perhitungan ----------
    def target_a(self):
        return FILL_TOTAL * self.ratio / 100.0

    def target_b(self):
        return FILL_TOTAL - self.target_a()

    @property
    def conveyor_on(self):
        return self.running and self.state == "CONVEYOR"

    # ---------- Siklus proses ----------
    def update(self, dt):
        self.valve_a = self.valve_b = False
        self.alarm = ""
        if not self.running:
            return

        if self.state == "CONVEYOR":
            self._spawn()
            v = self.speed * dt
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
                amt = max(min(FLOW * dt, self.target_a() - self.cur.a), 0)
                self.cur.a += amt
                self.tank_a = max(0, self.tank_a - amt * TANK_COST / FILL_TOTAL * 2)
                if self.cur.a >= self.target_a() - 1e-6:
                    self.state = "FILL_B"

        elif self.state == "FILL_B":
            if self.tank_b <= 0:
                self.alarm = "ALARM: Tangki B kosong - tekan 'Isi Tangki'"
            else:
                self.valve_b = True
                amt = max(min(FLOW * dt, self.target_b() - self.cur.b), 0)
                self.cur.b += amt
                self.tank_b = max(0, self.tank_b - amt * TANK_COST / FILL_TOTAL * 2)
                if self.cur.b >= self.target_b() - 1e-6:
                    self.state = "SETTLE"
                    self.timer = SETTLE_TIME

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