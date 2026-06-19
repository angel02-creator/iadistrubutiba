import io
import math
import random
import struct
import sys
import wave

import pygame

# Inicializar Pygame con audio preconfigurado
pygame.mixer.pre_init(44100, -16, 1, 512)
pygame.init()

# Configuración de ventana
ANCHO = 1000
ALTO = 520
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Circuito de Carreras - IA Distribuida")

# Colores
BLANCO = (255, 255, 255)
NEGRO = (10, 10, 10)
ROJO = (220, 40, 40)
AZUL = (40, 40, 220)
VERDE = (30, 180, 60)
GRIS = (120, 120, 120)
CLARO = (240, 240, 240)
OSC = (30, 30, 30)
CESPED = (15, 90, 20)
ASFALTO = (50, 50, 50)
ASFALTO2 = (75, 75, 75)

fuente = pygame.font.SysFont("Arial", 20)
fuente_titulo = pygame.font.SysFont("Arial", 38)
fuente_pequena = pygame.font.SysFont("Arial", 16)


def generar_sonido(freq, duration=0.2, volume=0.4):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    frames = bytearray()
    for i in range(n_samples):
        sample = int(volume * 32767.0 * math.sin(2.0 * math.pi * freq * i / sample_rate))
        frames.extend(struct.pack('<h', sample))
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(frames)
    buf.seek(0)
    return pygame.mixer.Sound(buf)


