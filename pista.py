import pygame
import random
import sys

# Inicializar Pygame
pygame.init()

# Configuración de ventana
ANCHO = 1000
ALTO = 500
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("Carrera de Autos - IA Distribuida")

# Colores
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
ROJO = (255, 0, 0)
AZUL = (0, 0, 255)
VERDE = (0, 200, 0)
GRIS = (120, 120, 120)

fuente = pygame.font.SysFont("Arial", 24)

class Auto:
    def __init__(self, nombre, color, y):
        self.nombre = nombre
        self.color = color
        self.x = 50
        self.y = y
        self.velocidad = random.randint(2, 5)

    def comunicar(self, autos):
        posiciones = []
        for auto in autos:
            if auto != self:
                posiciones.append(f"{auto.nombre}: {auto.x}")
        return " | ".join(posiciones)

    def mover(self):
        self.x += self.velocidad

    def dibujar(self):
        pygame.draw.rect(pantalla, self.color, (self.x, self.y, 60, 30))

autos = [
    Auto("Rojo", ROJO, 100),
    Auto("Azul", AZUL, 220),
    Auto("Verde", VERDE, 340)
]

meta = 900
reloj = pygame.time.Clock()
ganador = None

while True:

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    pantalla.fill(BLANCO)

    # Pista
    pygame.draw.rect(pantalla, GRIS, (0, 70, ANCHO, 60))
    pygame.draw.rect(pantalla, GRIS, (0, 190, ANCHO, 60))
    pygame.draw.rect(pantalla, GRIS, (0, 310, ANCHO, 60))

    # Línea de meta
    pygame.draw.line(pantalla, NEGRO, (meta, 50), (meta, 450), 5)

    if ganador is None:
        for auto in autos:
            auto.mover()

            if auto.x >= meta:
                ganador = auto.nombre

    for auto in autos:
        auto.dibujar()

    # Mostrar comunicación
    y_texto = 10
    for auto in autos:
        texto = fuente.render(
            f"{auto.nombre} recibe -> {auto.comunicar(autos)}",
            True,
            NEGRO
        )
        pantalla.blit(texto, (10, y_texto))
        y_texto += 25

    if ganador:
        texto_ganador = fuente.render(
            f"GANADOR: {ganador}",
            True,
            NEGRO
        )
        pantalla.blit(texto_ganador, (400, 450))

    pygame.display.flip()
    reloj.tick(60)