"""cat's space invader

A one-file, arcade-faithful Space Invaders in pygame. It uses the original
224x256 screen, the original 1978 sprite bitmaps, the original "one invader
moves per frame" rack logic, the original saucer score table (300 on the
23rd shot, then every 15th), 55 invaders, 4 shields, and a black & white
look like the cabinet.

    pip install pygame
    python3 cats_space_invader.py

mouse / arrows / A D   move
space / click          fire (hold for auto-fire)
enter / click          start
p                      pause
c                      toggle the red/green cellophane overlay
m                      mute
f11                    fullscreen
esc                    back to title / quit
"""

from __future__ import annotations

import array
import math
import random
import sys
from pathlib import Path

import pygame

W, H = 224, 256
FPS = 60
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
HI_PATH = Path.home() / ".cats_space_invader.hi"

PLAYER_Y = 222
GROUND_Y = 238
SHIELD_Y = 192
SHIELD_XS = (33, 78, 123, 168)
RACK_LEFT, RACK_RIGHT = 10, 214
SAUCER_Y = 40
SAUCER_TABLE = (100, 50, 50, 100, 150, 100, 100, 50, 300, 100, 100, 100, 50, 150, 100)
WAVE_OFFSETS = (0, 8, 16, 24, 32, 40, 40, 40, 40)

# --------------------------------------------------------------------------
# Original sprite bitmaps
# --------------------------------------------------------------------------
SQUID = (
    ("00011000", "00111100", "01111110", "11011011", "11111111", "00100100", "01011010", "10100101"),
    ("00011000", "00111100", "01111110", "11011011", "11111111", "01011010", "10000001", "01000010"),
)
CRAB = (
    ("00100000100", "00010001000", "00111111100", "01101110110", "11111111111", "10111111101", "10100000101", "00011011000"),
    ("00100000100", "10010001001", "10111111101", "11101110111", "11111111111", "01111111110", "00100000100", "01000000010"),
)
OCTOPUS = (
    ("000011110000", "011111111110", "111111111111", "111001100111", "111111111111", "000110011000", "001101101100", "110000000011"),
    ("000011110000", "011111111110", "111111111111", "111001100111", "111111111111", "001110011100", "011001100110", "001100001100"),
)
SAUCER = (
    "0000011111100000", "0001111111111000", "0011111111111100", "0110110110110110",
    "1111111111111111", "0011100110011100", "0001000000001000",
)
CANNON = (
    "000000010000000", "000000111000000", "000000111000000", "011111111111110",
    "111111111111111", "111111111111111", "111111111111111", "111111111111111",
)
ALIEN_EXP = (
    "0001000001000", "1000100010001", "0100000000010", "0010000000100",
    "1100000000011", "0010000000100", "0100100010010", "1001000001001",
)
PLAYER_EXP = (
    (
        "0000100100010000", "0100010000100010", "0001001010010000", "1000100111000101",
        "0001011111110100", "0010111111101010", "0101111111111100", "1011111111110110",
    ),
    (
        "0010000100001000", "1000101000100100", "0000010101000010", "0100101110100001",
        "1001011111011000", "0011111111110100", "0111111111101110", "1111111111111111",
    ),
)
SHOT_ROLL = (
    ("100", "010", "001", "010", "100", "010", "001"),
    ("001", "010", "100", "010", "001", "010", "100"),
)
SHOT_PLUNGER = (
    ("010", "010", "010", "111", "010", "010", "010"),
    ("010", "010", "111", "010", "010", "010", "010"),
)
SHOT_SQUIG = (
    ("010", "100", "010", "001", "010", "100", "010"),
    ("010", "001", "010", "100", "010", "001", "010"),
)
SPARK = ("0100100", "1010101", "0011100", "1010101", "0100100")
SHIELD = (
    "0000111111111111110000", "0001111111111111111000", "0011111111111111111100", "0111111111111111111110",
    *("1111111111111111111111",) * 8,
    *("1111111000000000011111",) * 4,
)