class Button:
    def __init__(self, rect, texto, color=(180, 180, 180), fg=NEGRO):
        self.rect = pygame.Rect(rect)
        self.texto = texto
        self.color = color
        self.fg = fg

    def draw(self, surf):
        hovered = self.rect.collidepoint(pygame.mouse.get_pos())
        color = self.color
        if hovered:
            color = tuple(min(255, c + 30) for c in self.color)
        pygame.draw.rect(surf, color, self.rect, border_radius=8)
        pygame.draw.rect(surf, OSC, self.rect, 2, border_radius=8)
        txt = fuente.render(self.texto, True, self.fg)
        surf.blit(txt, (self.rect.x + (self.rect.w - txt.get_width()) // 2,
                        self.rect.y + (self.rect.h - txt.get_height()) // 2))

    def is_hover(self, pos):
        return self.rect.collidepoint(pos)


class Circuito:
    def __init__(self):
        self.path = self._crear_camino()
        self.segmentos = self._crear_segmentos()
        self.length = sum(seg[2] for seg in self.segmentos)

    def _crear_camino(self):
        puntos = []
        # recta superior
        for x in range(150, 851, 16):
            puntos.append((x, 140))
        # arco derecho
        for ang in range(-90, 91, 6):
            rads = math.radians(ang)
            puntos.append((850 + 140 * math.cos(rads), 280 + 140 * math.sin(rads)))
        # recta inferior
        for x in range(850, 149, -16):
            puntos.append((x, 420))
        # arco izquierdo
        for ang in range(90, 271, 6):
            rads = math.radians(ang)
            puntos.append((150 + 140 * math.cos(rads), 280 + 140 * math.sin(rads)))
        return puntos

    def _crear_segmentos(self):
        segmentos = []
        for i in range(len(self.path) - 1):
            x1, y1 = self.path[i]
            x2, y2 = self.path[i + 1]
            distancia = math.hypot(x2 - x1, y2 - y1)
            segmentos.append((x1, y1, distancia, x2, y2))
        return segmentos

    def get_point(self, distancia):
        if distancia <= 0:
            return self.path[0]
        if distancia >= self.length:
            return self.path[-1]
        recorrido = 0
        for x1, y1, seg_len, x2, y2 in self.segmentos:
            if recorrido + seg_len >= distancia:
                t = (distancia - recorrido) / seg_len
                return (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)
            recorrido += seg_len
        return self.path[-1]

    def draw(self, surf):
        surf.fill(CESPED)
        pygame.draw.rect(surf, ASFALTO, (100, 90, 800, 340), border_radius=60)
        pygame.draw.rect(surf, ASFALTO2, (120, 110, 760, 300), border_radius=48)
        pygame.draw.ellipse(surf, ASFALTO2, (100, 90, 120, 120))
        pygame.draw.ellipse(surf, ASFALTO2, (100, 320, 120, 120))
        pygame.draw.ellipse(surf, ASFALTO2, (780, 90, 120, 120))
        pygame.draw.ellipse(surf, ASFALTO2, (780, 320, 120, 120))
        pygame.draw.rect(surf, CESPED, (120, 110, 760, 300), border_radius=40)
        pygame.draw.ellipse(surf, CESPED, (100, 90, 120, 120))
        pygame.draw.ellipse(surf, CESPED, (100, 320, 120, 120))
        pygame.draw.ellipse(surf, CESPED, (780, 90, 120, 120))
        pygame.draw.ellipse(surf, CESPED, (780, 320, 120, 120))
        # líneas blancas
        for i in range(150, 851, 56):
            pygame.draw.line(surf, BLANCO, (i, 140), (i + 28, 140), 2)
            pygame.draw.line(surf, BLANCO, (i, 420), (i + 28, 420), 2)
        # líneas laterales
        pygame.draw.line(surf, BLANCO, (150, 140), (850, 140), 4)
        pygame.draw.line(surf, BLANCO, (150, 420), (850, 420), 4)
        pygame.draw.line(surf, BLANCO, (150, 140), (150, 420), 4)
        pygame.draw.line(surf, BLANCO, (850, 140), (850, 420), 4)
        # rayas de meta
        start = self.path[0]
        pygame.draw.line(surf, BLANCO, (start[0], start[1] - 40), (start[0], start[1] + 40), 6)
        pygame.draw.line(surf, NEGRO, (start[0] - 5, start[1] - 40), (start[0] - 5, start[1] + 40), 2)
        pygame.draw.line(surf, NEGRO, (start[0] + 5, start[1] - 40), (start[0] + 5, start[1] + 40), 2)
        title = fuente_titulo.render("Circuito de Carreras", True, BLANCO)
        subtitle = fuente_pequena.render("Botones: Menú - Reiniciar - Configuracion | P=pausa", True, BLANCO)
        surf.blit(title, (ANCHO // 2 - title.get_width() // 2, 10))
        surf.blit(subtitle, (ANCHO // 2 - subtitle.get_width() // 2, 52))


class Auto:
    def __init__(self, nombre, color, offset, circuit):
        self.nombre = nombre
        self.color = color
        self.circuit = circuit
        self.progress = offset
        self.speed = 0.0
        self.acceleration = random.uniform(0.05, 0.1)
        self.max_speed = random.uniform(2.5, 4.5)
        self.width = 40
        self.height = 20
        self.finished = False
        self.x, self.y = self.circuit.get_point(self.progress)

    def comunicar(self, autos):
        posiciones = []
        for auto in autos:
            if auto != self:
                posiciones.append(f"{auto.nombre}:{int(auto.progress)}")
        return " | ".join(posiciones)

    def mover(self):
        if self.finished:
            return
        if self.speed < self.max_speed:
            self.speed += self.acceleration * random.uniform(0.8, 1.2)
        curvature_factor = 1.0
        self.progress += self.speed * curvature_factor
        if self.progress >= self.circuit.length:
            self.progress = self.circuit.length
            self.finished = True
        self.x, self.y = self.circuit.get_point(self.progress)

    def dibujar(self, surf):
        sombra = (self.x + 5, self.y + 5)
        pygame.draw.rect(surf, (20, 20, 20), (sombra[0], sombra[1], self.width, self.height), border_radius=6)
        pygame.draw.rect(surf, self.color, (self.x - self.width / 2, self.y - self.height / 2, self.width, self.height), border_radius=6)
        pygame.draw.circle(surf, NEGRO, (int(self.x - self.width / 2 + 10), int(self.y + self.height / 2 - 4)), 5)
        pygame.draw.circle(surf, NEGRO, (int(self.x + self.width / 2 - 10), int(self.y + self.height / 2 - 4)), 5)
        nombre_txt = fuente.render(self.nombre, True, BLANCO)
        surf.blit(nombre_txt, (int(self.x - self.width / 2), int(self.y - self.height / 2 - 20)))

    def reset(self):
        self.progress = 0
        self.speed = 0.0
        self.acceleration = random.uniform(0.05, 0.1)
        self.max_speed = random.uniform(2.5, 4.5)
        self.finished = False
        self.x, self.y = self.circuit.get_point(self.progress)


def crear_autos(dificultad, circuito):
    autos = [
        Auto("Rojo", ROJO, 0, circuito),
        Auto("Azul", AZUL, 20, circuito),
        Auto("Verde", VERDE, 40, circuito)
    ]
    for auto in autos:
        auto.max_speed *= dificultad
    return autos


# Variables del juego
circuito = Circuito()
reloj = pygame.time.Clock()
estado = "MENU"
ganador = None
config = {
    "dificultad": 1.0,
    "mostrar_comunicacion": True
}

# Sonidos generados internamente
sonido_click = generar_sonido(680, 0.08, 0.3)
sonido_start = generar_sonido(440, 0.16, 0.4)
sonido_finish = generar_sonido(880, 0.32, 0.5)

# Botones
btn_menu = Button((800, 10, 90, 36), "Menú", color=CLARO)
btn_reiniciar = Button((900, 10, 90, 36), "Reiniciar", color=CLARO)
btn_config = Button((690, 10, 100, 36), "Config", color=CLARO)
btn_start = Button((ANCHO // 2 - 90, 180, 180, 46), "Iniciar Carrera", color=(100, 200, 100))
btn_quit = Button((ANCHO // 2 - 90, 250, 180, 46), "Salir", color=(200, 100, 100))
btn_diff_slow = Button((ANCHO // 2 - 170, 210, 160, 42), "Dificultad: Lenta")
btn_diff_norm = Button((ANCHO // 2 - 80, 210, 160, 42), "Dificultad: Normal")
btn_diff_fast = Button((ANCHO // 2 + 10, 210, 160, 42), "Dificultad: Rápida")

autos = crear_autos(config["dificultad"], circuito)


def reset_race():
    global autos, ganador, estado
    for auto in autos:
        auto.reset()
    ganador = None
    estado = "PLAY"


def handle_events():
    global estado, ganador, autos, config
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            pos = evento.pos
            if estado == "MENU":
                if btn_start.is_hover(pos):
                    sonido_click.play()
                    sonido_start.play()
                    autos = crear_autos(config["dificultad"], circuito)
                    reset_race()
                if btn_quit.is_hover(pos):
                    sonido_click.play()
                    pygame.quit()
                    sys.exit()
            elif estado == "SETTINGS":
                if btn_diff_slow.is_hover(pos):
                    sonido_click.play()
                    config["dificultad"] = 0.7
                if btn_diff_norm.is_hover(pos):
                    sonido_click.play()
                    config["dificultad"] = 1.0
                if btn_diff_fast.is_hover(pos):
                    sonido_click.play()
                    config["dificultad"] = 1.4
                if pos[1] > 320:
                    estado = "MENU"
            elif estado in ("PLAY", "PAUSE", "GAMEOVER"):
                if btn_menu.is_hover(pos):
                    sonido_click.play()
                    estado = "MENU"
                if btn_reiniciar.is_hover(pos):
                    sonido_click.play()
                    autos = crear_autos(config["dificultad"], circuito)
                    reset_race()
                if btn_config.is_hover(pos):
                    sonido_click.play()
                    estado = "SETTINGS"

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_p:
                if estado == "PLAY":
                    estado = "PAUSE"
                elif estado == "PAUSE":
                    estado = "PLAY"


def update_game():
    global ganador, estado
    if estado == "PLAY" and ganador is None:
        for auto in autos:
            auto.mover()
            if auto.finished:
                ganador = auto.nombre
                sonido_finish.play()
                estado = "GAMEOVER"
                break


def draw_ui():
    btn_menu.draw(pantalla)
    btn_reiniciar.draw(pantalla)
    btn_config.draw(pantalla)


def draw_overlay_text():
    if config["mostrar_comunicacion"]:
        y = 10
        for auto in autos:
            texto = fuente_pequena.render(f"{auto.nombre} prog: {int(auto.progress)}  vel: {auto.speed:.1f}", True, BLANCO)
            pantalla.blit(texto, (20, y))
            y += 18


def main_loop():
    global estado
    while True:
        handle_events()

        if estado == "MENU":
            pantalla.fill(CESPED)
            titulo = fuente_titulo.render("Bienvenido al Circuito", True, OSC)
            pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 90))
            instrucciones = fuente.render("Selecciona Configuración o inicia la carrera.", True, OSC)
            pantalla.blit(instrucciones, (ANCHO // 2 - instrucciones.get_width() // 2, 150))
            btn_start.draw(pantalla)
            btn_quit.draw(pantalla)
            info = fuente_pequena.render("P: pausar | Menu: volver al menú | Reiniciar: reinicia carrera", True, OSC)
            pantalla.blit(info, (ANCHO // 2 - info.get_width() // 2, 330))

        elif estado == "SETTINGS":
            pantalla.fill(CESPED)
            titulo = fuente_titulo.render("Configuración de Carrera", True, OSC)
            pantalla.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 80))
            btn_diff_slow.draw(pantalla)
            btn_diff_norm.draw(pantalla)
            btn_diff_fast.draw(pantalla)
            info = fuente.render(f"Dificultad actual: {config['dificultad']}", True, OSC)
            pantalla.blit(info, (ANCHO // 2 - info.get_width() // 2, 270))
            aviso = fuente_pequena.render("Haz clic fuera de los botones para volver al menú.", True, OSC)
            pantalla.blit(aviso, (ANCHO // 2 - aviso.get_width() // 2, 310))

        else:
            circuito.draw(pantalla)
            if estado == "PAUSE":
                pausa_txt = fuente_titulo.render("PAUSA", True, BLANCO)
                pantalla.blit(pausa_txt, (ANCHO // 2 - pausa_txt.get_width() // 2, 220))
            for auto in autos:
                auto.dibujar(pantalla)
            draw_ui()
            draw_overlay_text()
            summary = fuente.render(f"Dificultad: {config['dificultad']}  |  Cadena de comando: P para pausa", True, BLANCO)
            pantalla.blit(summary, (20, 480))
            if estado == "GAMEOVER" and ganador:
                texto_ganador = fuente_titulo.render(f"GANADOR: {ganador}", True, BLANCO)
                pantalla.blit(texto_ganador, (ANCHO // 2 - texto_ganador.get_width() // 2, 450))

        if estado == "PLAY":
            update_game()

        pygame.display.flip()
        reloj.tick(60)


if __name__ == "__main__":
    main_loop()
