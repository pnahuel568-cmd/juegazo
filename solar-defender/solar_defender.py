import pygame
import sys
import random
import math
import os
import json
import time

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
SOUNDS_DIR = os.path.join(BASE_DIR, "assets", "sounds")
DATA_DIR = os.path.join(BASE_DIR, "data")
PLAYERS_FILE = os.path.join(DATA_DIR, "players_data.txt")
CONFIG_FILE = os.path.join(DATA_DIR, "config.txt")
SPACE_PACK = os.path.join(ASSETS_DIR, "spacegame_asset_pack")
VOID_EARTH_DIR = os.path.join(ASSETS_DIR, "Foozle_2DS0015_Void_EnvironmentPack")

W, H = 1024, 768
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Solar Defender - Arcade Edition")
clock = pygame.time.Clock()

BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
VERDE = (0, 255, 100)
CIAN = (0, 255, 255)
ROJO = (255, 60, 60)
AMARILLO = (255, 255, 0)
NARANJA = (255, 160, 40)
MORADO = (160, 100, 255)
DORADO = (255, 215, 0)
ROSA = (255, 100, 180)
AZUL = (80, 170, 255)
GRIS = (100, 100, 120)
FONDO = (5, 5, 25)
AZUL_OSCURO = (20, 30, 60)

font_titulo = pygame.font.Font(None, 90)
font_sub = pygame.font.Font(None, 42)
font_planeta = pygame.font.Font(None, 36)
font_opcion = pygame.font.Font(None, 40)
font_chica = pygame.font.Font(None, 24)
font_med = pygame.font.Font(None, 32)
font_grande = pygame.font.Font(None, 64)
font_pequeña = pygame.font.Font(None, 20)

HIGH_SCORE = 0
DIFFICULTY = "normal"
UPGRADE_SIZE = 0
UPGRADE_SPEED = 0
UPGRADE_DAMAGE = 0
UPGRADE_HEALTH = 0

SHIPS = [
    {"nombre": "Rapido", "desc": "Rapido, liviano, versatil", "vel": 7, "hp": 3, "dmg": 1, "disparos": 1, "delay": 12, "color": CIAN},
    {"nombre": "Potente", "desc": "Golpea duro, velocidad media", "vel": 4, "hp": 5, "dmg": 2, "disparos": 1, "delay": 18, "color": ROJO},
    {"nombre": "Doble", "desc": "Dos disparos a la vez", "vel": 5, "hp": 4, "dmg": 1, "disparos": 2, "delay": 14, "color": VERDE},
    {"nombre": "Velociraptor", "desc": "Velocidad extrema", "vel": 9, "hp": 2, "dmg": 1, "disparos": 1, "delay": 8, "color": AMARILLO},
    {"nombre": "Tank", "desc": "Alta defensa", "vel": 3, "hp": 8, "dmg": 1, "disparos": 1, "delay": 20, "color": NARANJA},
    {"nombre": "Falcon", "desc": "Balanceado", "vel": 6, "hp": 4, "dmg": 1, "disparos": 1, "delay": 10, "color": AZUL},
    {"nombre": "Sirena", "desc": "Disparo multiple", "vel": 5, "hp": 3, "dmg": 1, "disparos": 3, "delay": 16, "color": ROSA},
    {"nombre": "Martillo", "desc": "Golpe pesado", "vel": 4, "hp": 6, "dmg": 3, "disparos": 1, "delay": 25, "color": MORADO},
    {"nombre": "Titan", "desc": "El mas fuerte", "vel": 3, "hp": 10, "dmg": 2, "disparos": 2, "delay": 22, "color": DORADO},
]

DIFICULTADES = {"facil": 0.6, "normal": 1.0, "dificil": 1.5}

MEDALLAS = ["BRONCE", "PLATA", "ORO", "RUBI", "DIAMANTE", "TITAN"]
MEDALLA_COLORS = {
    "BRONCE": (180, 120, 60), "PLATA": (180, 190, 210), "ORO": DORADO,
    "RUBI": ROJO, "DIAMANTE": CIAN, "TITAN": MORADO
}

QUIZ_QUESTIONS = [
    {"q": "El Sol es...", "opts": ["una estrella", "un planeta", "una flor"], "ans": 0},
    {"q": "Cual es el planeta mas grande?", "opts": ["Jupiter", "Saturno", "Neptuno"], "ans": 0},
    {"q": "De que color es Marte?", "opts": ["Rojo", "Azul", "Amarillo"], "ans": 0},
    {"q": "Que planeta tiene anillos?", "opts": ["Saturno", "Jupiter", "Neptuno"], "ans": 0},
    {"q": "Cual es el planeta mas cerca del Sol?", "opts": ["Mercurio", "Neptuno", "Venus"], "ans": 0},
    {"q": "Cuantos planetas hay?", "opts": ["8", "3", "100"], "ans": 0},
    {"q": "La Tierra gira alrededor de...", "opts": ["el Sol", "la Luna", "una nube"], "ans": 0},
    {"q": "Como se llama el planeta rojo?", "opts": ["Marte", "Venus", "Jupiter"], "ans": 0},
    {"q": "Que vemos en el cielo de noche?", "opts": ["La Luna", "El Sol", "Un arcoiris"], "ans": 0},
    {"q": "Donde vivimos?", "opts": ["En la Tierra", "En Marte", "En la Luna"], "ans": 0},
]

BOSS_NAMES = [
    "FENIX SOLAR", "ACIDA REINA", "GUARDIAN MECANICO", "GENERAL DE GUERRA",
    "TITAN TORMENTA", "MAESTRO ANULAR", "EMPERATRIZ HIELO", "REY DEL VACIO"
]

BOSS_COLORS = [
    (255, 150, 50), (200, 200, 50), (100, 200, 255), (220, 50, 50),
    (255, 200, 80), (200, 180, 100), (130, 220, 255), (100, 60, 200)
]

PLANET_NAMES = [
    "Mercurio", "Venus", "Tierra", "Marte",
    "Jupiter", "Saturno", "Urano", "Neptuno"
]

class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.enabled = True
        self.ambient_channel = None
        self._load()

    def _load(self):
        files = {
            "shoot": "shoot.wav", "explosion": "explosion.wav", "powerup": "powerup.wav",
            "menu_select": "menu_select.wav", "hit": "hit.wav", "victory": "victory.wav",
            "gameover": "gameover.wav", "ambient": "ambient.wav"
        }
        for name, fname in files.items():
            path = os.path.join(SOUNDS_DIR, fname)
            if os.path.exists(path):
                try:
                    self.sounds[name] = pygame.mixer.Sound(path)
                    self.sounds[name].set_volume(0.5)
                except:
                    pass

    def play(self, name, vol=0.5):
        if not self.enabled or name not in self.sounds:
            return
        try:
            ch = self.sounds[name].play()
            if ch:
                ch.set_volume(vol)
        except:
            pass

    def start_ambient(self):
        if "ambient" in self.sounds and self.enabled:
            self.ambient_channel = self.sounds["ambient"].play(loops=-1)
            if self.ambient_channel:
                self.ambient_channel.set_volume(0.3)

    def stop_ambient(self):
        if self.ambient_channel:
            try:
                self.ambient_channel.stop()
            except:
                pass
            self.ambient_channel = None

    def stop(self):
        pygame.mixer.stop()

sound_mgr = SoundManager()

BOSS_SPRITE_DIR = os.path.join(ASSETS_DIR, "boss_sprites")

class AssetsManager:
    def __init__(self):
        self.asteroids = []
        self.planets = []
        self.ships = []
        self.enemy_ships = []
        self.boss_sprites = []
        self.void_earth = None
        self.splash = None
        self._load()

    def _load(self):
        self.splash = self._load_img(os.path.join(ASSETS_DIR, "splash.png"), (W, H))
        for i in range(1, 6):
            img = self._load_img(os.path.join(SPACE_PACK, f"asteroid_{i}.png"))
            if img:
                self.asteroids.append(img)
        for i in range(1, 8):
            img = self._load_img(os.path.join(SPACE_PACK, f"planet_{i}.png"))
            if img:
                self.planets.append(img)
        for i in range(1, 3):
            img = self._load_img(os.path.join(SPACE_PACK, f"player_spaceship_{i}.png"))
            if img:
                self.ships.append(img)
        for i in range(1, 8):
            img = self._load_img(os.path.join(SPACE_PACK, f"enemy_spaceship_{i}.png"))
            if img:
                self.enemy_ships.append(img)
        if os.path.isdir(BOSS_SPRITE_DIR):
            for i in range(8):
                img = self._load_img(os.path.join(BOSS_SPRITE_DIR, f"boss_{i:02d}_*.png"))
                if img is None:
                    for fname in os.listdir(BOSS_SPRITE_DIR):
                        if fname.startswith(f"boss_{i:02d}_") and fname.endswith(".png"):
                            img = self._load_img(os.path.join(BOSS_SPRITE_DIR, fname))
                            break
                if img:
                    self.boss_sprites.append(img)

    def _load_img(self, path, scale=None):
        if not os.path.exists(path):
            return None
        try:
            img = pygame.image.load(path).convert_alpha()
            if scale:
                img = pygame.transform.scale(img, scale)
            return img
        except:
            return None

assets_mgr = AssetsManager()