# 5x7 glyphs, drawn in an 8x8 cell like the arcade text
FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11), "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E), "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F), "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F), "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E), "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11), "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11), "N": (0x11, 0x11, 0x19, 0x15, 0x13, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E), "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D), "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E), "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E), "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A), "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x11, 0x0A, 0x04, 0x04, 0x04), "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E), "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x02, 0x04, 0x08, 0x1F), "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02), "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E), "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E), "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    "<": (0x02, 0x04, 0x08, 0x10, 0x08, 0x04, 0x02), ">": (0x08, 0x04, 0x02, 0x01, 0x02, 0x04, 0x08),
    "-": (0, 0, 0, 0x1F, 0, 0, 0), "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "*": (0, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0), "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0), ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10), "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    " ": (0, 0, 0, 0, 0, 0, 0),
}


def make_sprite(rows) -> pygame.Surface:
    w = len(rows[0])
    assert all(len(r) == w for r in rows), "ragged sprite"
    surf = pygame.Surface((w, len(rows)), pygame.SRCALPHA)
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c == "1":
                surf.set_at((x, y), WHITE)
    return surf


# --------------------------------------------------------------------------
# Audio (synthesized; silent if there is no mixer)
# --------------------------------------------------------------------------
def gen(f0, f1, ms, vol=0.3, wave="sq", decay=1.0, rate=22050):
    n = int(rate * ms / 1000)
    buf = array.array("h")
    ph = 0.0
    for i in range(n):
        t = i / n
        ph += (f0 + (f1 - f0) * t) / rate
        if wave == "sq":
            v = 1.0 if (ph % 1.0) < 0.5 else -1.0
        elif wave == "noise":
            v = random.uniform(-1, 1)
        else:
            v = math.sin(2 * math.pi * ph)
        buf.append(int(32767 * vol * v * (1.0 - t * decay)))
    return buf


class Audio:
    def __init__(self):
        self.ok = False
        self.muted = False
        self.snd = {}
        try:
            pygame.mixer.init(22050, -16, 1, 512)
            self.ok = True
            S = lambda b: pygame.mixer.Sound(buffer=b.tobytes())
            self.snd = {
                "march0": S(gen(110, 110, 90, 0.3, decay=0.3)),
                "march1": S(gen(104, 104, 90, 0.3, decay=0.3)),
                "march2": S(gen(98, 98, 90, 0.3, decay=0.3)),
                "march3": S(gen(92, 92, 90, 0.3, decay=0.3)),
                "shoot": S(gen(900, 180, 150, 0.2)),
                "kill": S(gen(600, 80, 170, 0.3, "noise")),
                "die": S(gen(300, 60, 900, 0.35, "noise")),
                "ufo": S(gen(700, 1100, 90, 0.18, decay=0) + gen(1100, 700, 90, 0.18, decay=0)),
                "ufo_hit": S(gen(1000, 200, 450, 0.25)),
                "extra": S(gen(880, 1320, 260, 0.22, decay=0.5)),
            }
        except pygame.error:
            self.ok = False

    def play(self, name, loops=0):
        if self.ok and not self.muted and name in self.snd:
            return self.snd[name].play(loops=loops)
        return None


# --------------------------------------------------------------------------
# Game objects
# --------------------------------------------------------------------------
ALIEN_W = (8, 11, 12)
ALIEN_PTS = (30, 20, 10)
ROW_KIND = (0, 1, 1, 2, 2)  # top row -> bottom row


class Alien:
    __slots__ = ("x", "y", "kind", "col", "frame", "alive")

    def __init__(self, x, y, kind, col):
        self.x, self.y, self.kind, self.col = x, y, kind, col
        self.frame, self.alive = 0, True

    @property
    def ox(self):
        return (16 - ALIEN_W[self.kind]) // 2

    @property
    def left(self):
        return self.x + self.ox

    @property
    def right(self):
        return self.x + self.ox + ALIEN_W[self.kind]


