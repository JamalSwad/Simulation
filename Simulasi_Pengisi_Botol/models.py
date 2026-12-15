"""Model data: hanya menyimpan data, tanpa logika proses."""


class Bottle:
    def __init__(self, x):
        self.x = x
        self.a = 0.0       # level cairan A (0..1)
        self.b = 0.0       # level cairan B (0..1)
        self.filled = False