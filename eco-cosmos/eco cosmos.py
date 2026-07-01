import pygame
import sys
import random
import math
import os
import json

pygame.init()
pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

class Assets:
    def __init__(self):
        self.imagenes = {}
        self._cargar_todo()

    def _cargar_todo(self):
        for carpeta in ["planetas", "sonidos", "ui", "naves", "proyectiles"]:
            dir_path = os.path.join(ASSETS_DIR, carpeta)
            if not os.path.isdir(dir_path):
                continue
            for archivo in os.listdir(dir_path):
                nombre, ext = os.path.splitext(archivo)
                ruta = os.path.join(dir_path, archivo)
                ext = ext.lower()
                if ext in (".png", ".jpg", ".jpeg", ".bmp"):
                    try:
                        img = pygame.image.load(ruta).convert_alpha()
                        self.imagenes[nombre] = img
                    except Exception:
                        pass

    def imagen(self, nombre, escalar=None):
        img = self.imagenes.get(nombre)
        if img and escalar:
            try:
                img = pygame.transform.scale(img, escalar)
            except Exception:
                pass
        return img

    def tiene_imagen(self, nombre):
        return nombre in self.imagenes

W, H = 1280, 720
screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("Eco Cosmos")
clock = pygame.time.Clock()

assets_mgr = Assets()

SISTEMA_SOLAR = [
    {"nombre": "Mercurio", "color": (180, 180, 190), "color2": (140, 140, 155), "radio": 22, "desc": "El más cercano al Sol", "dias": 88,
     "jefe": "Fénix Solar",   "jefe_color": (255, 150, 50),  "hp_jefe": 25, "dificultad": 1},
    {"nombre": "Venus",   "color": (230, 190, 100), "color2": (200, 160, 70),  "radio": 26, "desc": "El planeta más cálido", "dias": 225,
     "jefe": "Ácida Reina",   "jefe_color": (200, 200, 50),  "hp_jefe": 30, "dificultad": 2},
    {"nombre": "Tierra",  "color": (80, 170, 220),  "color2": (60, 140, 190),  "radio": 28, "desc": "Nuestro hogar", "dias": 365,
     "jefe": "Guardián Mecánico", "jefe_color": (100, 200, 255), "hp_jefe": 35, "dificultad": 3},
    {"nombre": "Marte",   "color": (210, 90, 50),   "color2": (170, 60, 30),   "radio": 24, "desc": "El planeta rojo", "dias": 687,
     "jefe": "General de Guerra", "jefe_color": (220, 50, 50),  "hp_jefe": 40, "dificultad": 4},
    {"nombre": "Júpiter", "color": (210, 170, 120), "color2": (180, 140, 90),  "radio": 38, "desc": "El gigante del sistema", "dias": 4333,
     "jefe": "Titán Tormenta", "jefe_color": (255, 200, 80),  "hp_jefe": 55, "dificultad": 5},
    {"nombre": "Saturno", "color": (220, 200, 140), "color2": (190, 170, 110), "radio": 34, "desc": "El señor de los anillos", "dias": 10759,
     "jefe": "Maestro Anular", "jefe_color": (200, 180, 100), "hp_jefe": 60, "dificultad": 6},
    {"nombre": "Urano",   "color": (170, 220, 230), "color2": (130, 180, 200), "radio": 28, "desc": "El gigante de hielo", "dias": 30687,
     "jefe": "Emperatriz Hielo", "jefe_color": (130, 220, 255), "hp_jefe": 50, "dificultad": 7},
    {"nombre": "Neptuno", "color": (60, 100, 210),  "color2": (40, 70, 170),   "radio": 28, "desc": "El último planeta", "dias": 60190,
     "jefe": "Rey del Vacío",  "jefe_color": (100, 60, 200),  "hp_jefe": 65, "dificultad": 8},
]

RUTA_PROGRESO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "progreso.json")

def cargar_progreso():
    try:
        with open(RUTA_PROGRESO, "r") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"planeta_actual": 0, "completados": [False] * len(SISTEMA_SOLAR)}

def guardar_progreso(data):
    with open(RUTA_PROGRESO, "w") as f:
        json.dump(data, f)

MENU, TIMELINE, JUGANDO, PAUSA, VICTORIA = range(5)

class Particula:
    def __init__(self, x, y, vx, vy, color, vida_max, tamano=2, decay=0.98):
        self.x = x; self.y = y; self.vx = vx; self.vy = vy
        self.color = color; self.vida_max = vida_max; self.vida = vida_max
        self.tamano = tamano; self.decay = decay; self.activa = True

    def actualizar(self):
        self.x += self.vx; self.y += self.vy
        self.vx *= self.decay; self.vy *= self.decay
        self.vida -= 1
        if self.vida <= 0: self.activa = False

    def dibujar(self, screen):
        if not self.activa: return
        alpha = int((self.vida / self.vida_max) * 255)
        r, g, b = self.color
        tam = max(1, int(self.tamano * (self.vida / self.vida_max)))
        s = pygame.Surface((tam * 2, tam * 2), pygame.SRCALPHA)
        pygame.draw.circle(s, (r, g, b, alpha), (tam, tam), tam)
        screen.blit(s, (int(self.x - tam), int(self.y - tam)))

class Emisor:
    def __init__(self):
        self.particulas = []

    def emitir(self, x, y, cantidad, color, vida_range=(20, 60), vel_range=(0.5, 3), tamano=2):
        for _ in range(cantidad):
            ang = random.uniform(0, math.pi * 2); vel = random.uniform(*vel_range)
            self.particulas.append(Particula(x, y, math.cos(ang) * vel, math.sin(ang) * vel, color, random.randint(*vida_range), tamano))

    def emitir_orbita(self, x, y, radio, cantidad, color, ticks, offset=0):
        for i in range(cantidad):
            ang = ticks * 0.002 + offset + (i / cantidad) * math.pi * 2
            px = x + math.cos(ang) * radio; py = y + math.sin(ang) * radio
            self.particulas.append(Particula(px, py, math.cos(ang + math.pi/2) * 0.3, math.sin(ang + math.pi/2) * 0.3, color, random.randint(30, 60), 2, 0.99))

    def actualizar(self):
        self.particulas = [p for p in self.particulas if p.activa]
        for p in self.particulas: p.actualizar()

    def dibujar(self, screen):
        for p in self.particulas: p.dibujar(screen)