class AShot:
    __slots__ = ("x", "y", "kind", "t", "acc")

    def __init__(self, x, y, kind):
        self.x, self.y, self.kind, self.t, self.acc = x, y, kind, 0, 0.0


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("cat's space invader")
        self.win = pygame.display.set_mode((W * 3, H * 3), pygame.RESIZABLE)
        self.canvas = pygame.Surface((W, H))
        self.clock = pygame.time.Clock()
        self.audio = Audio()
        self.glyphs = {}
        for ch, rows in FONT.items():
            g = pygame.Surface((8, 8), pygame.SRCALPHA)
            for y, bits in enumerate(rows):
                for x in range(5):
                    if bits & (0x10 >> x):
                        g.set_at((x + 1, y), WHITE)
            self.glyphs[ch] = g
        self.spr = {
            "alien": [[make_sprite(f) for f in k] for k in (SQUID, CRAB, OCTOPUS)],
            "saucer": make_sprite(SAUCER),
            "cannon": make_sprite(CANNON),
            "alien_exp": make_sprite(ALIEN_EXP),
            "player_exp": [make_sprite(f) for f in PLAYER_EXP],
            "shots": [[make_sprite(f) for f in s] for s in (SHOT_ROLL, SHOT_PLUNGER, SHOT_SQUIG)],
            "spark": make_sprite(SPARK),
            "pshot": make_sprite(("1", "1", "1", "1")),
        }
        self.shield_bits = [[1 if c == "1" else 0 for row in SHIELD for c in row] for _ in SHIELD_XS]
        self.hi = self.load_hi()
        self.state = "title"
        self.paused = False
        self.overlay = False
        self.ticks = 0
        self.mouse_x = None
        self.fire_edge = False
        self.view = (0, 0, 3)
        self.ufo = None
        self.ufo_ch = None
        self.ufo_dir = 1
        self.ufo_timer = 900
        self.score = 0
        self.lives = 3
        self.new_game_vars()

    # ---- persistence ----
    def load_hi(self):
        try:
            return int(HI_PATH.read_text().strip())
        except (OSError, ValueError):
            return 0

    def save_hi(self):
        try:
            HI_PATH.write_text(str(self.hi))
        except OSError:
            pass

    # ---- setup ----
    def new_game_vars(self):
        self.score, self.lives, self.wave = 0, 3, 1
        self.bonus_given = False
        self.shots_fired = 0
        self.px = 104.0
        self.respawn = 0
        self.stop_ufo()
        self.ufo_timer = 900
        self.start_wave()

    def start_wave(self):
        self.shield_bits = [[1 if c == "1" else 0 for row in SHIELD for c in row] for _ in SHIELD_XS]
        self.shield_surf = []
        for bits in self.shield_bits:
            s = pygame.Surface((22, 16), pygame.SRCALPHA)
            for i, b in enumerate(bits):
                if b:
                    s.set_at((i % 22, i // 22), WHITE)
            self.shield_surf.append(s)
        top = 80 + WAVE_OFFSETS[(self.wave - 1) % 9]
        self.aliens = []
        for r in (4, 3, 2, 1, 0):  # the arcade updates the bottom row first
            for c in range(11):
                self.aliens.append(Alien(26 + c * 16, top + r * 16, ROW_KIND[r], c))
        self.idx = 0
        self.dir = 1
        self.descend = False
        self.ashots = []
        self.pshot = None
        self.fx = []
        self.shot_cd = 60
        self.clear_timer = 0
        self.march_i = 0
        self.march_cd = 0

    def start_game(self):
        self.new_game_vars()
        self.state = "play"
        self.paused = False

    # ---- helpers ----
    def stop_ufo(self):
        if self.ufo_ch:
            self.ufo_ch.stop()
        self.ufo_ch = None
        self.ufo = None

    def alive_aliens(self):
        return [a for a in self.aliens if a.alive]

    def add_score(self, n):
        self.score += n
        if self.score > self.hi:
            self.hi = self.score
        if self.score >= 1500 and not self.bonus_given:
            self.bonus_given = True
            self.lives += 1
            self.audio.play("extra")

    # ---- shields ----
    def shield_at(self, px, py):
        if SHIELD_Y <= py < SHIELD_Y + 16:
            for i, sx in enumerate(SHIELD_XS):
                if sx <= px < sx + 22 and self.shield_bits[i][(py - SHIELD_Y) * 22 + (px - sx)]:
                    return i, px - sx, py - SHIELD_Y
        return None

    def damage_shield(self, i, cx, cy, radius=3):
        bits, surf = self.shield_bits[i], self.shield_surf[i]
        for dy in range(-radius, radius + 1):
            for dx in range(-radius, radius + 1):
                x, y = cx + dx, cy + dy
                if 0 <= x < 22 and 0 <= y < 16 and dx * dx + dy * dy <= radius * radius and random.random() < 0.85:
                    if bits[y * 22 + x]:
                        bits[y * 22 + x] = 0
                        surf.set_at((x, y), (0, 0, 0, 0))

    def erase_under(self, x0, y0, w, h):
        for i, sx in enumerate(SHIELD_XS):
            ax0, ay0 = max(x0, sx), max(y0, SHIELD_Y)
            ax1, ay1 = min(x0 + w, sx + 22), min(y0 + h, SHIELD_Y + 16)
            for y in range(ay0, ay1):
                for x in range(ax0, ax1):
                    lx, ly = x - sx, y - SHIELD_Y
                    if self.shield_bits[i][ly * 22 + lx]:
                        self.shield_bits[i][ly * 22 + lx] = 0
                        self.shield_surf[i].set_at((lx, ly), (0, 0, 0, 0))

    # ---- invader rack: one invader per frame, like the arcade ----
    def step_rack(self):
        n = len(self.aliens)
        for _ in range(n + 1):
            if self.idx >= n:
                self.end_pass()
                self.idx = 0
            a = self.aliens[self.idx]
            self.idx += 1
            if a.alive:
                self.move_alien(a)
                return

    def end_pass(self):
        alive = self.alive_aliens()
        if not alive:
            return
        if self.march_cd <= 0:
            self.audio.play(f"march{self.march_i}")
            self.march_i = (self.march_i + 1) % 4
            self.march_cd = 6
        if self.descend:
            self.descend = False
            self.dir = -self.dir
            return
        step = 3 if len(alive) == 1 else 2
        left = min(a.left for a in alive)
        right = max(a.right for a in alive)
        if (self.dir > 0 and right + step > RACK_RIGHT) or (self.dir < 0 and left - step < RACK_LEFT):
            self.descend = True

    def move_alien(self, a):
        if self.descend:
            a.y += 8
        else:
            a.x += self.dir * (3 if len(self.alive_aliens()) == 1 else 2)
        a.frame ^= 1
        if a.y + 8 >= SHIELD_Y:
            self.erase_under(a.left, a.y, ALIEN_W[a.kind], 8)
        if a.y + 8 >= PLAYER_Y + 8:
            self.game_over(invaded=True)

    # ---- alien fire ----
    def reload_frames(self):
        s = self.score
        return 48 if s < 200 else 32 if s < 1000 else 22 if s < 2000 else 16 if s < 3000 else 12

    def lowest_in_column(self, col):
        best = None
        for a in self.aliens:
            if a.alive and a.col == col and (best is None or a.y > best.y):
                best = a
        return best

    def alien_fire(self):
        if self.shot_cd > 0:
            self.shot_cd -= 1
            return
        alive = self.alive_aliens()
        if not alive or len(self.ashots) >= 3:
            return
        free = [k for k in range(3) if all(s.kind != k for s in self.ashots)]
        if not free:
            return
        kind = random.choice(free)
        cols = sorted({a.col for a in alive})
        if kind == 0:  # "rolling" shot aims at the player's column
            pc = self.px + 7
            shooter = min((self.lowest_in_column(c) for c in cols), key=lambda a: abs(a.left + ALIEN_W[a.kind] / 2 - pc))
        else:
            shooter = self.lowest_in_column(random.choice(cols))
        self.ashots.append(AShot(shooter.left + ALIEN_W[shooter.kind] // 2 - 1, shooter.y + 8, kind))
        self.shot_cd = self.reload_frames()

    # ---- player ----
    def kill_alien(self, a):
        a.alive = False
        self.fx.append({"spr": self.spr["alien_exp"], "x": a.x + 2, "y": a.y, "t": 16})
        self.add_score(ALIEN_PTS[a.kind])
        self.audio.play("kill")

    def kill_player(self):
        self.lives -= 1
        self.state = "dying"
        self.die_t = 100
        self.ashots.clear()
        self.pshot = None
        self.audio.play("die")

    def game_over(self, invaded=False):
        if self.state == "gameover":
            return
        if invaded:
            self.lives = 0
        self.state = "gameover"
        self.over_t = 240
        self.stop_ufo()
        self.save_hi()

    def hit_ufo(self):
        pts = SAUCER_TABLE[self.shots_fired % 15]
        self.fx.append({"text": str(pts), "x": self.ufo["x"], "y": SAUCER_Y, "t": 50})
        self.fx.append({"spr": self.spr["alien_exp"], "x": self.ufo["x"] + 1, "y": SAUCER_Y, "t": 10})
        self.add_score(pts)
        self.stop_ufo()
        self.audio.play("ufo_hit")

    def update_pshot(self):
        sx, sy = self.pshot
        for _ in range(4):
            sy -= 1
            if sy <= 26:
                self.fx.append({"spr": self.spr["spark"], "x": sx - 3, "y": 26, "t": 14})
                self.pshot = None
                return
            if self.ufo and self.ufo["x"] <= sx < self.ufo["x"] + 16 and SAUCER_Y <= sy < SAUCER_Y + 7:
                self.hit_ufo()
                self.pshot = None
                return
            for a in self.aliens:
                if a.alive and a.left <= sx < a.right and a.y <= sy < a.y + 8:
                    self.kill_alien(a)
                    self.pshot = None
                    return
            for s in self.ashots:
                if s.x <= sx < s.x + 3 and s.y <= sy < s.y + 7:
                    self.ashots.remove(s)
                    self.fx.append({"spr": self.spr["spark"], "x": sx - 3, "y": sy - 2, "t": 12})
                    self.pshot = None
                    return
            hit = self.shield_at(sx, sy)
            if hit:
                self.damage_shield(*hit)
                self.pshot = None
                return
        self.pshot[1] = sy

    def update_ashots(self):
        prect = pygame.Rect(int(self.px), PLAYER_Y, 15, 8)
        for s in self.ashots[:]:
            s.t += 1
            s.acc += 1.5
            removed = False
            while s.acc >= 1 and not removed:
                s.acc -= 1
                s.y += 1
                if s.y + 7 >= GROUND_Y:
                    self.fx.append({"spr": self.spr["spark"], "x": s.x - 2, "y": GROUND_Y - 5, "t": 14})
                    removed = True
                elif self.respawn <= 0 and pygame.Rect(s.x, s.y, 3, 7).colliderect(prect):
                    removed = True
                    self.ashots.remove(s)
                    self.kill_player()
                    return
                else:
                    frame = self.spr["shots"][s.kind][(s.t // 4) % 2]
                    for dy in range(7):
                        for dx in range(3):
                            if frame.get_at((dx, dy))[3]:
                                hit = self.shield_at(s.x + dx, s.y + dy)
                                if hit:
                                    self.damage_shield(*hit)
                                    removed = True
                                    break
                        if removed:
                            break
            if removed and s in self.ashots:
                self.ashots.remove(s)

    def update_ufo(self):
        if self.ufo is None:
            self.ufo_timer -= 1
            if self.ufo_timer <= 0:
                if len(self.alive_aliens()) >= 8:
                    self.ufo_dir = -self.ufo_dir
                    self.ufo = {"x": -16 if self.ufo_dir > 0 else W, "dir": self.ufo_dir}
                    self.ufo_ch = self.audio.play("ufo", loops=-1)
                    self.ufo_timer = 1536
                else:
                    self.ufo_timer = 60
        else:
            self.ufo["x"] += self.ufo["dir"]
            if self.ufo["x"] < -16 or self.ufo["x"] > W:
                self.stop_ufo()

    # ---- per-frame update ----
    def update(self):
        self.ticks += 1
        for f in self.fx[:]:
            f["t"] -= 1
            if f["t"] <= 0:
                self.fx.remove(f)
        if self.state == "gameover":
            self.over_t -= 1
            if self.over_t <= 0:
                self.state = "title"
            return
        if self.state == "dying":
            self.die_t -= 1
            if self.die_t <= 0:
                if self.lives <= 0:
                    self.game_over()
                else:
                    self.state = "play"
                    self.px = 104.0
                    self.respawn = 60
            return
        if self.state != "play":
            return

        keys = pygame.key.get_pressed()
        d = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        if d:
            self.mouse_x = None
            self.px += d * 2
        elif self.mouse_x is not None:
            self.px = self.mouse_x - 7
        self.px = max(10, min(W - 10 - 15, self.px))
        if self.respawn > 0:
            self.respawn -= 1
        firing = self.fire_edge or keys[pygame.K_SPACE] or pygame.mouse.get_pressed()[0]
        self.fire_edge = False
        if firing and self.pshot is None and self.respawn <= 0:
            self.pshot = [int(self.px) + 7, PLAYER_Y - 4]
            self.shots_fired += 1
            self.audio.play("shoot")

        if self.pshot:
            self.update_pshot()
        self.update_ashots()
        if self.state != "play":
            return
        self.update_ufo()
        self.march_cd -= 1
        if self.alive_aliens():
            self.step_rack()
            if self.state == "play":
                self.alien_fire()
        else:
            if self.clear_timer == 0:
                self.clear_timer = 90
                self.ashots.clear()
            self.clear_timer -= 1
            if self.clear_timer == 0:
                self.wave += 1
                self.start_wave()

    # ---- drawing ----
    def text(self, s, x, y):
        for ch in s:
            g = self.glyphs.get(ch)
            if g:
                self.canvas.blit(g, (x, y))
            x += 8

    def ctext(self, s, y):
        self.text(s, (W - len(s) * 8) // 2, y)

    def draw_header(self):
        self.text("SCORE<1> HI-SCORE SCORE<2>", 8, 8)
        self.text(f"{self.score:04d}", 24, 20)
        self.text(f"{self.hi:04d}", 96, 20)

    def draw_footer(self, lives=True):
        self.canvas.fill(WHITE, (0, GROUND_Y, W, 1))
        if lives:
            self.text(str(max(0, self.lives)), 8, 241)
            for i in range(max(0, self.lives - 1)):
                self.canvas.blit(self.spr["cannon"], (24 + i * 16, 240))
        self.text("CREDIT 00", 136, 241)

    def draw_title(self):
        c = self.canvas
        self.draw_header()
        self.ctext("PLAY", 62)
        self.ctext("CAT'S SPACE INVADER", 84)
        self.ctext("*SCORE ADVANCE TABLE*", 120)
        frame = (self.ticks // 30) % 2
        rows = (
            (self.spr["saucer"], 16, "= ? MYSTERY"),
            (self.spr["alien"][0][frame], 8, "= 30 POINTS"),
            (self.spr["alien"][1][frame], 11, "= 20 POINTS"),
            (self.spr["alien"][2][frame], 12, "= 10 POINTS"),
        )
        y = 142
        for sprite, w, label in rows:
            c.blit(sprite, (68 + (16 - w) // 2, y))
            self.text(label, 92, y)
            y += 16
        if (self.ticks // 30) % 2 == 0:
            self.ctext("PRESS ENTER OR CLICK", 214)
        self.draw_footer(lives=False)

    def draw_play(self):
        c = self.canvas
        self.draw_header()
        for i, sx in enumerate(SHIELD_XS):
            c.blit(self.shield_surf[i], (sx, SHIELD_Y))
        for a in self.aliens:
            if a.alive:
                c.blit(self.spr["alien"][a.kind][a.frame], (a.left, a.y))
        if self.ufo:
            c.blit(self.spr["saucer"], (self.ufo["x"], SAUCER_Y))
        if self.state == "dying":
            c.blit(self.spr["player_exp"][(self.die_t // 6) % 2], (int(self.px), PLAYER_Y))
        elif self.state != "gameover" or self.lives > 0:
            if self.respawn <= 0 or (self.respawn // 4) % 2 == 0:
                c.blit(self.spr["cannon"], (int(self.px), PLAYER_Y))
        if self.pshot:
            c.blit(self.spr["pshot"], tuple(self.pshot))
        for s in self.ashots:
            c.blit(self.spr["shots"][s.kind][(s.t // 4) % 2], (s.x, s.y))
        for f in self.fx:
            if "text" in f:
                self.text(f["text"], int(f["x"]), f["y"])
            else:
                c.blit(f["spr"], (int(f["x"]), int(f["y"])))
        self.draw_footer()
        if self.state == "gameover":
            self.ctext("GAME OVER", 104)
        if self.paused:
            self.ctext("PAUSED", 128)

    def render(self):
        self.canvas.fill(BLACK)
        if self.state == "title":
            self.draw_title()
        else:
            self.draw_play()
        if self.overlay:  # the cabinet's red / green cellophane
            self.canvas.fill((255, 0, 0), (0, 32, W, 24), special_flags=pygame.BLEND_RGB_MULT)
            self.canvas.fill((0, 255, 0), (0, 184, W, H - 184), special_flags=pygame.BLEND_RGB_MULT)
        win = pygame.display.get_surface()
        ww, wh = win.get_size()
        sc = max(1, min(ww // W, wh // H))
        win.fill(BLACK)
        ox, oy = (ww - W * sc) // 2, (wh - H * sc) // 2
        win.blit(pygame.transform.scale(self.canvas, (W * sc, H * sc)), (ox, oy))
        self.view = (ox, oy, sc)
        pygame.display.flip()

    def to_logical(self, pos):
        ox, oy, sc = self.view
        return (pos[0] - ox) / sc, (pos[1] - oy) / sc

    # ---- main loop ----
    def handle(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                if self.state == "title":
                    return False
                self.stop_ufo()
                self.save_hi()
                self.state = "title"
            elif e.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                if self.state in ("title", "gameover"):
                    self.start_game()
            elif e.key == pygame.K_SPACE:
                if self.state == "title":
                    self.start_game()
                else:
                    self.fire_edge = True
            elif e.key == pygame.K_p and self.state == "play":
                self.paused = not self.paused
            elif e.key == pygame.K_c:
                self.overlay = not self.overlay
            elif e.key == pygame.K_m:
                self.audio.muted = not self.audio.muted
                if self.audio.muted and self.ufo_ch:
                    self.ufo_ch.stop()
            elif e.key == pygame.K_F11:
                pygame.display.toggle_fullscreen()
        elif e.type == pygame.MOUSEMOTION:
            self.mouse_x = self.to_logical(e.pos)[0]
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            if self.state in ("title", "gameover"):
                self.start_game()
            else:
                self.fire_edge = True
        return True

    def run(self):
        acc = 0.0
        running = True
        try:
            while running:
                acc += min(0.1, self.clock.tick(FPS * 2) / 1000)
                for e in pygame.event.get():
                    if e.type == pygame.QUIT or self.handle(e) is False:
                        running = False
                steps = 0
                while acc >= 1 / FPS and steps < 5:
                    acc -= 1 / FPS
                    steps += 1
                    if not self.paused:
                        self.update()
                self.render()
        finally:
            self.save_hi()
            pygame.quit()


def main():
    Game().run()


if __name__ == "__main__":
    main()
    sys.exit(0)
