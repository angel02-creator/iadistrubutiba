
# carrera_ia_distribuida_mejorada.py
# Requiere: pip install pygame

import pygame
import random
import math
import sys

pygame.init()
pygame.mixer.init()

ANCHO, ALTO = 1000, 700
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("IA Distribuida - Carrera Inteligente")

BLANCO=(255,255,255)
NEGRO=(20,20,20)
VERDE=(30,140,40)
GRIS=(70,70,70)
AMARILLO=(255,215,0)
ROJO=(220,50,50)
AZUL=(50,50,220)
VERDE_AUTO=(50,200,90)

fuente = pygame.font.SysFont("Arial",20)
reloj = pygame.time.Clock()

class Auto:
    def __init__(self,nombre,color,carril):
        self.nombre=nombre
        self.color=color
        self.x=220+carril*180
        self.y=600
        self.velocidad=random.uniform(2,4)
        self.max_vel=random.uniform(4,7)
        self.acel=random.uniform(0.02,0.06)
        self.vecinos=[]

    def comunicar(self,autos):
        self.vecinos=[a for a in autos if a!=self]

        if self.vecinos:
            lider=max(autos,key=lambda a:a.y*-1)

            distancia=abs(self.y-lider.y)

            if lider!=self:
                if distancia>200:
                    self.max_vel+=0.005
                elif distancia<80:
                    self.max_vel-=0.002

            promedio=sum(v.velocidad for v in self.vecinos)/len(self.vecinos)
            self.velocidad+=(promedio-self.velocidad)*0.01

    def mover(self):
        if self.velocidad<self.max_vel:
            self.velocidad+=self.acel

        self.y-=self.velocidad

    def dibujar(self,surf):

        pygame.draw.rect(
            surf,
            self.color,
            (self.x-12,self.y-24,24,48),
            border_radius=8
        )

        pygame.draw.rect(
            surf,
            (180,220,255),
            (self.x-8,self.y-12,16,12),
            border_radius=3
        )

        pygame.draw.rect(surf,NEGRO,(self.x-15,self.y-18,4,10))
        pygame.draw.rect(surf,NEGRO,(self.x+11,self.y-18,4,10))
        pygame.draw.rect(surf,NEGRO,(self.x-15,self.y+8,4,10))
        pygame.draw.rect(surf,NEGRO,(self.x+11,self.y+8,4,10))

        txt=fuente.render(self.nombre,True,BLANCO)
        surf.blit(txt,(self.x-20,self.y-45))

autos=[
    Auto("Rojo",ROJO,0),
    Auto("Azul",AZUL,1),
    Auto("Verde",VERDE_AUTO,2)
]

meta=60
ejecutando=True

while ejecutando:

    for e in pygame.event.get():
        if e.type==pygame.QUIT:
            ejecutando=False

    pantalla.fill(VERDE)

    pygame.draw.rect(pantalla,GRIS,(150,40,700,620))

    for x in [220,400,580]:
        pygame.draw.line(pantalla,BLANCO,(x+90,40),(x+90,660),3)

    pygame.draw.line(pantalla,AMARILLO,(150,meta),(850,meta),6)

    for auto in autos:
        auto.comunicar(autos)

    for auto in autos:
        auto.mover()

    lider=min(autos,key=lambda a:a.y)

    for auto in autos:
        for otro in autos:
            if auto!=otro:
                pygame.draw.line(
                    pantalla,
                    AMARILLO,
                    (auto.x,auto.y),
                    (otro.x,otro.y),
                    1
                )

    for auto in autos:
        auto.dibujar(pantalla)

    pygame.draw.circle(
        pantalla,
        AMARILLO,
        (int(lider.x),int(lider.y-40)),
        10
    )

    panel=20
    for auto in autos:
        txt=fuente.render(
            f"{auto.nombre} Vel:{auto.velocidad:.2f}",
            True,
            BLANCO
        )
        pantalla.blit(txt,(10,panel))
        panel+=25

    if lider.y<=meta:
        texto=pygame.font.SysFont("Arial",40).render(
            f"GANADOR: {lider.nombre}",
            True,
            BLANCO
        )
        pantalla.blit(texto,(320,10))

    pygame.display.flip()
    reloj.tick(60)

pygame.quit()
sys.exit()