class Nebulosa:
    def __init__(self):
        self.x = random.randint(0, W); self.y = random.randint(0, H)
        paletas = [((80, 40, 120), (40, 20, 80)), ((20, 60, 140), (10, 30, 80)), ((140, 60, 80), (80, 30, 50)), ((30, 80, 100), (15, 40, 60)), ((100, 80, 40), (60, 50, 20))]
        c1, c2 = random.choice(paletas); self.color1 = c1; self.color2 = c2
        self.radio = random.randint(150, 350); self.alpha = random.randint(6, 18)

    def dibujar(self, screen, ticks):
        s = pygame.Surface((self.radio * 2, self.radio * 2), pygame.SRCALPHA)
        dx = int(math.sin(ticks * 0.0005 + self.x) * 20); dy = int(math.cos(ticks * 0.0004 + self.y) * 15)
        for r in range(self.radio, 0, -20):
            t = r / self.radio; r1, g1, b1 = self.color1; r2, g2, b2 = self.color2
            pygame.draw.circle(s, (int(r1 + (r2 - r1) * t), int(g1 + (g2 - g1) * t), int(b1 + (b2 - b1) * t), int(self.alpha * (1 - t))), (self.radio, self.radio), r)
        screen.blit(s, (self.x - self.radio + dx, self.y - self.radio + dy))

class Estrella:
    def __init__(self, capa=0):
        self.x = random.randint(0, W); self.y = random.randint(0, H)
        if capa == 0: self.r = random.uniform(0.3, 1.0); self.b = random.randint(30, 120); self.vel = random.uniform(0.05, 0.2)
        elif capa == 1: self.r = random.uniform(0.8, 2.0); self.b = random.randint(100, 200); self.vel = random.uniform(0.2, 0.6)
        else: self.r = random.uniform(1.5, 3.5); self.b = random.randint(150, 255); self.vel = random.uniform(0.5, 1.5)
        self.bs = random.uniform(0.001, 0.01); self.capa = capa
        self.color = random.choice([(255, 255, 255), (200, 220, 255), (255, 230, 200), (200, 255, 220), (255, 200, 200)])

    def dibujar(self, screen, desplazamiento=0, ticks=0):
        brillo = int((math.sin(ticks * self.bs + self.x) * 0.3 + 0.7) * self.b)
        x = (self.x + desplazamiento * self.vel * 0.1) % W
        r, g, b = self.color
        pygame.draw.circle(screen, (int(r * brillo / 255), int(g * brillo / 255), int(b * brillo / 255)), (int(x), int(self.y)), int(self.r))