class Star:
    def __init__(self):
        self.x = random.randint(0, W)
        self.y = random.randint(0, H)
        self.r = random.uniform(0.5, 2.5)
        self.speed = random.uniform(0.2, 1.5)
        self.brightness = random.randint(100, 255)
        self.phase = random.uniform(0, math.pi * 2)

    def update(self):
        self.y += self.speed
        if self.y > H + 5:
            self.y = -5
            self.x = random.randint(0, W)

    def draw(self, screen, ticks):
        b = int((math.sin(ticks * 0.003 + self.phase) * 0.3 + 0.7) * self.brightness)
        pygame.draw.circle(screen, (b, b, b), (int(self.x), int(self.y)), int(self.r))

class Background:
    def __init__(self):
        self.stars = [Star() for _ in range(80)]
        self.planets = []
        for p in assets_mgr.planets:
            if p:
                self.planets.append({"img": p, "x": random.randint(0, W), "y": random.randint(-200, H), "speed": random.uniform(0.1, 0.3)})
        self.bg_img = None
        bg_path = os.path.join(ASSETS_DIR, "space_background.png")
        if os.path.exists(bg_path):
            try:
                self.bg_img = pygame.image.load(bg_path).convert()
                self.bg_img = pygame.transform.scale(self.bg_img, (W, H))
            except:
                pass

    def update(self):
        for s in self.stars:
            s.update()
        for p in self.planets:
            p["y"] += p["speed"]
            if p["y"] > H + 100:
                p["y"] = -100
                p["x"] = random.randint(0, W)

    def draw(self, screen, ticks):
        if self.bg_img:
            screen.blit(self.bg_img, (0, 0))
        else:
            screen.fill(FONDO)
        for s in self.stars:
            s.draw(screen, ticks)
        for p in self.planets:
            img = pygame.transform.scale(p["img"], (50, 50))
            screen.blit(img, (int(p["x"]), int(p["y"])))

def glow_rect(screen, x, y, w, h, color, radius=8, glow_size=6):
    for g in range(glow_size, 0, -1):
        alpha = int(30 * (1 - g / glow_size))
        s = pygame.Surface((w + g * 2, h + g * 2), pygame.SRCALPHA)
        pygame.draw.rect(s, (*color[:3], alpha), s.get_rect(), border_radius=radius)
        screen.blit(s, (x - g, y - g))
    pygame.draw.rect(screen, color, (x, y, w, h), border_radius=radius)
    pygame.draw.rect(screen, BLANCO, (x, y, w, h), 2, border_radius=radius)

def neon_text(screen, text, font, color, x, y, glow=True):
    if glow:
        for ox, oy in [(-2, -2), (2, -2), (-2, 2), (2, 2), (0, -3), (0, 3), (-3, 0), (3, 0)]:
            g = font.render(text, True, (*color[:3], 60))
            screen.blit(g, (x + ox, y + oy))
    t = font.render(text, True, color)
    screen.blit(t, (x, y))

class Button:
    def __init__(self, x, y, w, h, text, color=AZUL, hover_color=CIAN, text_color=BLANCO, font=font_opcion):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.text_color = text_color
        self.font = font
        self.hover = False

    def draw(self, screen):
        c = self.hover_color if self.hover else self.color
        glow_rect(screen, self.rect.x, self.rect.y, self.rect.w, self.rect.h, c)
        txt = self.font.render(self.text, True, self.text_color)
        screen.blit(txt, (self.rect.centerx - txt.get_width() // 2, self.rect.centery - txt.get_height() // 2))

    def update(self, mouse_pos):
        self.hover = self.rect.collidepoint(mouse_pos)

    def clicked(self, mouse_pos):
        return self.rect.collidepoint(mouse_pos)

class Particle:
    def __init__(self, x, y, vx, vy, color, life, size=2):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.life = life
        self.max_life = life
        self.size = size
        self.active = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.97
        self.vy *= 0.97
        self.life -= 1
        if self.life <= 0:
            self.active = False

    def draw(self, screen):
        if not self.active:
            return
        alpha = int((self.life / self.max_life) * 255)
        s = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (*self.color, alpha), (self.size, self.size), max(1, int(self.size * (self.life / self.max_life))))
        screen.blit(s, (int(self.x - self.size), int(self.y - self.size)))

class ParticleSystem:
    def __init__(self):
        self.particles = []

    def emit(self, x, y, count, color, life_range=(15, 40), speed_range=(1, 5), size=2):
        for _ in range(count):
            ang = random.uniform(0, math.pi * 2)
            speed = random.uniform(*speed_range)
            self.particles.append(Particle(x, y, math.cos(ang) * speed, math.sin(ang) * speed, color, random.randint(*life_range), size))

    def update(self):
        self.particles = [p for p in self.particles if p.active]
        for p in self.particles:
            p.update()

    def draw(self, screen):
        for p in self.particles:
            p.draw(screen)

particles = ParticleSystem()

class Bullet:
    def __init__(self, x, y, vx, vy, color=CIAN, damage=1, friendly=True, size=4):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.color = color
        self.damage = damage
        self.friendly = friendly
        self.size = size
        self.active = True

    def update(self):
        self.x += self.vx
        self.y += self.vy
        if self.x < -50 or self.x > W + 50 or self.y < -50 or self.y > H + 50:
            self.active = False

    def draw(self, screen):
        if not self.active:
            return
        pygame.draw.circle(screen, BLANCO, (int(self.x), int(self.y)), self.size)
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size + 2, 1)

class Explosion:
    def __init__(self, x, y, size=1.0):
        self.x = x
        self.y = y
        self.size = size
        self.frame = 0
        self.max_frames = 8
        self.active = True

    def update(self):
        self.frame += 1
        if self.frame >= self.max_frames:
            self.active = False

    def draw(self, screen):
        if not self.active:
            return
        r = int((self.frame + 1) * 8 * self.size)
        alpha = int(255 * (1 - self.frame / self.max_frames))
        s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (255, 200, 100, alpha), (r, r), r)
        pygame.draw.circle(s, (255, 100, 50, alpha), (r, r), int(r * 0.7))
        screen.blit(s, (int(self.x - r), int(self.y - r)))

