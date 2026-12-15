"""Konfigurasi: seluruh konstanta simulasi (bersifat statis)."""

# Kanvas dan loop
W, H = 1000, 440
DT_MS = 30                 # periode update (ms)

# Geometri conveyor
BELT_Y = 350               # permukaan conveyor
START_X = 40               # titik botol masuk
END_X = 960                # titik botol keluar
STATION_X = 500            # posisi stasiun pengisian
SPACING = 170              # jarak antar botol (px)

# Dimensi botol
BODY_W, BODY_H = 40, 55    # badan botol
NECK_W, NECK_H = 16, 25    # leher botol

# Parameter proses
FLOW = 0.35                # laju isi (fraksi badan botol / detik)
TANK_COST = 0.08           # pengurangan level tangki per botol penuh
FILL_TOTAL = 0.95          # total isi botol (fraksi dari badan)
SETTLE_TIME = 0.6          # jeda setelah pengisian (detik)

# Nilai awal kontrol
DEFAULT_SPEED = 120        # px / detik
SPEED_MIN, SPEED_MAX = 40, 250
DEFAULT_RATIO = 50         # persen cairan A
RATIO_MIN, RATIO_MAX = 10, 90

# Warna
COLOR_A = "#2f80ed"        # cairan A (biru)
COLOR_B = "#f2994a"        # cairan B (oranye)