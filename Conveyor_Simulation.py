"""
Simulasi Conveyor Belt dengan Pygame
------------------------------------
Kontrol:
  SPASI      : nyalakan / matikan motor
  PANAH ATAS : tambah kecepatan
  PANAH BAWAH: kurangi kecepatan
  R          : reset hitungan
  ESC        : keluar
"""
import random
import pygame

pygame.init()
LEBAR, TINGGI = 900, 500
layar = pygame.display.set_mode((LEBAR, TINGGI))
pygame.display.set_caption("Simulasi Conveyor")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 18)

# --- Geometri conveyor ---
BELT_X1, BELT_X2 = 100, 800
BELT_Y = 300
BELT_TEBAL = 20
RADIUS_ROLLER = 25
SENSOR_X = 450

# --- Parameter simulasi ---
kecepatan = 120.0        # piksel/detik
KEC_MAKS = 400.0
motor_nyala = True
offset_garis = 0.0       # untuk animasi garis pada sabuk
waktu_spawn = 0.0
INTERVAL_SPAWN = 1.8     # detik
jumlah_terhitung = 0


class Kotak:
    def __init__(self):
        self.w = random.randint(40, 70)
        self.h = random.randint(30, 60)
        self.x = BELT_X1 - self.w          # mulai dari sisi kiri
        self.y = BELT_Y - self.h
        self.warna = (random.randint(120, 255), random.randint(80, 200), random.randint(40, 120))
        self.terhitung = False
        self.jatuh = False
        self.vy = 0.0

    def update(self, dt, v_belt):
        if self.jatuh:
            # jatuh bebas setelah melewati ujung kanan
            self.vy += 900 * dt
            self.y += self.vy * dt
            self.x += 60 * dt
            return
        self.x += v_belt * dt              # kotak ikut bergerak sama dengan sabuk
        if self.x > BELT_X2:               # pusat massa lewat ujung -> jatuh
            self.jatuh = True

    def gambar(self):
        r = pygame.Rect(int(self.x), int(self.y), self.w, self.h)
        pygame.draw.rect(layar, self.warna, r, border_radius=4)
        pygame.draw.rect(layar, (40, 40, 40), r, 2, border_radius=4)


def gambar_conveyor(offset, putar):
    # badan sabuk
    badan = pygame.Rect(BELT_X1, BELT_Y, BELT_X2 - BELT_X1, BELT_TEBAL)
    pygame.draw.rect(layar, (60, 60, 65), badan)
    # garis-garis penanda gerak sabuk
    jarak = 40
    x = BELT_X1 + (offset % jarak)
    while x < BELT_X2:
        pygame.draw.line(layar, (110, 110, 120), (x, BELT_Y), (x, BELT_Y + BELT_TEBAL), 3)
        x += jarak
    # roller kiri & kanan
    import math
    for cx in (BELT_X1, BELT_X2):
        cy = BELT_Y + BELT_TEBAL // 2
        pygame.draw.circle(layar, (90, 90, 100), (cx, cy), RADIUS_ROLLER)
        pygame.draw.circle(layar, (30, 30, 30), (cx, cy), RADIUS_ROLLER, 3)
        # jari-jari berputar
        for k in range(4):
            a = putar + k * math.pi / 2
            ex = cx + math.cos(a) * (RADIUS_ROLLER - 4)
            ey = cy + math.sin(a) * (RADIUS_ROLLER - 4)
            pygame.draw.line(layar, (200, 200, 200), (cx, cy), (ex, ey), 2)
    # kaki penyangga
    for px in (BELT_X1 + 40, (BELT_X1 + BELT_X2) // 2, BELT_X2 - 40):
        pygame.draw.rect(layar, (50, 50, 55), (px - 6, BELT_Y + BELT_TEBAL + RADIUS_ROLLER - 5, 12, 120))


kotak_list = []
sudut_roller = 0.0
jalan = True

while jalan:
    dt = clock.tick(60) / 1000.0

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            jalan = False
        elif e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                jalan = False
            elif e.key == pygame.K_SPACE:
                motor_nyala = not motor_nyala
            elif e.key == pygame.K_r:
                jumlah_terhitung = 0

    tombol = pygame.key.get_pressed()
    if tombol[pygame.K_UP]:
        kecepatan = min(KEC_MAKS, kecepatan + 150 * dt)
    if tombol[pygame.K_DOWN]:
        kecepatan = max(0.0, kecepatan - 150 * dt)

    v_belt = kecepatan if motor_nyala else 0.0

    # --- Update ---
    offset_garis += v_belt * dt
    sudut_roller += (v_belt / RADIUS_ROLLER) * dt

    waktu_spawn += dt
    if waktu_spawn >= INTERVAL_SPAWN:
        # hanya spawn bila ruang di awal sabuk kosong
        if all(k.x > BELT_X1 + 20 or k.jatuh for k in kotak_list):
            kotak_list.append(Kotak())
            waktu_spawn = 0.0

    for k in kotak_list:
        k.update(dt, v_belt)
        # sensor: hitung saat sisi depan kotak melewati garis sensor
        if not k.terhitung and not k.jatuh and k.x + k.w >= SENSOR_X:
            k.terhitung = True
            jumlah_terhitung += 1

    kotak_list = [k for k in kotak_list if k.y < TINGGI + 50]

    # --- Gambar ---
    layar.fill((25, 28, 38))
    gambar_conveyor(offset_garis, sudut_roller)
    for k in kotak_list:
        k.gambar()

    # sensor
    pygame.draw.line(layar, (255, 60, 60), (SENSOR_X, BELT_Y - 120), (SENSOR_X, BELT_Y), 2)
    pygame.draw.circle(layar, (255, 60, 60), (SENSOR_X, BELT_Y - 125), 6)
    layar.blit(font.render("Sensor", True, (255, 120, 120)), (SENSOR_X - 25, BELT_Y - 150))

    # info panel
    info = [
        f"Motor     : {'ON' if motor_nyala else 'OFF'}",
        f"Kecepatan : {v_belt:6.1f} px/s",
        f"Terhitung : {jumlah_terhitung} kotak",
        "SPASI=motor  ↑/↓=kecepatan  R=reset",
    ]
    for i, t in enumerate(info):
        warna = (120, 255, 120) if (i == 0 and motor_nyala) else (230, 230, 230)
        if i == 0 and not motor_nyala:
            warna = (255, 120, 120)
        layar.blit(font.render(t, True, warna), (20, 20 + i * 24))

    pygame.display.flip()

pygame.quit()