class Player:
    def __init__(self, ship_idx=0):
        self.ship_idx = ship_idx
        ship = SHIPS[ship_idx]
        self.vel = ship["vel"]
        self.hp = ship["hp"]
        self.max_hp = ship["hp"]
        self.dmg = ship["dmg"]
        self.disparos = ship["disparos"]
        self.delay = ship["delay"]
        self.color = ship["color"]
        self.w = 32
        self.h = 36
        self.x = W // 2
        self.y = H - 80
        self.cooldown = 0
        self.invincible = 0
        self.lives = 3
        self.shoot_timer = 0
        self.power_level = 0
        self.shield = 0
        self.score = 0
        self.combo = 0
        self.size_lvl = 0
        self.speed_lvl = 0
        self.dmg_lvl = 0
        self.health_lvl = 0

    def update(self, keys):
        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx = -self.vel
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx = self.vel
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy = -self.vel
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy = self.vel
        self.x += dx
        self.y += dy
        self.x = max(self.w, min(W - self.w, self.x))
        self.y = max(self.h, min(H - self.h, self.y))
        if self.cooldown > 0:
            self.cooldown -= 1
        if self.invincible > 0:
            self.invincible -= 1
        if self.shoot_timer > 0:
            self.shoot_timer -= 1
        balas = []
        if keys[pygame.K_SPACE] and self.cooldown <= 0:
            self.cooldown = max(5, self.delay - self.speed_lvl * 2)
            dmg = self.dmg + self.dmg_lvl
            if self.disparos == 1:
                balas.append(Bullet(self.x, self.y - self.h, 0, -9, self.color, dmg))
            elif self.disparos == 2:
                balas.append(Bullet(self.x - 6, self.y - self.h, 0, -9, self.color, dmg))
                balas.append(Bullet(self.x + 6, self.y - self.h, 0, -9, self.color, dmg))
            elif self.disparos >= 3:
                balas.append(Bullet(self.x, self.y - self.h, 0, -9, self.color, dmg))
                balas.append(Bullet(self.x - 6, self.y - self.h, -0.8, -9, self.color, dmg))
                balas.append(Bullet(self.x + 6, self.y - self.h, 0.8, -9, self.color, dmg))
            sound_mgr.play("shoot", 0.3)
        return balas

    def draw(self, screen, ticks):
        if self.invincible > 0 and (self.invincible // 3) % 2 == 0:
            return
        if self.ship_idx < len(assets_mgr.ships) and assets_mgr.ships[self.ship_idx]:
            sprite = assets_mgr.ships[self.ship_idx]
            frame_w = sprite.get_width() // 7
            frame_idx = (ticks // 8) % 7
            try:
                frame = sprite.subsurface(frame_idx * frame_w, 0, frame_w, sprite.get_height())
                frame = pygame.transform.scale(frame, (int(frame_w * 1.5), int(sprite.get_height() * 1.5)))
                screen.blit(frame, (int(self.x - frame.get_width() // 2), int(self.y - frame.get_height() // 2)))
            except:
                self._draw_fallback(screen)
        else:
            self._draw_fallback(screen)
        if self.shield > 0:
            pygame.draw.circle(screen, CIAN, (int(self.x), int(self.y)), 30, 2)
            pygame.draw.circle(screen, (0, 255, 255, 60), (int(self.x), int(self.y)), 28, 1)

    def _draw_fallback(self, screen):
        x, y = int(self.x), int(self.y)
        punta = (x, y - self.h // 2)
        izq = (x - self.w // 2, y + self.h // 2)
        der = (x + self.w // 2, y + self.h // 2)
        pygame.draw.polygon(screen, self.color, [punta, izq, der])

    def get_rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

    def hit(self, dmg=1):
        if self.invincible > 0:
            return True
        if self.shield > 0:
            self.shield -= 1
            self.invincible = 20
            return True
        self.hp -= dmg
        self.invincible = 30
        if self.hp <= 0:
            self.lives -= 1
            if self.lives > 0:
                self.hp = self.max_hp + self.health_lvl
                self.x = W // 2
                self.y = H - 80
                self.invincible = 60
                return True
            return False
        return True

    def apply_upgrades(self, size_lvl, speed_lvl, dmg_lvl, health_lvl):
        self.size_lvl = size_lvl
        self.speed_lvl = speed_lvl
        self.dmg_lvl = dmg_lvl
        self.health_lvl = health_lvl
        self.vel = SHIPS[self.ship_idx]["vel"] + speed_lvl
        self.hp = SHIPS[self.ship_idx]["hp"] + health_lvl
        self.max_hp = self.hp

SHIP_SPRITE_MAP = {
    0: 0, 1: 0, 2: 1, 3: 1,
    4: 0, 5: 1, 6: 1, 7: 0, 8: 1
}

class Enemy:
    ENEMY_TYPES = [
        {"name": "chico", "hp": 1, "speed": 2, "points": 50, "color": (200, 80, 80)},
        {"name": "mediano", "hp": 2, "speed": 1.5, "points": 100, "color": (200, 200, 50)},
        {"name": "grande", "hp": 3, "speed": 1, "points": 150, "color": (200, 50, 200)},
        {"name": "gigante", "hp": 5, "speed": 0.8, "points": 300, "color": (150, 50, 200)},
    ]

    def __init__(self, x, y, etype=0, planet=0):
        data = self.ENEMY_TYPES[etype]
        self.x = x
        self.y = y
        self.hp = int(data["hp"] * (1 + planet * 0.2))
        self.max_hp = self.hp
        self.speed = data["speed"] + planet * 0.1
        self.points = data["points"]
        self.color = data["color"]
        self.etype = etype
        self.w = 36
        self.h = 36
        self.active = True
        self.vx = random.uniform(-0.5, 0.5)
        self.vy = random.uniform(1, 2.5) * (1 + planet * 0.1)
        self.shoot_timer = random.randint(40, 120)
        self.hurt_timer = 0
        self.rotation = 0
        self.wobble = random.uniform(0, math.pi * 2)

    def update(self, player_x, player_y):
        self.x += self.vx
        self.y += self.vy
        self.wobble += 0.03
        self.x += math.sin(self.wobble) * 0.5
        self.rotation += 2
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        if self.y > H + 50 or self.x < -50 or self.x > W + 50:
            self.active = False
        self.shoot_timer -= 1
        bala = None
        if self.shoot_timer <= 0 and self.y > 0 and self.y < H:
            ang = math.atan2(player_y - self.y, player_x - self.x)
            bala = Bullet(self.x, self.y, math.cos(ang) * 4, math.sin(ang) * 4, ROJO, 1, False, 3)
            self.shoot_timer = random.randint(60, 150)
        return bala

    def draw(self, screen):
        if not self.active:
            return
        x, y = int(self.x), int(self.y)
        if self.hurt_timer > 0 and self.hurt_timer % 4 < 2:
            return
        if assets_mgr.enemy_ships:
            sprite_idx = min(self.etype, len(assets_mgr.enemy_ships) - 1)
            if sprite_idx < len(assets_mgr.enemy_ships) and assets_mgr.enemy_ships[sprite_idx]:
                sprite = assets_mgr.enemy_ships[sprite_idx]
                fw = sprite.get_width() // 7
                fi = (self.rotation // 8) % 7
                try:
                    frame = sprite.subsurface(fi * fw, 0, fw, sprite.get_height())
                    frame = pygame.transform.scale(frame, (self.w + 8, self.h + 8))
                    screen.blit(frame, (x - frame.get_width() // 2, y - frame.get_height() // 2))
                except:
                    self._draw_fallback(screen)
            else:
                self._draw_fallback(screen)
        else:
            self._draw_fallback(screen)
        if self.max_hp > 1:
            bw = self.w
            pygame.draw.rect(screen, (50, 20, 20), (x - bw // 2, y - self.h // 2 - 8, bw, 3))
            pygame.draw.rect(screen, (255, 80, 80), (x - bw // 2, y - self.h // 2 - 8, int(bw * self.hp / self.max_hp), 3))

    def _draw_fallback(self, screen):
        x, y = int(self.x), int(self.y)
        if self.etype == 0:
            pygame.draw.polygon(screen, self.color, [(x, y + self.h // 2), (x - self.w // 2, y - self.h // 2), (x + self.w // 2, y - self.h // 2)])
        elif self.etype == 1:
            pygame.draw.polygon(screen, self.color, [(x, y - self.h // 2), (x + self.w // 2, y), (x, y + self.h // 2), (x - self.w // 2, y)])
        else:
            pts = [(x + math.cos(math.radians(i * 60)) * self.w // 2, y + math.sin(math.radians(i * 60)) * self.h // 2) for i in range(6)]
            pygame.draw.polygon(screen, self.color, pts)

    def get_rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

    def hit(self, dmg=1):
        self.hp -= dmg
        self.hurt_timer = 8
        if self.hp <= 0:
            self.active = False
            return True
        return False

class Asteroid:
    def __init__(self, planet=0):
        self.x = random.randint(0, W)
        self.y = -40
        self.radius = random.randint(18, 35)
        self.vx = random.uniform(-1, 1) * (1 + planet * 0.1)
        self.vy = random.uniform(1.5, 4) * (1 + planet * 0.1)
        self.rotation = random.uniform(-3, 3)
        self.angle = random.randint(0, 360)
        self.active = True
        self.hp = 1
        self.sprite_idx = random.randint(0, len(assets_mgr.asteroids) - 1) if assets_mgr.asteroids else -1

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.angle += self.rotation
        if self.y > H + 60 or self.x < -60 or self.x > W + 60:
            self.active = False

    def draw(self, screen):
        if not self.active:
            return
        if self.sprite_idx >= 0 and self.sprite_idx < len(assets_mgr.asteroids):
            sprite = assets_mgr.asteroids[self.sprite_idx]
            rot = pygame.transform.rotate(sprite, self.angle)
            rot = pygame.transform.scale(rot, (self.radius * 2, self.radius * 2))
            screen.blit(rot, (int(self.x - self.radius), int(self.y - self.radius)))
        else:
            points = []
            for i in range(8):
                ang = math.radians(self.angle + i * 45)
                r = self.radius * random.uniform(0.7, 1.0)
                points.append((int(self.x + math.cos(ang) * r), int(self.y + math.sin(ang) * r)))
            if len(points) >= 3:
                pygame.draw.polygon(screen, (120, 100, 80), points)
                pygame.draw.polygon(screen, (60, 50, 40), points, 2)

    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

class PowerUp:
    TYPES = ["health", "shield", "rapid", "triple", "damage", "speed"]

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.ptype = random.choice(self.TYPES)
        self.active = True
        self.w = 20
        self.h = 20
        self.vy = 1.5
        self.color_map = {
            "health": VERDE, "shield": CIAN, "rapid": AMARILLO,
            "triple": MORADO, "damage": ROJO, "speed": NARANJA
        }
        self.label_map = {
            "health": "+HP", "shield": "SHD", "rapid": "RPD",
            "triple": "x3", "damage": "DMG", "speed": "SPD"
        }

    def update(self):
        self.y += self.vy
        if self.y > H + 30:
            self.active = False

    def draw(self, screen):
        if not self.active:
            return
        c = self.color_map.get(self.ptype, BLANCO)
        pygame.draw.rect(screen, c, (int(self.x - self.w // 2), int(self.y - self.h // 2), self.w, self.h), border_radius=4)
        pygame.draw.rect(screen, BLANCO, (int(self.x - self.w // 2), int(self.y - self.h // 2), self.w, self.h), 2, border_radius=4)
        txt = font_pequeña.render(self.label_map.get(self.ptype, "?"), True, NEGRO)
        screen.blit(txt, (int(self.x - txt.get_width() // 2), int(self.y - txt.get_height() // 2)))

    def get_rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

class Boss:
    def __init__(self, planet=0):
        self.planet = planet
        self.name = BOSS_NAMES[planet]
        self.color = BOSS_COLORS[planet]
        self.x = W // 2
        self.y = -80
        self.target_x = W // 2
        self.target_y = 100
        self.w = 80
        self.h = 60
        self.hp = 20 + planet * 8
        self.max_hp = self.hp
        self.active = True
        self.entering = True
        self.phase = 0
        self.attack_cooldown = 60
        self.move_timer = 0
        self.anim_timer = 0
        self.shoot_angle = 0
        self.direction = random.choice([-1, 1])
        self.hurt_timer = 0

    def update(self, player_x, player_y, ticks):
        self.anim_timer += 1
        if self.hurt_timer > 0:
            self.hurt_timer -= 1
        if self.entering:
            self.y += 2
            if self.y >= self.target_y:
                self.entering = False
            return None
        self.move_timer += 1
        if self.move_timer > 60 and self.phase < 3:
            self.direction = random.choice([-1, 1])
            self.move_timer = 0
        self.x += self.direction * 0.8
        if self.x < 100:
            self.x = 100
            self.direction = 1
        elif self.x > W - 100:
            self.x = W - 100
            self.direction = -1
        self.y += math.sin(ticks * 0.003) * 0.5
        self.phase = min(3, int((1 - self.hp / self.max_hp) * 4))
        self.attack_cooldown -= 1
        balas = []
        if self.attack_cooldown <= 0:
            if self.phase == 0:
                for i in range(5):
                    ang = math.pi / 2 + (i - 2) * 0.25
                    balas.append(Bullet(self.x, self.y + self.h // 2, math.cos(ang) * 3, math.sin(ang) * 3, self.color, 1, False, 4))
                self.attack_cooldown = 50
            elif self.phase == 1:
                ang = math.atan2(player_y - self.y, player_x - self.x)
                for i in range(3):
                    a = ang + (i - 1) * 0.15
                    balas.append(Bullet(self.x, self.y + self.h // 2, math.cos(a) * 4, math.sin(a) * 4, self.color, 1, False, 5))
                self.attack_cooldown = 40
            elif self.phase == 2:
                for i in range(8):
                    ang = (i / 8) * math.pi * 2 + ticks * 0.003
                    balas.append(Bullet(self.x, self.y + self.h // 2, math.cos(ang) * 2.5, math.sin(ang) * 2.5, self.color, 1, False, 3))
                self.attack_cooldown = 60
            else:
                self.direction = (player_x - self.x) * 0.02
                for i in range(4):
                    ang = math.pi / 2 + (i - 1.5) * 0.2
                    balas.append(Bullet(self.x, self.y + self.h // 2, math.cos(ang) * 3.5, math.sin(ang) * 3.5, self.color, 1, False, 4))
                self.attack_cooldown = 45
        return balas if balas else None

    def draw(self, screen, ticks):
        if not self.active:
            return
        x, y = int(self.x), int(self.y)
        if self.hurt_timer > 0 and self.hurt_timer % 4 < 2:
            return
        sprite = assets_mgr.boss_sprites[self.planet] if self.planet < len(assets_mgr.boss_sprites) else None
        if sprite:
            scale = max(self.w / sprite.get_width(), self.h / sprite.get_height()) * 1.5
            sw = int(sprite.get_width() * scale)
            sh = int(sprite.get_height() * scale)
            sprite_scaled = pygame.transform.scale(sprite, (sw, sh))
            screen.blit(sprite_scaled, (x - sw // 2, y - sh // 2))
        else:
            for g in range(8, 0, -1):
                alpha = int(30 * (1 - g / 8))
                s = pygame.Surface((self.w + g * 4, self.h + g * 4), pygame.SRCALPHA)
                pygame.draw.ellipse(s, (*self.color, alpha), s.get_rect())
                screen.blit(s, (x - self.w // 2 - g * 2, y - self.h // 2 - g * 2))
            pts = []
            for i in range(8):
                ang = math.radians(i * 45 + self.anim_timer * 1.5)
                r = self.w // 2 + int(math.sin(ang * 2 + self.anim_timer * 0.05) * 8)
                pts.append((int(x + math.cos(ang) * r), int(y + math.sin(ang) * r * 0.7)))
            pygame.draw.polygon(screen, self.color, pts)
            pygame.draw.polygon(screen, BLANCO, pts, 2)
            pygame.draw.circle(screen, BLANCO, (x, y), 12)
            pygame.draw.circle(screen, (0, 0, 0), (x, y), 8)
        if not self.entering:
            bw, bh = 350, 12
            bx = (W - bw) // 2
            by = 15
            pygame.draw.rect(screen, (30, 10, 10), (bx, by, bw, bh), border_radius=4)
            pct = self.hp / self.max_hp
            if pct > 0.5:
                c = VERDE
            elif pct > 0.25:
                c = AMARILLO
            else:
                c = ROJO
            pygame.draw.rect(screen, c, (bx + 2, by + 2, int((bw - 4) * pct), bh - 4), border_radius=3)
            txt_nombre = font_med.render(self.name, True, self.color)
            screen.blit(txt_nombre, ((W - txt_nombre.get_width()) // 2, by - 22))
            fase_txt = font_pequeña.render(f"FASE {self.phase + 1}", True, BLANCO)
            screen.blit(fase_txt, ((W - fase_txt.get_width()) // 2, by + bh + 4))

    def get_rect(self):
        return pygame.Rect(self.x - self.w // 2, self.y - self.h // 2, self.w, self.h)

    def hit(self, dmg=1):
        self.hp -= dmg
        self.hurt_timer = 6
        if self.hp <= 0:
            self.active = False
            return True
        return False

class SolarMenu:
    def __init__(self):
        self.buttons = [
            Button(W // 2 - 120, 450, 240, 55, "JUGAR", CIAN, BLANCO),
            Button(W // 2 - 120, 520, 240, 55, "SALIR", (60, 60, 80), ROJO),
        ]
        self.bg = Background()
        self.scanlines = pygame.Surface((W, H), pygame.SRCALPHA)
        for y in range(0, H, 4):
            pygame.draw.line(self.scanlines, (0, 0, 0, 15), (0, y), (W, y))
        self.glow_pulse = 0

    def update(self, mouse_pos, clicks):
        for b in self.buttons:
            b.update(mouse_pos)
        for b in self.buttons:
            if b.clicked(mouse_pos) and clicks[0]:
                sound_mgr.play("menu_select")
                if b.text == "JUGAR":
                    return "select"
                elif b.text == "SALIR":
                    return "exit"
        self.glow_pulse = math.sin(pygame.time.get_ticks() * 0.002) * 0.3 + 0.7
        return "menu"

    def draw(self, screen, ticks):
        self.bg.draw(screen, ticks)
        cx = W // 2

        for g in range(20, 0, -1):
            alpha = int(8 * (1 - g / 20) * self.glow_pulse)
            s = pygame.Surface((W, H), pygame.SRCALPHA)
            pygame.draw.rect(s, (0, 150, 255, alpha), (cx - 200 - g, 70 - g, 400 + g * 2, 110 + g * 2), border_radius=20)
            screen.blit(s, (0, 0))

        titulo = font_titulo.render("SOLAR DEFENDER", True, BLANCO)
        for ox, oy in [(0, 0), (-2, -2), (2, -2), (-2, 2), (2, 2), (-4, 0), (4, 0), (0, -4), (0, 4)]:
            glow = (0, 120 + int(135 * self.glow_pulse), 255, 60) if ox != 0 or oy != 0 else None
            if glow:
                gs = font_titulo.render("SOLAR DEFENDER", True, glow[:3])
                gsurf = pygame.Surface(gs.get_size(), pygame.SRCALPHA)
                gsurf.blit(gs, (0, 0))
                gsurf.set_alpha(glow[3])
                screen.blit(gsurf, (cx - titulo.get_width() // 2 + ox, 80 + oy))
        screen.blit(titulo, (cx - titulo.get_width() // 2, 80))

        pygame.draw.line(screen, (0, 150, 255, int(180 * self.glow_pulse)), (cx - 180, 135), (cx + 180, 135), 1)

        subtitulo = font_sub.render("ARCADE EDITION", True, CIAN)
        st_x = cx - subtitulo.get_width() // 2
        neon_text(screen, "ARCADE EDITION", font_sub, CIAN, st_x, 148)

        for g in range(12, 0, -1):
            alpha = int(15 * (1 - g / 12))
            s = pygame.Surface((240 + g * 4, 55 + g * 4), pygame.SRCALPHA)
            pygame.draw.rect(s, (0, 100, 200, alpha), s.get_rect(), border_radius=10)
            screen.blit(s, (W // 2 - 120 - g * 2, 450 - g * 2))

        for b in self.buttons:
            b.draw(screen)

        screen.blit(self.scanlines, (0, 0))

        version = font_pequeña.render("v2.0 - Arcade Edition", True, (60, 60, 80))
        screen.blit(version, (W - version.get_width() - 10, H - 25))

        instrucciones = font_pequeña.render("WASD/FLECHAS: Moverse  |  SPACE: Disparar", True, (60, 60, 80))
        screen.blit(instrucciones, (cx - instrucciones.get_width() // 2, H - 45))

class AstronautSelectScreen:
    def __init__(self):
        self.nombre = ""
        self.edad = ""
        self.genero = "masculino"
        self.selected_ship = 0
        self.step = 0
        self.error = ""
        self.generos = ["masculino", "femenino", "otro"]
        self.genero_idx = 0
        self.show_cursor = True
        self.cursor_timer = 0
        self.active_field = 0
        self.dificultad_idx = 1
        self.dificultades = ["facil", "normal", "dificil"]
        self.bg = Background()

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.step == 0:
                if event.key == pygame.K_RETURN:
                    if len(self.nombre) < 2:
                        self.error = "Nombre muy corto"
                    else:
                        self.step = 1
                        self.error = ""
                elif event.key == pygame.K_BACKSPACE:
                    self.nombre = self.nombre[:-1]
                elif event.unicode.isprintable() and len(self.nombre) < 15:
                    self.nombre += event.unicode
            elif self.step == 1:
                if event.key == pygame.K_RETURN:
                    if not self.edad.isdigit() or int(self.edad) < 3 or int(self.edad) > 99:
                        self.error = "Edad invalida (3-99)"
                    else:
                        self.step = 2
                        self.error = ""
                elif event.key == pygame.K_BACKSPACE:
                    self.edad = self.edad[:-1]
                elif event.unicode.isdigit() and len(self.edad) < 2:
                    self.edad += event.unicode
            elif self.step == 2:
                if event.key == pygame.K_LEFT:
                    self.genero_idx = (self.genero_idx - 1) % len(self.generos)
                    self.genero = self.generos[self.genero_idx]
                    sound_mgr.play("menu_select")
                elif event.key == pygame.K_RIGHT:
                    self.genero_idx = (self.genero_idx + 1) % len(self.generos)
                    self.genero = self.generos[self.genero_idx]
                    sound_mgr.play("menu_select")
                elif event.key == pygame.K_RETURN:
                    self.step = 3
                    self.error = ""
            elif self.step == 4:
                if event.key == pygame.K_LEFT:
                    self.selected_ship = (self.selected_ship - 1) % len(SHIPS)
                    sound_mgr.play("menu_select")
                elif event.key == pygame.K_RIGHT:
                    self.selected_ship = (self.selected_ship + 1) % len(SHIPS)
                    sound_mgr.play("menu_select")
                elif event.key == pygame.K_RETURN:
                    sound_mgr.play("menu_select")
                    return "start"
            elif self.step == 3:
                if event.key == pygame.K_LEFT:
                    self.dificultad_idx = (self.dificultad_idx - 1) % len(self.dificultades)
                    sound_mgr.play("menu_select")
                elif event.key == pygame.K_RIGHT:
                    self.dificultad_idx = (self.dificultad_idx + 1) % len(self.dificultades)
                    sound_mgr.play("menu_select")
                elif event.key == pygame.K_RETURN:
                    self.step = 4
                    self.error = ""
            if event.key == pygame.K_ESCAPE:
                return "back"
        return None

    def update(self, mouse_pos, clicks):
        pass

    def draw(self, screen, ticks):
        self.bg.draw(screen, ticks)
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        s.fill((0, 0, 0, 140))
        screen.blit(s, (0, 0))
        cx = W // 2
        neon_text(screen, "REGISTRO DE PILOTO", font_grande, CIAN, cx - 180, 30)
        self.cursor_timer += 1
        self.show_cursor = (self.cursor_timer // 20) % 2 == 0
        if self.step == 0:
            self._draw_nombre(screen, ticks, cx)
        elif self.step == 1:
            self._draw_edad(screen, ticks, cx)
        elif self.step == 2:
            self._draw_genero(screen, ticks, cx)
        elif self.step == 3:
            self._draw_dificultad(screen, ticks, cx)
        elif self.step == 4:
            self._draw_nave_selection(screen, ticks, cx)
        if self.error:
            err_txt = font_chica.render(self.error, True, ROJO)
            screen.blit(err_txt, (cx - err_txt.get_width() // 2, H - 100))

    def _draw_nombre(self, screen, ticks, cx):
        txt = font_sub.render("Ingresa tu nombre:", True, BLANCO)
        screen.blit(txt, (cx - txt.get_width() // 2, 180))
        input_w = 350
        input_h = 50
        ix, iy = cx - input_w // 2, 240
        glow_rect(screen, ix, iy, input_w, input_h, CIAN)
        nombre_txt = font_grande.render(self.nombre + ("|" if self.show_cursor else ""), True, BLANCO)
        screen.blit(nombre_txt, (ix + 15, iy + 8))
        inst = font_chica.render("ENTER para continuar  |  ESC para volver", True, GRIS)
        screen.blit(inst, (cx - inst.get_width() // 2, H - 60))
        screen.blit(font_chica.render("Paso 1/5 - Nombre", True, GRIS), (cx - 80, H - 35))

    def _draw_edad(self, screen, ticks, cx):
        txt = font_sub.render("Ingresa tu edad:", True, BLANCO)
        screen.blit(txt, (cx - txt.get_width() // 2, 180))
        input_w = 120
        input_h = 50
        ix, iy = cx - input_w // 2, 240
        glow_rect(screen, ix, iy, input_w, input_h, CIAN)
        edad_txt = font_grande.render(self.edad + ("|" if self.show_cursor else ""), True, BLANCO)
        screen.blit(edad_txt, (ix + 40, iy + 8))
        nav = font_chica.render("ENTER para continuar  |  ESC para volver", True, GRIS)
        screen.blit(nav, (cx - nav.get_width() // 2, H - 60))
        screen.blit(font_chica.render("Paso 2/5 - Edad", True, GRIS), (cx - 60, H - 35))

    def _draw_genero(self, screen, ticks, cx):
        txt = font_sub.render("Selecciona tu genero:", True, BLANCO)
        screen.blit(txt, (cx - txt.get_width() // 2, 180))
        gen_colors = {"masculino": AZUL, "femenino": ROSA, "otro": MORADO}
        gen_icons = {"masculino": "♂", "femenino": "♀", "otro": "⚧"}
        for i, g in enumerate(self.generos):
            x = cx + (i - 1) * 220
            y = 260
            sel = i == self.genero_idx
            color = gen_colors.get(g, CIAN)
            rw, rh = 180, 100
            if sel:
                glow_rect(screen, x, y, rw, rh, color, glow_size=6)
            pygame.draw.rect(screen, color if sel else (30, 35, 60), (x, y, rw, rh), border_radius=10)
            pygame.draw.rect(screen, color, (x, y, rw, rh), 2 if sel else 1, border_radius=10)
            icon_txt = font_grande.render(gen_icons.get(g, "?"), True, BLANCO if sel else GRIS)
            screen.blit(icon_txt, (x + rw // 2 - icon_txt.get_width() // 2, y + 15))
            name_txt = font_opcion.render(g.capitalize(), True, BLANCO if sel else GRIS)
            screen.blit(name_txt, (x + rw // 2 - name_txt.get_width() // 2, y + 60))
            if sel:
                pulso = int(math.sin(ticks * 0.005) * 4 + 6)
                pygame.draw.rect(screen, color, (x - pulso, y - pulso, rw + pulso * 2, rh + pulso * 2), 1, border_radius=10)
        nav = font_chica.render("<-  -> para cambiar    ENTER para continuar", True, GRIS)
        screen.blit(nav, (cx - nav.get_width() // 2, H - 60))
        screen.blit(font_chica.render("Paso 3/5 - Genero", True, GRIS), (cx - 65, H - 35))

    def _draw_dificultad(self, screen, ticks, cx):
        txt = font_sub.render("Selecciona dificultad:", True, BLANCO)
        screen.blit(txt, (cx - txt.get_width() // 2, 180))
        dif_names = {"facil": "FACIL", "normal": "NORMAL", "dificil": "DIFICIL"}
        dif_colors = {"facil": VERDE, "normal": AMARILLO, "dificil": ROJO}
        for i, d in enumerate(self.dificultades):
            x = cx + (i - 1) * 200
            y = 270
            sel = i == self.dificultad_idx
            color = dif_colors[d]
            rw, rh = 160, 50
            if sel:
                glow_rect(screen, x, y, rw, rh, color, glow_size=6)
            pygame.draw.rect(screen, color if sel else (30, 35, 60), (x, y, rw, rh), border_radius=10)
            pygame.draw.rect(screen, color, (x, y, rw, rh), 2 if sel else 1, border_radius=10)
            name_txt = font_opcion.render(dif_names[d], True, BLANCO if sel else GRIS)
            screen.blit(name_txt, (x + rw // 2 - name_txt.get_width() // 2, y + 10))
            if sel:
                pulso = int(math.sin(ticks * 0.005) * 4 + 6)
                pygame.draw.rect(screen, color, (x - pulso, y - pulso, rw + pulso * 2, rh + pulso * 2), 1, border_radius=10)
        nav = font_chica.render("<-  -> para cambiar    ENTER para continuar", True, GRIS)
        screen.blit(nav, (cx - nav.get_width() // 2, H - 60))
        screen.blit(font_chica.render("Paso 4/5 - Dificultad", True, GRIS), (cx - 70, H - 35))

    def _draw_nave_selection(self, screen, ticks, cx):
        txt = font_sub.render("Selecciona tu nave:", True, BLANCO)
        screen.blit(txt, (cx - txt.get_width() // 2, 100))
        for i, ship in enumerate(SHIPS):
            dx = i - self.selected_ship
            if abs(dx) > 2:
                continue
            x = cx + dx * 200
            y = 200
            alpha = 255 if dx == 0 else 100
            scale = 1.0 if dx == 0 else 0.7
            rw, rh = 180, 250
            if dx == 0:
                glow_rect(screen, x, y, rw, rh, ship["color"], glow_size=8)
            s = pygame.Surface((rw, rh), pygame.SRCALPHA)
            s.fill((10, 15, 35, alpha // 2))
            screen.blit(s, (x, y))
            pygame.draw.rect(screen, ship["color"] if dx == 0 else GRIS, (x, y, rw, rh), 2, border_radius=12)
            name_txt = font_planeta.render(ship["nombre"], True, BLANCO if dx == 0 else GRIS)
            screen.blit(name_txt, (x + rw // 2 - name_txt.get_width() // 2, y + 10))
            ship_sprite_idx = SHIP_SPRITE_MAP.get(i, 0)
            if ship_sprite_idx < len(assets_mgr.ships) and assets_mgr.ships[ship_sprite_idx]:
                sprite = assets_mgr.ships[ship_sprite_idx]
                fw = sprite.get_width() // 7
                frame = sprite.subsurface(0, 0, fw, sprite.get_height())
                frame = pygame.transform.scale(frame, (int(64 * scale), int(40 * scale)))
                if dx != 0:
                    frame.set_alpha(alpha)
                screen.blit(frame, (x + rw // 2 - frame.get_width() // 2, y + 50))
            stats = [
                f"VEL: {'|' * ship['vel']}",
                f"HP: {'|' * ship['hp']}",
                f"DMG: {'|' * ship['dmg']}",
                f"DISPAROS: {ship['disparos']}",
            ]
            for si, st in enumerate(stats):
                st_txt = font_pequeña.render(st, True, BLANCO if dx == 0 else GRIS)
                screen.blit(st_txt, (x + 15, y + 110 + si * 22))
            desc_txt = font_pequeña.render(ship["desc"], True, CIAN if dx == 0 else GRIS)
            screen.blit(desc_txt, (x + 15, y + 210))
        nav = font_chica.render("<-  -> para cambiar nave    ENTER para empezar", True, GRIS)
        screen.blit(nav, (cx - nav.get_width() // 2, H - 60))
        screen.blit(font_chica.render(f"Paso 5/5 - Nave     Piloto: {self.nombre}", True, GRIS), (cx - 140, H - 35))

class Quiz:
    def __init__(self):
        self.questions = random.sample(QUIZ_QUESTIONS, min(3, len(QUIZ_QUESTIONS)))
        self.q_idx = 0
        self.selected = -1
        self.correct = 0
        self.done = False
        self.show_result = 0
        self.result_correct = False

    def handle_event(self, event):
        if self.done:
            return
        if self.show_result > 0:
            if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.show_result = 0
                self.q_idx += 1
                self.selected = -1
                if self.q_idx >= len(self.questions):
                    self.done = True
            return
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_1, pygame.K_KP1):
                self.selected = 0
            elif event.key in (pygame.K_2, pygame.K_KP2):
                self.selected = 1
            elif event.key in (pygame.K_3, pygame.K_KP3):
                self.selected = 2
            if self.selected >= 0:
                q = self.questions[self.q_idx]
                self.result_correct = self.selected == q["ans"]
                if self.result_correct:
                    self.correct += 1
                self.show_result = 60

    def draw(self, screen, ticks):
        s = pygame.Surface((W, H), pygame.SRCALPHA)
        s.fill((0, 0, 0, 200))
        screen.blit(s, (0, 0))
        cx = W // 2
        neon_text(screen, "TRIVIA ESPACIAL", font_grande, DORADO, cx - 140, 60)
        if self.done:
            txt = font_sub.render(f"Acertaste {self.correct}/{len(self.questions)}!", True, VERDE)
            screen.blit(txt, (cx - txt.get_width() // 2, 250))
            if self.correct == len(self.questions):
                bonus = font_opcion.render("PERFECTO! +MEDALLA", True, DORADO)
                screen.blit(bonus, (cx - bonus.get_width() // 2, 310))
            return
        q = self.questions[self.q_idx]
        progress = font_chica.render(f"Pregunta {self.q_idx + 1}/{len(self.questions)}", True, GRIS)
        screen.blit(progress, (cx - progress.get_width() // 2, 120))

        q_box_h = 80
        glow_rect(screen, 100, 160, W - 200, q_box_h, AZUL)
        q_txt = font_planeta.render(q["q"], True, BLANCO)
        screen.blit(q_txt, (cx - q_txt.get_width() // 2, 160 + q_box_h // 2 - q_txt.get_height() // 2))

        for i, opt in enumerate(q["opts"]):
            y = 280 + i * 70
            color = (30, 35, 60)
            if self.selected == i:
                if self.show_result > 0:
                    color = VERDE if self.result_correct else ROJO
                else:
                    color = AZUL
            elif self.selected >= 0 and self.show_result > 0 and i == q["ans"]:
                color = VERDE
            pygame.draw.rect(screen, color, (200, y, W - 400, 55), border_radius=10)
            if self.selected == i or (self.selected >= 0 and self.show_result > 0 and i == q["ans"]):
                pygame.draw.rect(screen, BLANCO, (200, y, W - 400, 55), 2, border_radius=10)
            opt_txt = font_sub.render(f"[{i + 1}] {opt}", True, BLANCO)
            screen.blit(opt_txt, (220, y + 12))

        if self.selected >= 0 and self.show_result > 0:
            if self.result_correct:
                r_txt = font_opcion.render("CORRECTO!", True, VERDE)
            else:
                r_txt = font_opcion.render("INCORRECTO!", True, ROJO)
            screen.blit(r_txt, (cx - r_txt.get_width() // 2, 520))
            if self.show_result == 1:
                inst = font_chica.render("ENTER para continuar", True, GRIS)
                screen.blit(inst, (cx - inst.get_width() // 2, H - 50))
        else:
            inst = font_chica.render("Presiona [1] [2] [3] para responder", True, GRIS)
            screen.blit(inst, (cx - inst.get_width() // 2, H - 50))

class Game:
    def __init__(self, player_name, player_age, ship_idx, difficulty,
                 upgrade_size=0, upgrade_speed=0, upgrade_damage=0, upgrade_health=0):
        self.player_name = player_name
        self.player_age = player_age
        self.ship_idx = ship_idx
        self.difficulty = difficulty
        self.diff_mult = DIFICULTADES.get(difficulty, 1.0)
        self.player = Player(ship_idx)
        self.player.apply_upgrades(upgrade_size, upgrade_speed, upgrade_damage, upgrade_health)
        self.bullets = []
        self.enemies = []
        self.asteroids = []
        self.powerups = []
        self.explosions = []
        self.boss = None
        self.bg = Background()
        self.planet = 0
        self.wave = 0
        self.waves_per_planet = 3
        self.enemies_per_wave = 4
        self.enemies_spawned = 0
        self.enemies_killed = 0
        self.wave_active = False
        self.boss_active = False
        self.completed = False
        self.game_over = False
        self.paused = False
        self.quiz_active = False
        self.quiz = None
        self.quiz_done = False
        self.medals = 0
        self.high_score = HIGH_SCORE
        self.stars_collected = 0
        self.ship_parts_collected = 0
        self.planet_completed = False
        self.victory_timer = 0
        self.game_over_timer = 0
        self.screen_shake = 0
        self._start_wave()

    def _award_upgrade(self):
        global UPGRADE_SIZE, UPGRADE_SPEED, UPGRADE_DAMAGE, UPGRADE_HEALTH
        order = ["speed", "damage", "health"]
        stat = order[self.planet % len(order)]
        if stat == "speed":
            UPGRADE_SPEED += 1
        elif stat == "damage":
            UPGRADE_DAMAGE += 1
        elif stat == "health":
            UPGRADE_HEALTH += 1
        GameData.save_config(HIGH_SCORE, self.difficulty,
                            UPGRADE_SIZE, UPGRADE_SPEED, UPGRADE_DAMAGE, UPGRADE_HEALTH)

    def _start_wave(self):
        self.wave += 1
        self.wave_active = True
        self.enemies_spawned = 0
        self.enemies_killed = 0
        count = int((self.enemies_per_wave + self.wave + self.planet) * self.diff_mult)
        self.enemies_to_spawn = min(count, 15)
        ast_count = max(1, int((2 + self.wave // 2) * self.diff_mult))
        for _ in range(ast_count):
            self.asteroids.append(Asteroid(self.planet))

    def new_game(self):
        self.__init__(self.player_name, self.player_age, self.ship_idx, self.difficulty)

    def update(self, keys):
        if self.game_over:
            self.game_over_timer += 1
            return
        if self.planet_completed:
            self.victory_timer += 1
            return
        if self.completed:
            return
        if self.quiz_active and self.quiz:
            return
        if self.paused:
            return

        new_bullets = self.player.update(keys)
        self.bullets.extend(new_bullets)

        self.bg.update()

        if self.wave_active and self.enemies_spawned < self.enemies_to_spawn:
            if random.random() < 0.02 * self.diff_mult:
                x = random.randint(40, W - 40)
                y = -20
                etype = random.randint(0, min(3, self.planet // 2 + self.wave // 3))
                self.enemies.append(Enemy(x, y, etype, self.planet))
                self.enemies_spawned += 1

        for b in self.bullets[:]:
            b.update()
            if not b.active:
                self.bullets.remove(b)

        for e in self.enemies[:]:
            bala = e.update(self.player.x, self.player.y)
            if bala:
                self.bullets.append(bala)
            if not e.active:
                self.enemies.remove(e)

        for a in self.asteroids[:]:
            a.update()
            if not a.active:
                self.asteroids.remove(a)

        for p in self.powerups[:]:
            p.update()
            if not p.active:
                self.powerups.remove(p)

        if self.boss and self.boss.active:
            balas = self.boss.update(self.player.x, self.player.y, pygame.time.get_ticks())
            if balas:
                self.bullets.extend(balas)

        self._check_collisions()

        for e in self.explosions[:]:
            e.update()
            if not e.active:
                self.explosions.remove(e)

        if self.boss_active and (self.boss is None or not self.boss.active):
            if self.boss is None:
                self.boss = Boss(self.planet)
            elif not self.boss.active:
                self.planet_completed = True
                self.victory_timer = 0
                sound_mgr.stop_ambient()
                sound_mgr.play("victory", 0.7)
                self._award_upgrade()

        if not self.boss_active and self.wave_active:
            if len(self.enemies) == 0 and len(self.asteroids) == 0 and self.enemies_spawned >= self.enemies_to_spawn:
                if self.wave >= self.waves_per_planet:
                    self.wave_active = False
                    self.boss_active = True
                    self.boss = Boss(self.planet)
                    sound_mgr.play("powerup")
                else:
                    self._start_wave()

    def _check_collisions(self):
        for b in self.bullets[:]:
            if not b.active:
                continue
            if b.friendly:
                for e in self.enemies[:]:
                    if e.active and e.get_rect().collidepoint(b.x, b.y):
                        b.active = False
                        if e.hit(b.damage):
                            particles.emit(e.x, e.y, 15, e.color, (15, 30), (1, 5), 3)
                            self.enemies.remove(e)
                            self.enemies_killed += 1
                            self.player.score += e.points
                            if random.random() < 0.15:
                                self.powerups.append(PowerUp(e.x, e.y))
                            sound_mgr.play("explosion", 0.3)
                        else:
                            particles.emit(e.x, e.y, 4, (255, 255, 200), (5, 15), (1, 3), 2)
                            sound_mgr.play("hit", 0.2)
                        self.bullets.remove(b)
                        break
                if b.active and self.boss and self.boss.active and self.boss.get_rect().collidepoint(b.x, b.y):
                    b.active = False
                    if self.boss.hit(b.damage):
                        particles.emit(self.boss.x, self.boss.y, 40, DORADO, (30, 60), (2, 8), 5)
                        self.player.score += 500
                        self.screen_shake = 10
                        sound_mgr.play("explosion", 0.6)
                    self.bullets.remove(b)
                if b.active:
                    for a in self.asteroids[:]:
                        if a.active and a.get_rect().collidepoint(b.x, b.y):
                            b.active = False
                            a.active = False
                            particles.emit(a.x, a.y, 10, (150, 130, 100), (15, 30), (1, 4), 2)
                            self.asteroids.remove(a)
                            self.player.score += 20
                            self.bullets.remove(b)
                            break
            else:
                if self.player.get_rect().collidepoint(b.x, b.y):
                    b.active = False
                    sound_mgr.play("hit", 0.4)
                    if not self.player.hit(b.damage):
                        self._game_over()
                    self.bullets.remove(b)
        for a in self.asteroids[:]:
            if a.active and self.player.get_rect().colliderect(a.get_rect()):
                a.active = False
                self.asteroids.remove(a)
                if not self.player.hit(2):
                    self._game_over()
        for e in self.enemies[:]:
            if e.active and self.player.get_rect().colliderect(e.get_rect()):
                e.active = False
                self.enemies.remove(e)
                if not self.player.hit(2):
                    self._game_over()
        for p in self.powerups[:]:
            if p.active and self.player.get_rect().colliderect(p.get_rect()):
                self._collect_powerup(p)
                self.powerups.remove(p)

    def _collect_powerup(self, p):
        if p.ptype == "health":
            self.player.hp = min(self.player.max_hp, self.player.hp + 2)
        elif p.ptype == "shield":
            self.player.shield += 1
        elif p.ptype == "rapid":
            self.player.cooldown = 0
            self.player.delay = max(4, self.player.delay - 3)
        elif p.ptype == "triple":
            old = self.player.disparos
            self.player.disparos = min(5, self.player.disparos + 1)
        elif p.ptype == "damage":
            self.player.dmg += 1
        elif p.ptype == "speed":
            self.player.vel += 1
        sound_mgr.play("powerup", 0.5)

    def _game_over(self):
        self.game_over = True
        self.game_over_timer = 0
        sound_mgr.stop_ambient()
        sound_mgr.play("gameover", 0.7)

    def draw(self, screen, ticks):
        shake_x, shake_y = 0, 0
        if self.screen_shake > 0:
            shake_x = random.randint(-4, 4)
            shake_y = random.randint(-4, 4)
            self.screen_shake -= 1

        self.bg.draw(screen, ticks)
        for e in self.explosions:
            e.draw(screen)
        for a in self.asteroids:
            a.draw(screen)
        for p in self.powerups:
            p.draw(screen)
        for e in self.enemies:
            e.draw(screen)
        if self.boss and self.boss.active:
            self.boss.draw(screen, ticks)
        for b in self.bullets:
            b.draw(screen)
        if not self.game_over:
            self.player.draw(screen, ticks)
        particles.draw(screen)
        self._draw_hud(screen, ticks)
        if self.game_over:
            s = pygame.Surface((W, H), pygame.SRCALPHA)
            s.fill((0, 0, 0, 180))
            screen.blit(s, (0, 0))
            txt = font_grande.render("GAME OVER", True, ROJO)
            screen.blit(txt, ((W - txt.get_width()) // 2, 250))
            if self.player.score > self.high_score:
                record = font_opcion.render("NUEVO RECORD!", True, DORADO)
                screen.blit(record, ((W - record.get_width()) // 2, 320))
            score_txt = font_sub.render(f"Puntaje: {self.player.score}", True, BLANCO)
            screen.blit(score_txt, ((W - score_txt.get_width()) // 2, 380))
            if self.game_over_timer > 60:
                inst = font_chica.render("[ENTER] Menu  [ESPACIO]Reiniciar", True, GRIS)
                screen.blit(inst, ((W - inst.get_width()) // 2, H - 60))
        if self.planet_completed and not self.game_over:
            s = pygame.Surface((W, H), pygame.SRCALPHA)
            s.fill((0, 0, 0, min(180, self.victory_timer * 2)))
            screen.blit(s, (0, 0))
            if self.victory_timer > 30:
                txt = font_grande.render(f"{PLANET_NAMES[self.planet]} LIBERADO!", True, VERDE)
                screen.blit(txt, ((W - txt.get_width()) // 2, 200))
                boss_txt = font_sub.render(f"Jefe {BOSS_NAMES[self.planet]} derrotado", True, BOSS_COLORS[self.planet])
                screen.blit(boss_txt, ((W - boss_txt.get_width()) // 2, 270))
                score_txt = font_sub.render(f"Puntaje: {self.player.score}", True, DORADO)
                screen.blit(score_txt, ((W - score_txt.get_width()) // 2, 330))
                if self.victory_timer > 60:
                    inst = font_chica.render("[ENTER] Continuar  [ESC] Menu", True, GRIS)
                    screen.blit(inst, ((W - inst.get_width()) // 2, H - 60))

    def _draw_hud(self, screen, ticks):
        for i in range(self.player.max_hp):
            hx = 25 + i * 24
            hy = 25
            if i < self.player.hp:
                pygame.draw.circle(screen, ROJO, (hx, hy), 8)
                pygame.draw.circle(screen, (255, 150, 150), (hx, hy), 8, 2)
            else:
                pygame.draw.circle(screen, (30, 20, 20), (hx, hy), 8)
                pygame.draw.circle(screen, (50, 40, 40), (hx, hy), 8, 2)
        for i in range(self.player.lives):
            vx = 25 + i * 16
            vy = 48
            pygame.draw.polygon(screen, CIAN, [(vx, vy - 5), (vx - 4, vy + 3), (vx + 4, vy + 3)])
        planet_txt = font_chica.render(f"{PLANET_NAMES[self.planet]} - OLEADA {self.wave}/{self.waves_per_planet}", True, CIAN)
        screen.blit(planet_txt, ((W - planet_txt.get_width()) // 2, 12))
        score_txt = font_chica.render(f"PUNTAJE: {self.player.score}", True, DORADO)
        screen.blit(score_txt, (W - score_txt.get_width() - 20, 25))
        if self.boss_active and self.boss and self.boss.active:
            boss_label = font_pequeña.render("JEFE!", True, ROJO)
            screen.blit(boss_label, ((W - boss_label.get_width()) // 2, 35))
        shield_txt = font_pequeña.render(f"SHD:{self.player.shield}", True, CIAN)
        screen.blit(shield_txt, (W - shield_txt.get_width() - 20, 48))

class GameData:
    @staticmethod
    def ensure_dirs():
        os.makedirs(DATA_DIR, exist_ok=True)

    @staticmethod
    def load_config():
        global HIGH_SCORE, DIFFICULTY, UPGRADE_SIZE, UPGRADE_SPEED, UPGRADE_DAMAGE, UPGRADE_HEALTH
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    if ":" in line:
                        k, v = line.split(":", 1)
                        k = k.strip().upper()
                        v = v.strip()
                        if k == "HIGH_SCORE":
                            HIGH_SCORE = int(v)
                        elif k == "DIFFICULTY":
                            DIFFICULTY = v
                        elif k == "SIZE_LEVEL":
                            UPGRADE_SIZE = int(v)
                        elif k == "SPEED_LEVEL":
                            UPGRADE_SPEED = int(v)
                        elif k == "DAMAGE_LEVEL":
                            UPGRADE_DAMAGE = int(v)
                        elif k == "HEALTH_LEVEL":
                            UPGRADE_HEALTH = int(v)
        except:
            pass

    @staticmethod
    def save_config(high_score, difficulty, size_lvl=None, speed_lvl=None, dmg_lvl=None, health_lvl=None):
        global UPGRADE_SIZE, UPGRADE_SPEED, UPGRADE_DAMAGE, UPGRADE_HEALTH
        if size_lvl is not None:
            UPGRADE_SIZE = size_lvl
            UPGRADE_SPEED = speed_lvl
            UPGRADE_DAMAGE = dmg_lvl
            UPGRADE_HEALTH = health_lvl
        GameData.ensure_dirs()
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            f.write("SOLAR DEFENDER - CONFIGURACION\n")
            f.write("=" * 30 + "\n\n")
            f.write(f"HIGH_SCORE: {high_score}\n")
            f.write(f"DIFFICULTY: {difficulty}\n\n")
            f.write("-- MEJORAS DE NAVE --\n")
            f.write(f"SIZE_LEVEL: {UPGRADE_SIZE}\n")
            f.write(f"SPEED_LEVEL: {UPGRADE_SPEED}\n")
            f.write(f"DAMAGE_LEVEL: {UPGRADE_DAMAGE}\n")
            f.write(f"HEALTH_LEVEL: {UPGRADE_HEALTH}\n")

    @staticmethod
    def load_players():
        players = []
        try:
            with open(PLAYERS_FILE, "r", encoding="utf-8") as f:
                content = f.read()
            blocks = content.split("JUGADOR:")
            for block in blocks[1:]:
                p = {}
                for line in block.strip().split("\n"):
                    if ":" in line:
                        k, v = line.split(":", 1)
                        k = k.strip()
                        v = v.strip()
                        p[k] = v
                if p:
                    players.append(p)
        except:
            pass
        return players

    @staticmethod
    def save_player(name, age, gender, ship, score, medals, planet, status):
        GameData.ensure_dirs()
        players = GameData.load_players()
        found = False
        for p in players:
            if p.get("JUGADOR", "").lower() == name.lower():
                p["PUNTAJE"] = str(score)
                p["NAVE"] = ship
                p["PLANETA"] = str(planet)
                p["MEDALLAS"] = str(medals)
                p["ESTADO"] = status
                found = True
                break
        if not found:
            players.append({
                "JUGADOR": name, "PUNTAJE": str(score), "NAVE": ship,
                "GENERO": gender, "EDAD": str(age), "PLANETA": str(planet),
                "MEDALLAS": str(medals), "ESTADO": status,
            })
        with open(PLAYERS_FILE, "w", encoding="utf-8") as f:
            f.write("=" * 34 + "\n")
            f.write("SOLAR DEFENDER - REGISTRO JUGADORES\n")
            f.write("=" * 34 + "\n\n")
            for p in players:
                for k, v in p.items():
                    f.write(f"  {k}: {v}\n")
                f.write("\n")

def draw_text(screen, text, font, color, x, y, center=True):
    s = font.render(text, True, NEGRO)
    screen.blit(s, (x + 2, y + 2))
    t = font.render(text, True, color)
    screen.blit(t, (x, y))

def main():
    global HIGH_SCORE
    GameData.load_config()
    sound_mgr.start_ambient()

    current_screen = "menu"
    menu = SolarMenu()
    astro_select = AstronautSelectScreen()
    game = None
    player_data = {"name": "", "age": 0, "gender": "", "ship": 0}
    running = True

    while running:
        ticks = pygame.time.get_ticks()
        clock.tick(60)
        mouse_pos = pygame.mouse.get_pos()
        clicks = pygame.mouse.get_pressed()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if current_screen == "menu":
                result = menu.update(mouse_pos, clicks)
                if result == "select":
                    current_screen = "select"
                    particles.particles.clear()
                    astro_select = AstronautSelectScreen()
                    sound_mgr.play("menu_select")
                elif result == "exit":
                    running = False
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        current_screen = "select"
                        particles.particles.clear()
                        astro_select = AstronautSelectScreen()
                    elif event.key == pygame.K_ESCAPE:
                        running = False

            elif current_screen == "select":
                result = astro_select.handle_event(event)
                if result == "start":
                    player_data = {
                        "name": astro_select.nombre,
                        "age": int(astro_select.edad),
                        "gender": astro_select.genero,
                        "ship": astro_select.selected_ship,
                        "difficulty": astro_select.dificultades[astro_select.dificultad_idx],
                        "ship_name": SHIPS[astro_select.selected_ship]["nombre"],
                    }
                    game = Game(
                        astro_select.nombre,
                        int(astro_select.edad),
                        astro_select.selected_ship,
                        astro_select.dificultades[astro_select.dificultad_idx],
                        UPGRADE_SIZE, UPGRADE_SPEED, UPGRADE_DAMAGE, UPGRADE_HEALTH
                    )
                    sound_mgr.play("menu_select")
                    sound_mgr.start_ambient()
                    current_screen = "game"
                elif result == "back":
                    current_screen = "menu"

            elif current_screen == "game":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if game.paused:
                            game.paused = False
                        else:
                            game.paused = True
                            particles.particles.clear()
                    elif event.key == pygame.K_p:
                        game.paused = not game.paused
                    elif game.game_over:
                        if event.key == pygame.K_RETURN:
                            if game.player.score > HIGH_SCORE:
                                HIGH_SCORE = game.player.score
                            GameData.save_config(HIGH_SCORE, DIFFICULTY)
                            sound_mgr.stop_ambient()
                            particles.particles.clear()
                            current_screen = "menu"
                        elif event.key == pygame.K_SPACE:
                            game.new_game()
                            sound_mgr.start_ambient()
                    elif game.planet_completed and game.victory_timer > 60:
                        if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            sound_mgr.play("menu_select")
                            if game.planet < 7:
                                game.planet += 1
                                game.wave = 0
                                game.boss = None
                                game.boss_active = False
                                game.planet_completed = False
                                game.completed = False
                                game.player.x = W // 2
                                game.player.y = H - 80
                                game.player.hp = min(game.player.max_hp, game.player.hp + 2)
                                game.player.apply_upgrades(
                                    UPGRADE_SIZE, UPGRADE_SPEED,
                                    UPGRADE_DAMAGE, UPGRADE_HEALTH
                                )
                                game._start_wave()
                                sound_mgr.start_ambient()
                            else:
                                game.quiz_active = True
                                game.quiz = Quiz()
                            game.planet_completed = False
                if not game.game_over and not game.planet_completed and not game.completed:
                    if game.quiz_active and game.quiz:
                        game.quiz.handle_event(event)
                        if game.quiz.done:
                            game.medals = game.quiz.correct
                            game.quiz_active = False
                            game.completed = True
                            current_screen = "victory"
                            if game.player.score > HIGH_SCORE:
                                HIGH_SCORE = game.player.score
                            GameData.save_config(HIGH_SCORE, DIFFICULTY)
                            GameData.save_player(
                                player_data["name"], player_data["age"],
                                player_data["gender"],
                                player_data["ship_name"],
                                game.player.score, game.medals, game.planet, "COMPLETADO"
                            )

            elif current_screen == "victory":
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                        particles.particles.clear()
                        current_screen = "menu"
                        sound_mgr.stop_ambient()
                        sound_mgr.start_ambient()

        if current_screen == "menu":
            menu.draw(screen, ticks)
        elif current_screen == "select":
            astro_select.draw(screen, ticks)
        elif current_screen == "game":
            keys = pygame.key.get_pressed()
            game.update(keys)
            game.draw(screen, ticks)
            if game.quiz_active and game.quiz:
                game.quiz.draw(screen, ticks)
        elif current_screen == "victory":
            s = pygame.Surface((W, H), pygame.SRCALPHA)
            s.fill((0, 0, 0, 200))
            screen.blit(s, (0, 0))
            cx = W // 2
            neon_text(screen, "VICTORIA!", font_titulo, DORADO, cx - 140, 100)
            stats_txt = font_sub.render(f"Puntaje Final: {game.player.score}", True, BLANCO)
            screen.blit(stats_txt, (cx - stats_txt.get_width() // 2, 200))
            planetas_txt = font_sub.render("Todos los planetas liberados!", True, VERDE)
            screen.blit(planetas_txt, (cx - planetas_txt.get_width() // 2, 260))
            quiz_txt = font_sub.render(f"Trivia: {game.quiz.correct}/{len(game.quiz.questions)} correctas", True, CIAN)
            screen.blit(quiz_txt, (cx - quiz_txt.get_width() // 2, 320))
            if game.quiz.correct == len(game.quiz.questions):
                medal_txt = font_opcion.render("MEDALLA DE TITAN!", True, DORADO)
                screen.blit(medal_txt, (cx - medal_txt.get_width() // 2, 380))
            for i, m in enumerate(MEDALLAS[:game.quiz.correct]):
                m_txt = font_planeta.render(f"MEDALLA DE {m}", True, MEDALLA_COLORS[m])
                screen.blit(m_txt, (cx - m_txt.get_width() // 2, 440 + i * 36))
            inst = font_chica.render("ENTER para volver al menu", True, GRIS)
            screen.blit(inst, (cx - inst.get_width() // 2, H - 50))

        particles.update()
        particles.draw(screen)
        high_score_txt = font_pequeña.render(f"HIGH SCORE: {HIGH_SCORE}", True, GRIS)
        screen.blit(high_score_txt, (10, H - 20))
        pygame.display.flip()

    sound_mgr.stop()
    GameData.save_config(HIGH_SCORE, DIFFICULTY)
    if game:
        GameData.save_player(
            player_data["name"], player_data["age"],
            player_data["gender"],
            player_data["ship_name"],
            game.player.score, game.medals, game.planet, "SALE"
        )
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