class FondoEspacial:
    def __init__(self, cantidad=180):
        self.estrellas = [Estrella(0) for _ in range(cantidad // 3)] + [Estrella(1) for _ in range(cantidad // 3)] + [Estrella(2) for _ in range(cantidad // 3)]
        self.nebulas = [Nebulosa() for _ in range(4)]
        random.shuffle(self.estrellas); self.desplazamiento = 0

    def dibujar(self, screen, ticks):
        self.desplazamiento += 0.2
        for n in self.nebulas: n.dibujar(screen, ticks)
        for e in self.estrellas: e.dibujar(screen, self.desplazamiento, ticks)

blanco = (220, 220, 240); verde = (60, 255, 100); cian = (80, 220, 255)
amarillo = (255, 220, 60); naranja = (255, 160, 40); rojo = (255, 60, 60)
gris = (50, 55, 75); fondo = (5, 5, 25); morado = (160, 100, 255); dorado = (255, 215, 0); rosa = (255, 100, 180)

font_titulo = pygame.font.Font(None, 110); font_sub = pygame.font.Font(None, 44)
font_planeta = pygame.font.Font(None, 38); font_opcion = pygame.font.Font(None, 42)
font_chica = pygame.font.Font(None, 26); font_med = pygame.font.Font(None, 32); font_grande = pygame.font.Font(None, 70)

def glow_circulo(screen, x, y, radio, color, alpha_max=60, capas=8):
    for g in range(capas, 0, -1):
        alpha = int(alpha_max * (1 - g / capas))
        if alpha > 0:
            r, g2, b = color
            s = pygame.Surface((radio * 2 + g * 4, radio * 2 + g * 4), pygame.SRCALPHA)
            pygame.draw.circle(s, (r, g2, b, alpha), (radio + g * 2, radio + g * 2), radio + g * 2)
            screen.blit(s, (x - radio - g * 2, y - radio - g * 2))

def texto_con_sombra(screen, font, texto, color, x, y):
    s = font.render(texto, True, (0, 0, 0)); screen.blit(s, (x + 2, y + 2))
    t = font.render(texto, True, color); screen.blit(t, (x, y))

# MENU
emisor_menu = Emisor()

def dibujar_menu(screen, fondo_estelar, ticks):
    fondo_estelar.dibujar(screen, ticks); cx = W // 2
    glow_circulo(screen, cx, 150, 200, (30, 200, 120), 15, 12)
    pulso = math.sin(ticks * 0.003) * 5
    texto_con_sombra(screen, font_titulo, "ECO COSMOS", verde, cx - font_titulo.size("ECO COSMOS")[0] // 2, 100 + pulso)
    emisor_menu.emitir_orbita(cx, 150, 180, 1, cian, ticks, 0)
    emisor_menu.emitir_orbita(cx, 150, 200, 1, morado, ticks, 1.5)
    emisor_menu.emitir_orbita(cx, 150, 220, 1, rosa, ticks, 3.0)
    texto_con_sombra(screen, font_sub, "RESTAURA EL SISTEMA SOLAR", cian, cx - font_sub.size("RESTAURA EL SISTEMA SOLAR")[0] // 2, 210 + math.sin(ticks * 0.004) * 3)
    if ticks % 3 == 0:
        emisor_menu.emitir(cx + random.randint(-200, 200), 0, 1, random.choice([(100, 200, 255), (200, 150, 255), (255, 150, 200)]), (40, 80), (0.5, 1.5), random.uniform(1, 3))
    emisor_menu.actualizar(); emisor_menu.dibujar(screen)
    bx, bw = cx - 160, 320; by = 370
    glow = int((math.sin(ticks * 0.004) * 0.3 + 0.7) * 80)
    for g in range(6, 0, -1):
        pygame.draw.rect(screen, (10, 40 + glow, 80, int(glow * (1 - g / 6))), (bx - g, by - g, bw + g * 2, 64 + g * 2), border_radius=12)
    pygame.draw.rect(screen, (15, 50, 100), (bx, by, bw, 64), border_radius=12)
    pygame.draw.rect(screen, (60, 160 + glow, 255), (bx, by, bw, 64), 2, border_radius=12)
    texto_con_sombra(screen, font_opcion, "COMENZAR VIAJE", blanco, cx - font_opcion.size("COMENZAR VIAJE")[0] // 2, by + 12)
    for i in range(5):
        ang = ticks * 0.0005 + i * 1.26; dist = 250 + i * 30
        pygame.draw.circle(screen, (40, 60, 100), (cx + int(math.cos(ang) * dist), 550 + int(math.sin(ang) * 60)), 3)
        pygame.draw.circle(screen, (60, 100, 160), (cx + int(math.cos(ang) * dist), 550 + int(math.sin(ang) * 60)), 5, 1)
    screen.blit(font_chica.render("ENTER - COMENZAR    ESC - SALIR", True, (60, 65, 85)), (cx - 150, H - 40))

# TIMELINE
emisor_timeline = Emisor(); transicion_timeline = 0

def dibujar_timeline(screen, fondo_estelar, ticks, planeta_actual, completados, seleccion):
    global transicion_timeline
    transicion_timeline = min(1.0, transicion_timeline + 0.02)
    fondo_estelar.dibujar(screen, ticks); cx = W // 2
    texto_con_sombra(screen, font_sub, "LÍNEA DEL TIEMPO", cian, cx - font_sub.size("LÍNEA DEL TIEMPO")[0] // 2, 28)
    screen.blit(font_chica.render("VIAJA A TRAVÉS DEL SISTEMA SOLAR", True, (80, 100, 130)), (cx - 150, 68))
    completados_count = sum(1 for c in completados if c)
    bar_w = 300; bar_x = cx - bar_w // 2; bar_y = 95
    pygame.draw.rect(screen, (15, 18, 40), (bar_x, bar_y, bar_w, 8), border_radius=4)
    prog_w = int((completados_count / len(SISTEMA_SOLAR)) * bar_w)
    if prog_w > 0:
        pygame.draw.rect(screen, verde, (bar_x, bar_y, prog_w, 8), border_radius=4)
    screen.blit(font_chica.render(f"{completados_count}/{len(SISTEMA_SOLAR)}", True, (100, 120, 150)), (bar_x + bar_w + 12, bar_y - 4))
    cantidad = len(SISTEMA_SOLAR); espacio = 145; inicio_x = (W - (cantidad - 1) * espacio) // 2; y_planetas = 290
    for i in range(cantidad - 1):
        x1 = inicio_x + i * espacio; x2 = inicio_x + (i + 1) * espacio; y = y_planetas
        if completados[i] and completados[i + 1]: col = verde; gr = 3
        elif completados[i] and not completados[i + 1]: col = (80, 140, 200); gr = 2
        elif i == planeta_actual - 1 or (i == planeta_actual and not completados[i]): col = cian; gr = 2
        elif i >= planeta_actual: col = (25, 30, 50); gr = 1
        else: col = (40, 60, 100); gr = 2
        pygame.draw.line(screen, col, (x1, y), (x2, y), gr)
    for i, p in enumerate(SISTEMA_SOLAR):
        x = inicio_x + i * espacio; y = y_planetas; radio = p["radio"]; color = p["color"]
        seleccionado = (i == seleccion); es_actual = (i == planeta_actual); completado = completados[i]; bloqueado = (i > planeta_actual)
        pygame.draw.circle(screen, (0, 0, 0, 80), (x + 3, y + 3), radio + 5)
        if bloqueado:
            s = pygame.Surface((radio * 2 + 12, radio * 2 + 12), pygame.SRCALPHA)
            pygame.draw.circle(s, (*color, 30), (radio + 6, radio + 6), radio); screen.blit(s, (x - radio - 6, y - radio - 6))
            pygame.draw.circle(screen, (35, 40, 60), (x, y), radio, 2)
            pygame.draw.rect(screen, (50, 55, 75), (x - 5, y - 2, 10, 8), border_radius=2)
            pygame.draw.circle(screen, (50, 55, 75), (x, y - 7), 5, 2)
        elif completado:
            for g in range(8, 0, -1):
                pygame.draw.circle(screen, (0, 255, 100, int(25 * (1 - g / 8))), (x, y), radio + g * 2 + int(math.sin(ticks * 0.003 + i) * 3), 1)
            pygame.draw.circle(screen, color, (x, y), radio)
            ang = ticks * 0.0015 + i * 0.5
            for g in range(2):
                ax = x + math.cos(ang + g * math.pi) * (radio + 6); ay = y + math.sin(ang + g * math.pi) * (radio + 6)
                pygame.draw.circle(screen, verde, (int(ax), int(ay)), 3)
            pygame.draw.circle(screen, verde, (x, y), radio + 4, 2)
            check = pygame.font.Font(None, int(radio * 2)).render("✓", True, verde)
            screen.blit(check, (x - check.get_width() // 2, y - check.get_height() // 2))
        elif es_actual:
            pulso = int(math.sin(ticks * 0.004) * 5 + 6)
            for g in range(pulso, 0, -1): pygame.draw.circle(screen, (*cian, int(40 * (1 - g / pulso))), (x, y), radio + g, 2)
            pygame.draw.circle(screen, color, (x, y), radio)
            for j in range(3):
                ang = ticks * 0.003 + j * 2.1; ox = x + math.cos(ang) * (radio + 8); oy = y + math.sin(ang) * (radio + 8)
                pygame.draw.circle(screen, cian, (int(ox), int(oy)), 2)
            brillo_borde = int((math.sin(ticks * 0.005) * 0.3 + 0.7) * 200)
            pygame.draw.circle(screen, (brillo_borde, brillo_borde, 255), (x, y), radio + 2, 3)
        else:
            pygame.draw.circle(screen, color, (x, y), radio)
            pygame.draw.circle(screen, (100, 130, 180), (x, y), radio + 2, 1)
        nombre_color = blanco if not bloqueado else (50, 55, 75)
        txt_nombre = font_planeta.render(p["nombre"], True, nombre_color)
        if seleccionado and not bloqueado: pygame.draw.circle(screen, (255, 255, 255, 30), (x, y), radio + 8, 2)
        screen.blit(txt_nombre, (x - txt_nombre.get_width() // 2, y + radio + 10))
    p_sel = SISTEMA_SOLAR[seleccion]
    panel_y = 485; panel_w = 600; panel_x = (W - panel_w) // 2
    panel_yy = panel_y + int((1 - transicion_timeline) * 50)
    for i in range(140):
        t = i / 140; pygame.draw.rect(screen, (8 + int(15 * t), 10 + int(20 * t), 30 + int(35 * t)), (panel_x, panel_yy + i, panel_w, 1))
    pygame.draw.rect(screen, (25, 35, 70), (panel_x, panel_yy, panel_w, 140), 2, border_radius=12)
    pygame.draw.circle(screen, p_sel["color"], (panel_x + 35, panel_yy + 35), 20)
    if completados[seleccion]: pygame.draw.circle(screen, verde, (panel_x + 35, panel_yy + 35), 22, 2)
    elif seleccion == planeta_actual: pygame.draw.circle(screen, cian, (panel_x + 35, panel_yy + 35), 22, 2)
    nom = font_planeta.render(p_sel["nombre"], True, p_sel["color"])
    screen.blit(nom, (panel_x + 70, panel_yy + 12))
    if seleccion > planeta_actual:
        st = font_chica.render("BLOQUEADO", True, rojo)
    elif completados[seleccion]:
        st = font_chica.render("RESTAURADO", True, verde)
    elif seleccion == planeta_actual:
        st = font_chica.render("LISTO PARA COMBATIR", True, amarillo)
    else:
        st = font_chica.render("DISPONIBLE", True, cian)
    screen.blit(st, (panel_x + 70, panel_yy + 40))
    screen.blit(font_chica.render(p_sel["desc"], True, (140, 160, 190)), (panel_x + 70, panel_yy + 66))
    screen.blit(font_chica.render(f"Jefe: {p_sel['jefe']} | {'★' * p_sel['dificultad']}", True, (90, 110, 140)), (panel_x + 70, panel_yy + 92))
    screen.blit(font_chica.render(f"Progreso: {int((completados_count / len(SISTEMA_SOLAR)) * 100)}%", True, gris), (panel_x + panel_w - 120, panel_yy + 12))
    screen.blit(font_chica.render("← → NAVEGAR    ENTER COMBATIR    ESC MENÚ", True, (45, 50, 70)), (cx - 220, H - 30))

class Bala:
    def __init__(self, x, y, vx, vy, color=(0, 255, 255), tamano=4, dano=1, es_enemiga=False):
        self.x = x; self.y = y; self.vx = vx; self.vy = vy; self.color = color
        self.tamano = tamano; self.dano = dano; self.es_enemiga = es_enemiga; self.activa = True

    def actualizar(self):
        self.x += self.vx; self.y += self.vy
        if self.x < -50 or self.x > W + 50 or self.y < -50 or self.y > H + 50: self.activa = False

    def dibujar(self, screen):
        if not self.activa: return
        if self.es_enemiga:
            sprite = assets_mgr.imagen("bullet")
            if sprite:
                s = pygame.transform.scale(sprite, (self.tamano * 3, self.tamano * 3))
                screen.blit(s, (int(self.x) - s.get_width() // 2, int(self.y) - s.get_height() // 2))
                return
        pygame.draw.circle(screen, blanco, (int(self.x), int(self.y)), self.tamano)
        r, g, b = self.color
        pygame.draw.circle(screen, (r, g, b), (int(self.x), int(self.y)), self.tamano + 2, 1)

class Nave:
    def __init__(self):
        self.x = W // 2; self.y = H - 100; self.ancho = 32; self.alto = 36
        self.vel = 5; self.hp = 6; self.hp_max = 6; self.cooldown_disparo = 0
        self.vel_disparo = 10; self.invencible = 0; self.vidas = 3

    def actualizar(self, teclas):
        dx = dy = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]: dx = -self.vel
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]: dx = self.vel
        if teclas[pygame.K_UP] or teclas[pygame.K_w]: dy = -self.vel
        if teclas[pygame.K_DOWN] or teclas[pygame.K_s]: dy = self.vel
        self.x += dx; self.y += dy
        self.x = max(self.ancho, min(W - self.ancho, self.x))
        self.y = max(self.alto, min(H - self.alto - 60, self.y))
        if self.cooldown_disparo > 0: self.cooldown_disparo -= 1
        if self.invencible > 0: self.invencible -= 1
        balas_nuevas = []
        if teclas[pygame.K_SPACE] and self.cooldown_disparo <= 0:
            balas_nuevas.append(Bala(self.x, self.y - self.alto, 0, -self.vel_disparo, cian, 4))
            self.cooldown_disparo = 8
        return balas_nuevas

    def dibujar(self, screen, ticks):
        if self.invencible > 0 and (self.invencible // 4) % 2 == 0: return
        x, y = int(self.x), int(self.y)
        punta = (x, y - self.alto // 2); izq = (x - self.ancho // 2, y + self.alto // 3)
        der = (x + self.ancho // 2, y + self.alto // 3); base = (x, y + self.alto // 2 - 4)
        pygame.draw.polygon(screen, (180, 220, 255), [punta, izq, base, der])
        pygame.draw.polygon(screen, (120, 160, 200), [(x - self.ancho // 2, y), (x - self.ancho // 2 - 8, y + self.alto // 2), (x - self.ancho // 2 + 4, y + self.alto // 3)])
        pygame.draw.polygon(screen, (120, 160, 200), [(x + self.ancho // 2, y), (x + self.ancho // 2 + 8, y + self.alto // 2), (x + self.ancho // 2 - 4, y + self.alto // 3)])
        pygame.draw.circle(screen, (100, 200, 255), (x, y - 4), 6)
        for g in range(8, 0, -1):
            pygame.draw.circle(screen, (100, 200, 255, int(60 * (1 - g / 8))), (x + random.randint(-3, 3), y + self.alto // 2 + g * 3), g * 2)

    def get_rect(self):
        return pygame.Rect(self.x - self.ancho // 2, self.y - self.alto // 2, self.ancho, self.alto)

    def recibir_dano(self, cantidad=1):
        if self.invencible > 0: return True
        self.hp -= cantidad; self.invencible = 30
        if self.hp <= 0:
            self.vidas -= 1
            if self.vidas > 0: self.hp = self.hp_max; self.x = W // 2; self.y = H - 100; self.invencible = 60; return True
            return False
        return True

class Asteroide:
    def __init__(self, dificultad=1):
        lado = random.choice(['top', 'left', 'right'])
        if lado == 'top': self.x = random.randint(0, W); self.y = -30
        elif lado == 'left': self.x = -30; self.y = random.randint(0, H // 2)
        else: self.x = W + 30; self.y = random.randint(0, H // 2)
        self.radio = random.randint(15, 35)
        self.vx = random.uniform(-1.5, 1.5) * (1 + dificultad * 0.1)
        self.vy = random.uniform(1.5, 4) * (1 + dificultad * 0.1)
        if lado == 'left': self.vx = abs(self.vx)
        elif lado == 'right': self.vx = -abs(self.vx)
        self.rotacion = random.uniform(-3, 3); self.angulo = random.randint(0, 360)
        self.hp = 1; self.activa = True
        self.color = random.choice([(120, 100, 80), (150, 130, 100), (100, 90, 70), (160, 140, 110)])

    def actualizar(self):
        self.x += self.vx; self.y += self.vy; self.angulo += self.rotacion
        if self.y > H + 50 or self.x < -50 or self.x > W + 50: self.activa = False

    def dibujar(self, screen):
        puntos = []
        for i in range(8):
            ang = math.radians(self.angulo + i * 45); r = self.radio * random.uniform(0.7, 1.0)
            puntos.append((int(self.x + math.cos(ang) * r), int(self.y + math.sin(ang) * r)))
        if len(puntos) >= 3:
            pygame.draw.polygon(screen, self.color, puntos)
            pygame.draw.polygon(screen, (60, 50, 40), puntos, 2)

    def get_rect(self):
        return pygame.Rect(self.x - self.radio, self.y - self.radio, self.radio * 2, self.radio * 2)

class Enemigo:
    def __init__(self, tipo=0, dificultad=1):
        self.x = random.randint(100, W - 100); self.y = -40; self.tipo = tipo
        self.ancho = 28; self.alto = 28; self.hp = 1 + tipo; self.hp_max = self.hp
        self.vel_y = random.uniform(1, 2.5) * (1 + dificultad * 0.1)
        self.vel_x = random.uniform(-0.5, 0.5); self.cooldown = random.randint(30, 90); self.activa = True
        if tipo == 0: self.color = (200, 80, 80)
        elif tipo == 1: self.color = (200, 200, 50)
        else: self.color = (200, 50, 200)

    def actualizar(self, nave_x, nave_y):
        self.x += self.vel_x; self.y += self.vel_y; self.cooldown -= 1
        if self.x < 30 or self.x > W - 30: self.vel_x *= -1
        if self.y > H + 50: self.activa = False
        bala = None
        if self.cooldown <= 0 and self.y > 0 and self.y < H:
            ang = math.atan2(nave_y - self.y, nave_x - self.x); vel = 3 + self.tipo * 0.5
            bala = Bala(self.x, self.y + self.alto // 2, math.cos(ang) * vel, math.sin(ang) * vel, (255, 100, 100), 3, 1, True)
            self.cooldown = random.randint(60 - self.tipo * 10, 120 - self.tipo * 20)
        return bala

    def dibujar(self, screen):
        x, y = int(self.x), int(self.y)
        # Intentar usar sprite de nave
        nombres_naves = ["fighter", "scout", "frigate", "bomber", "battlecruiser", "dreadnought", "torpedo_ship"]
        idx = min(self.tipo, len(nombres_naves) - 1)
        sprite = assets_mgr.imagen(nombres_naves[idx])
        if sprite:
            sprite = pygame.transform.scale(sprite, (self.ancho + 8, self.alto + 8))
            sprite.set_alpha(255)
            screen.blit(sprite, (x - sprite.get_width() // 2, y - sprite.get_height() // 2))
        else:
            if self.tipo == 0:
                pygame.draw.polygon(screen, self.color, [(x, y + self.alto // 2), (x - self.ancho // 2, y - self.alto // 2), (x + self.ancho // 2, y - self.alto // 2)])
            elif self.tipo == 1:
                pygame.draw.polygon(screen, self.color, [(x, y - self.alto // 2), (x + self.ancho // 2, y), (x, y + self.alto // 2), (x - self.ancho // 2, y)])
            else:
                pts = [(x + math.cos(math.radians(i * 60)) * self.ancho // 2, y + math.sin(math.radians(i * 60)) * self.alto // 2) for i in range(6)]
                pygame.draw.polygon(screen, self.color, pts)
        if self.hp_max > 1:
            bar_w = self.ancho
            pygame.draw.rect(screen, (50, 20, 20), (x - bar_w // 2, y - self.alto // 2 - 8, bar_w, 3))
            pygame.draw.rect(screen, (255, 80, 80), (x - bar_w // 2, y - self.alto // 2 - 8, int(bar_w * (self.hp / self.hp_max)), 3))

    def get_rect(self):
        return pygame.Rect(self.x - self.ancho // 2, self.y - self.alto // 2, self.ancho, self.alto)

    def recibir_dano(self, cantidad=1):
        self.hp -= cantidad
        if self.hp <= 0: self.activa = False; return True
        return False

class Jefe:
    def __init__(self, planeta_idx, dificultad=1):
        planeta = SISTEMA_SOLAR[planeta_idx]
        self.nombre = planeta["jefe"]; self.x = W // 2; self.y = -80
        self.ancho = 80; self.alto = 60; self.hp_max = planeta["hp_jefe"]; self.hp = self.hp_max
        self.color = planeta["jefe_color"]; self.color2 = planeta["color"]
        self.planeta_idx = planeta_idx; self.activa = True; self.entrando = True
        self.cooldown_ataque = 60; self.vel_x = random.uniform(-1, 1); self.vel_y = 1.5
        self.target_y = 80 + random.randint(0, 40)

    def actualizar(self, nave_x, nave_y, ticks):
        if self.entrando:
            self.y += self.vel_y
            if self.y >= self.target_y: self.entrando = False
            return None
        self.x += self.vel_x
        if self.x < 100 or self.x > W - 100: self.vel_x *= -1
        self.cooldown_ataque -= 1
        balas = []
        if self.cooldown_ataque <= 0:
            patron = self.planeta_idx % 4
            if patron == 0:
                for i in range(5):
                    ang = math.pi / 2 + (i - 2) * 0.3
                    balas.append(Bala(self.x, self.y + self.alto // 2, math.cos(ang) * 3, math.sin(ang) * 3, self.color, 4, 1, True))
                self.cooldown_ataque = 50 - self.planeta_idx * 2
            elif patron == 1:
                ang = math.atan2(nave_y - self.y, nave_x - self.x)
                for i in range(3):
                    a2 = ang + (i - 1) * 0.15
                    balas.append(Bala(self.x, self.y + self.alto // 2, math.cos(a2) * 4, math.sin(a2) * 4, self.color, 5, 1, True))
                self.cooldown_ataque = 40 - self.planeta_idx
            elif patron == 2:
                for i in range(8):
                    ang = (i / 8) * math.pi * 2 + ticks * 0.003
                    balas.append(Bala(self.x, self.y, math.cos(ang) * 2.5, math.sin(ang) * 2.5, self.color, 3, 1, True))
                self.cooldown_ataque = 60 - self.planeta_idx
            else:
                self.vel_x = (nave_x - self.x) * 0.02
                for i in range(4):
                    ang = math.pi / 2 + (i - 1.5) * 0.2
                    balas.append(Bala(self.x, self.y + self.alto // 2, math.cos(ang) * 3.5, math.sin(ang) * 3.5, self.color, 4, 1, True))
                self.cooldown_ataque = 70 - self.planeta_idx
        return balas if balas else None

    def dibujar(self, screen, ticks):
        x, y = int(self.x), int(self.y)
        glow_circulo(screen, x, y, self.ancho, self.color, 30 + int(math.sin(ticks * 0.005) * 15), 8)
        pts = []
        for i in range(8):
            ang = math.radians(i * 45 + ticks * 0.5 % 360)
            r = self.ancho // 2 + int(math.sin(ang * 2 + ticks * 0.003) * 8)
            pts.append((int(x + math.cos(ang) * r), int(y + math.sin(ang) * r * 0.7)))
        pygame.draw.polygon(screen, self.color, pts)
        pygame.draw.polygon(screen, blanco, pts, 2)
        pygame.draw.circle(screen, (255, 255, 255), (x, y), 12)
        pygame.draw.circle(screen, self.color2, (x, y), 8)
        if not self.entrando:
            bar_w = 400; bar_h = 14; bar_x = W // 2 - bar_w // 2; bar_y = 20
            pygame.draw.rect(screen, (30, 10, 10), (bar_x, bar_y, bar_w, bar_h), border_radius=5)
            hp_pct = self.hp / self.hp_max
            if hp_pct > 0.5: col_hp = (100, 255, 100)
            elif hp_pct > 0.25: col_hp = (255, 255, 100)
            else: col_hp = (255, 100, 100)
            pygame.draw.rect(screen, col_hp, (bar_x + 2, bar_y + 2, int((bar_w - 4) * hp_pct), bar_h - 4), border_radius=4)
            texto_con_sombra(screen, font_med, self.nombre, self.color, W // 2 - font_med.size(self.nombre)[0] // 2, bar_y - 22)

    def get_rect(self):
        return pygame.Rect(self.x - self.ancho // 2, self.y - self.alto // 2, self.ancho, self.alto)

    def recibir_dano(self, cantidad=1):
        self.hp -= cantidad
        if self.hp <= 0: self.activa = False; return True
        return False

class Nivel:
    def __init__(self, planeta_idx):
        self.planeta_idx = planeta_idx; self.dificultad = SISTEMA_SOLAR[planeta_idx]["dificultad"]
        self.oleada = 0; self.oleadas_totales = 3 + self.dificultad // 2
        self.jefe_aparecido = False; self.jefe_derrotado = False; self.en_espera = False

    def iniciar_oleada(self, oleada_num):
        self.oleada = oleada_num; self.en_espera = False
        return 2 + oleada_num + self.dificultad, max(0, oleada_num + self.dificultad // 2)

    def oleada_completada(self):
        if self.oleada >= self.oleadas_totales - 1: self.jefe_aparecido = True; return "jefe"
        self.en_espera = True; return "siguiente"

emisor_juego = Emisor()
nave = Nave(); asteroides = []; enemigos = []; balas = []
nivel = None; jefe = None; game_over = False; nivel_completado = False
pantalla_victoria_nivel = 0

def reset_estado_juego():
    global nave, asteroides, enemigos, balas, nivel, jefe, game_over, nivel_completado, pantalla_victoria_nivel, emisor_juego
    nave = Nave(); asteroides.clear(); enemigos.clear(); balas.clear()
    nivel = None; jefe = None; game_over = False; nivel_completado = False; pantalla_victoria_nivel = 0
    emisor_juego = Emisor()

def iniciar_nivel(planeta_idx):
    global nivel, asteroides, enemigos, balas, jefe, game_over, nivel_completado
    nivel = Nivel(planeta_idx); asteroides.clear(); enemigos.clear(); balas.clear()
    jefe = None; game_over = False; nivel_completado = False
    cant_ast, cant_ene = nivel.iniciar_oleada(0)
    for _ in range(cant_ast): asteroides.append(Asteroide(nivel.dificultad))
    for _ in range(cant_ene): enemigos.append(Enemigo(random.randint(0, min(2, nivel.dificultad // 2)), nivel.dificultad))

def dibujar_jugando(screen, fondo_estelar, ticks, planeta_actual):
    global game_over, nivel_completado, pantalla_victoria_nivel, balas, asteroides, enemigos, emisor_juego, jefe
    cx = W // 2; p = SISTEMA_SOLAR[planeta_actual]
    screen.fill(fondo); fondo_estelar.dibujar(screen, ticks)
    glow_circulo(screen, cx, 100, 60, p["color"], 15, 8)
    pygame.draw.circle(screen, p["color"], (cx, 100), 50)
    pygame.draw.circle(screen, (*p["color"], 80), (cx, 100), 55, 2)
    teclas = pygame.key.get_pressed()
    if not game_over and not nivel_completado:
        nuevas_balas = nave.actualizar(teclas)
        balas.extend(nuevas_balas)
        if nivel and not nivel.jefe_aparecido and not nivel.en_espera:
            if random.random() < 0.02 * nivel.dificultad: asteroides.append(Asteroide(nivel.dificultad))
            if random.random() < 0.01 * nivel.dificultad and len(enemigos) < 5 + nivel.dificultad:
                enemigos.append(Enemigo(random.randint(0, min(2, nivel.dificultad // 2)), nivel.dificultad))
    for b in balas[:]: b.actualizar()
    balas[:] = [b for b in balas if b.activa]
    for a in asteroides[:]: a.actualizar()
    asteroides[:] = [a for a in asteroides if a.activa]
    for e in enemigos[:]:
        bala_enemiga = e.actualizar(nave.x, nave.y)
        if bala_enemiga: balas.append(bala_enemiga)
    enemigos[:] = [e for e in enemigos if e.activa]
    if nivel and nivel.jefe_aparecido and not nivel.jefe_derrotado:
        if jefe is None: jefe = Jefe(planeta_actual, nivel.dificultad)
        if jefe and jefe.activa:
            balas_jefe = jefe.actualizar(nave.x, nave.y, ticks)
            if balas_jefe: balas.extend(balas_jefe)
    # Colisiones
    for b in balas[:]:
        if b.activa and not b.es_enemiga:
            for a in asteroides[:]:
                if a.activa and a.get_rect().collidepoint(b.x, b.y):
                    a.activa = False; b.activa = False
                    emisor_juego.emitir(a.x, a.y, 10, (150, 130, 100), (15, 30), (1, 4), 2)
                    asteroides.remove(a); balas.remove(b); break
    for b in balas[:]:
        if b.activa and not b.es_enemiga:
            for e in enemigos[:]:
                if e.activa and e.get_rect().collidepoint(b.x, b.y):
                    b.activa = False
                    if e.recibir_dano(b.dano):
                        emisor_juego.emitir(e.x, e.y, 15, e.color, (15, 30), (1, 5), 3)
                        enemigos.remove(e)
                    balas.remove(b); break
    if jefe and jefe.activa:
        for b in balas[:]:
            if b.activa and not b.es_enemiga and jefe.get_rect().collidepoint(b.x, b.y):
                b.activa = False
                if jefe.recibir_dano(b.dano):
                    emisor_juego.emitir(jefe.x, jefe.y, 40, dorado, (30, 60), (2, 8), 5)
                    nivel.jefe_derrotado = True
                balas.remove(b); break
    if not game_over and not nivel_completado:
        for b in balas[:]:
            if b.activa and b.es_enemiga and nave.get_rect().collidepoint(b.x, b.y):
                b.activa = False; emisor_juego.emitir(b.x, b.y, 8, rojo, (10, 20), (1, 3), 2)
                if not nave.recibir_dano(b.dano): game_over = True
                balas.remove(b); continue
        for a in asteroides[:]:
            if a.activa and nave.get_rect().colliderect(a.get_rect()):
                a.activa = False; emisor_juego.emitir(a.x, a.y, 15, (150, 100, 50), (15, 30), (1, 4), 3)
                if not nave.recibir_dano(2): game_over = True
                asteroides.remove(a)
        for e in enemigos[:]:
            if e.activa and nave.get_rect().colliderect(e.get_rect()):
                e.activa = False; emisor_juego.emitir(e.x, e.y, 20, e.color, (15, 30), (1, 5), 4)
                if not nave.recibir_dano(2): game_over = True
                enemigos.remove(e)
    if nivel and not nivel.jefe_aparecido and len(asteroides) == 0 and len(enemigos) == 0 and not nivel.en_espera:
        resultado = nivel.oleada_completada()
        if resultado == "siguiente":
            cant_ast, cant_ene = nivel.iniciar_oleada(nivel.oleada + 1)
            for _ in range(cant_ast): asteroides.append(Asteroide(nivel.dificultad))
            for _ in range(cant_ene): enemigos.append(Enemigo(random.randint(0, min(2, nivel.dificultad // 2)), nivel.dificultad))
    if nivel and nivel.jefe_derrotado and not nivel_completado: nivel_completado = True; pantalla_victoria_nivel = 0
    emisor_juego.actualizar(); emisor_juego.dibujar(screen)
    for a in asteroides: a.dibujar(screen)
    for e in enemigos: e.dibujar(screen)
    if jefe and jefe.activa: jefe.dibujar(screen, ticks)
    for b in balas: b.dibujar(screen)
    if not game_over: nave.dibujar(screen, ticks)
    # HUD
    for i in range(nave.hp_max):
        hx = 30 + i * 28; hy = 30
        if i < nave.hp:
            pygame.draw.circle(screen, rojo, (hx, hy), 10)
            pygame.draw.circle(screen, (255, 150, 150), (hx, hy), 10, 2)
        else:
            pygame.draw.circle(screen, (30, 20, 20), (hx, hy), 10)
            pygame.draw.circle(screen, (50, 40, 40), (hx, hy), 10, 2)
    for i in range(nave.vidas):
        vx = 30 + i * 20; vy = 55
        pygame.draw.polygon(screen, cian, [(vx, vy - 6), (vx - 5, vy + 4), (vx + 5, vy + 4)])
    texto_con_sombra(screen, font_med, f"{p['nombre']} - Jefe: {p['jefe']}", p["color"], cx - font_med.size(f"{p['nombre']} - Jefe: {p['jefe']}")[0] // 2, 12)
    if nivel:
        if nivel.jefe_aparecido and not nivel.jefe_derrotado: est = "¡JEFE!"; ec = rojo
        elif nivel.en_espera: est = "PREPARANDO..."; ec = amarillo
        else: est = f"OLEADA {nivel.oleada + 1}/{nivel.oleadas_totales}"; ec = cian
        screen.blit(font_chica.render(est, True, ec), (cx - 80, 38))
    if game_over:
        s = pygame.Surface((W, H), pygame.SRCALPHA); s.fill((0, 0, 0, 180)); screen.blit(s, (0, 0))
        texto_con_sombra(screen, font_grande, "NAVE DESTRUIDA", rojo, cx - font_grande.size("NAVE DESTRUIDA")[0] // 2, 260)
        texto_con_sombra(screen, font_sub, "Presiona ESC para volver", blanco, cx - font_sub.size("Presiona ESC para volver")[0] // 2, 340)
    if nivel_completado:
        pantalla_victoria_nivel += 1
        s = pygame.Surface((W, H), pygame.SRCALPHA); s.fill((0, 0, 0, min(180, pantalla_victoria_nivel * 2))); screen.blit(s, (0, 0))
        if pantalla_victoria_nivel > 30:
            texto_con_sombra(screen, font_grande, f"¡{p['nombre']} RESTAURADO!", verde, cx - font_grande.size(f"¡{p['nombre']} RESTAURADO!")[0] // 2, 250)
            texto_con_sombra(screen, font_sub, f"Jefe {p['jefe']} derrotado", p["jefe_color"], cx - font_sub.size(f"Jefe {p['jefe']} derrotado")[0] // 2, 320)
            texto_con_sombra(screen, font_opcion, "ENTER - CONTINUAR", blanco, cx - font_opcion.size("ENTER - CONTINUAR")[0] // 2, 400)
            if ticks % 3 == 0: emisor_juego.emitir(random.randint(100, W - 100), random.randint(100, H - 100), random.randint(3, 8), random.choice([verde, cian, dorado, p["color"]]), (20, 40), (1, 4), random.uniform(2, 4))
    emisor_juego.actualizar(); emisor_juego.dibujar(screen)
    return game_over, nivel_completado

# VICTORIA
emisor_victoria = Emisor()

def dibujar_victoria(screen, fondo_estelar, ticks):
    fondo_estelar.dibujar(screen, ticks); cx = W // 2
    if ticks % 5 == 0:
        emisor_victoria.emitir(random.randint(100, W - 100), random.randint(100, H - 200), random.randint(15, 30), random.choice([dorado, verde, cian, rosa, morado, rojo, amarillo]), (30, 60), (1, 5), random.uniform(2, 5))
    emisor_victoria.actualizar(); emisor_victoria.dibujar(screen)
    glow_circulo(screen, cx, 250, 300, dorado, 20, 15)
    for i in range(8):
        ang = ticks * 0.002 + i * 0.785
        col = [dorado, verde, cian, rosa, morado, rojo, amarillo, blanco][i]
        pygame.draw.circle(screen, col, (cx + int(math.cos(ang) * 80), 250 + int(math.sin(ang) * 30)), 4)
    pulso = math.sin(ticks * 0.004) * 10
    texto_con_sombra(screen, font_titulo, "¡SISTEMA RESTAURADO!", dorado, cx - font_titulo.size("¡SISTEMA RESTAURADO!")[0] // 2, 120 + pulso)
    texto_con_sombra(screen, font_sub, "Has derrotado a todos los jefes del sistema solar", cian, cx - font_sub.size("Has derrotado a todos los jefes del sistema solar")[0] // 2, 210)
    screen.blit(font_opcion.render("GRACIAS POR RESTAURAR EL UNIVERSO", True, blanco), (cx - 250, 340))
    bx, bw = cx - 160, 320; by = 450
    glow = int((math.sin(ticks * 0.005) * 0.3 + 0.7) * 80)
    for g in range(5, 0, -1):
        pygame.draw.rect(screen, (60, 40 + glow, 10, int(glow * (1 - g / 5))), (bx - g, by - g, bw + g * 2, 56 + g * 2), border_radius=10)
    pygame.draw.rect(screen, (80, 50, 15), (bx, by, bw, 56), border_radius=10)
    pygame.draw.rect(screen, (255, 180 + glow, 40), (bx, by, bw, 56), 2, border_radius=10)
    texto_con_sombra(screen, font_opcion, "REINICIAR VIAJE", blanco, cx - font_opcion.size("REINICIAR VIAJE")[0] // 2, by + 8)
    screen.blit(font_chica.render("ENTER - REINICIAR    ESC - SALIR", True, (60, 65, 85)), (cx - 160, H - 40))

def main():
    global transicion_timeline
    fondo_estelar = FondoEspacial(180)
    estado = MENU; progreso = cargar_progreso()
    planeta_actual = progreso["planeta_actual"]; completados = progreso["completados"]; seleccion = 0
    corriendo = True
    while corriendo:
        ticks = pygame.time.get_ticks(); clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT: corriendo = False
            if event.type == pygame.KEYDOWN:
                if estado == MENU:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE): reset_estado_juego(); estado = TIMELINE; seleccion = planeta_actual
                    elif event.key == pygame.K_ESCAPE: corriendo = False
                elif estado == TIMELINE:
                    if event.key in (pygame.K_LEFT, pygame.K_a): seleccion = max(0, seleccion - 1)
                    elif event.key in (pygame.K_RIGHT, pygame.K_d): seleccion = min(len(SISTEMA_SOLAR) - 1, seleccion + 1)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        if seleccion == planeta_actual and not completados[seleccion]:
                            reset_estado_juego(); iniciar_nivel(seleccion); estado = JUGANDO
                    elif event.key == pygame.K_ESCAPE: estado = MENU; guardar_progreso({"planeta_actual": planeta_actual, "completados": completados})
                elif estado == JUGANDO:
                    if event.key == pygame.K_ESCAPE: reset_estado_juego(); estado = TIMELINE
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and nivel_completado:
                        completados[planeta_actual] = True
                        if planeta_actual + 1 < len(SISTEMA_SOLAR): planeta_actual += 1
                        else: estado = VICTORIA
                        guardar_progreso({"planeta_actual": planeta_actual, "completados": completados})
                        reset_estado_juego()
                        if estado != VICTORIA: estado = TIMELINE; seleccion = planeta_actual
                elif estado == VICTORIA:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        progreso = {"planeta_actual": 0, "completados": [False] * len(SISTEMA_SOLAR)}
                        guardar_progreso(progreso); planeta_actual = 0; completados = [False] * len(SISTEMA_SOLAR)
                        seleccion = 0; reset_estado_juego(); estado = MENU
                    elif event.key == pygame.K_ESCAPE: corriendo = False
        screen.fill(fondo)
        if estado == MENU: dibujar_menu(screen, fondo_estelar, ticks)
        elif estado == TIMELINE: dibujar_timeline(screen, fondo_estelar, ticks, planeta_actual, completados, seleccion)
        elif estado == JUGANDO: dibujar_jugando(screen, fondo_estelar, ticks, planeta_actual)
        elif estado == VICTORIA: dibujar_victoria(screen, fondo_estelar, ticks)
        pygame.display.flip()
    pygame.quit(); sys.exit()

if __name__ == "__main__":
    main()
