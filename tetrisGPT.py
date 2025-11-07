import pygame, sys, random

# ----------------------------
# Configuración general
# ----------------------------
ANCHO_CELDAS = 10
ALTO_CELDAS  = 20
TAM_CELDA    = 30
MARGEN_IZQ   = 20
MARGEN_SUP   = 20
ANCHO        = MARGEN_IZQ*2 + ANCHO_CELDAS*TAM_CELDA + 160  # espacio para UI
ALTO         = MARGEN_SUP*2 + ALTO_CELDAS*TAM_CELDA

FPS          = 60
CAIDA_MS     = 800  # tiempo de caída por defecto (ms)
CAIDA_FAST   = 60   # caída rápida al mantener abajo (ms)

# Colores
NEGRO = (0,0,0)
GRIS  = (30,30,30)
BLANCO= (240,240,240)

# Colores por tetrominó
COLORES = {
    'I': (0, 255, 255),
    'J': (0, 0, 255),
    'L': (255, 165, 0),
    'O': (255, 255, 0),
    'S': (0, 255, 0),
    'T': (160, 32, 240),
    'Z': (255, 0, 0)
}

# Definición de tetrominós (matrices 4x4 por rotación)
# Cada tetrominó es una lista de rotaciones; cada rotación es lista de (x,y) de bloques
PIEZAS = {
    'I': [
        [(0,1),(1,1),(2,1),(3,1)],
        [(2,0),(2,1),(2,2),(2,3)],
        [(0,2),(1,2),(2,2),(3,2)],
        [(1,0),(1,1),(1,2),(1,3)]
    ],
    'J': [
        [(0,0),(0,1),(1,1),(2,1)],
        [(1,0),(2,0),(1,1),(1,2)],
        [(0,1),(1,1),(2,1),(2,2)],
        [(1,0),(1,1),(0,2),(1,2)]
    ],
    'L': [
        [(2,0),(0,1),(1,1),(2,1)],
        [(1,0),(1,1),(1,2),(2,2)],
        [(0,1),(1,1),(2,1),(0,2)],
        [(0,0),(1,0),(1,1),(1,2)]
    ],
    'O': [
        [(1,0),(2,0),(1,1),(2,1)],
        [(1,0),(2,0),(1,1),(2,1)],
        [(1,0),(2,0),(1,1),(2,1)],
        [(1,0),(2,0),(1,1),(2,1)]
    ],
    'S': [
        [(1,0),(2,0),(0,1),(1,1)],
        [(1,0),(1,1),(2,1),(2,2)],
        [(1,1),(2,1),(0,2),(1,2)],
        [(0,0),(0,1),(1,1),(1,2)]
    ],
    'T': [
        [(1,0),(0,1),(1,1),(2,1)],
        [(1,0),(1,1),(2,1),(1,2)],
        [(0,1),(1,1),(2,1),(1,2)],
        [(1,0),(0,1),(1,1),(1,2)]
    ],
    'Z': [
        [(0,0),(1,0),(1,1),(2,1)],
        [(2,0),(1,1),(2,1),(1,2)],
        [(0,1),(1,1),(1,2),(2,2)],
        [(1,0),(0,1),(1,1),(0,2)]
    ]
}

# ----------------------------
# Utilidades
# ----------------------------
def crear_tablero():
    # Tablero: ALTO_CELDAS x ANCHO_CELDAS con None (vacío) o char de pieza
    return [[None for _ in range(ANCHO_CELDAS)] for _ in range(ALTO_CELDAS)]

def nueva_bolsa():
    # "7-bag" para aleatoriedad justa
    bolsa = list(PIEZAS.keys())
    random.shuffle(bolsa)
    return bolsa

def posiciones_pieza(tipo, rot, posx, posy):
    # Devuelve lista de (x,y) en el tablero según rotación y posición
    return [(posx + dx, posy + dy) for (dx,dy) in PIEZAS[tipo][rot]]

def fuera_de_limites(x,y):
    return x < 0 or x >= ANCHO_CELDAS or y < 0 or y >= ALTO_CELDAS

def colisiona(tablero, tipo, rot, posx, posy):
    for (x,y) in posiciones_pieza(tipo, rot, posx, posy):
        if fuera_de_limites(x,y) or (y >= 0 and tablero[y][x] is not None):
            return True
    return False

def fijar_en_tablero(tablero, tipo, rot, posx, posy):
    for (x,y) in posiciones_pieza(tipo, rot, posx, posy):
        if 0 <= y < ALTO_CELDAS:
            tablero[y][x] = tipo

def limpiar_lineas(tablero):
    # Devuelve (tablero_nuevo, lineas_eliminadas)
    nuevas = [fila for fila in tablero if any(c is None for c in fila)]
    eliminadas = ALTO_CELDAS - len(nuevas)
    for _ in range(eliminadas):
        nuevas.insert(0, [None for _ in range(ANCHO_CELDAS)])
    return nuevas, eliminadas

def dibujar_celda(pantalla, x, y, color):
    px = MARGEN_IZQ + x*TAM_CELDA
    py = MARGEN_SUP + y*TAM_CELDA
    pygame.draw.rect(pantalla, color, (px, py, TAM_CELDA, TAM_CELDA))
    pygame.draw.rect(pantalla, GRIS, (px, py, TAM_CELDA, TAM_CELDA), 1)

def sombra_y(tablero, tipo, rot, posx, posy):
    # Calcula y de "ghost piece"
    gy = posy
    while not colisiona(tablero, tipo, rot, posx, gy+1):
        gy += 1
    return gy

# ----------------------------
# Juego
# ----------------------------
def main():
    pygame.init()
    pantalla = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Tetris básico - Pygame")
    reloj = pygame.time.Clock()
    fuente = pygame.font.SysFont("Consolas", 20)
    grande = pygame.font.SysFont("Consolas", 28, bold=True)

    tablero = crear_tablero()
    bolsa = nueva_bolsa()
    siguiente = None

    def sacar_pieza():
        nonlocal bolsa
        if not bolsa:
            bolsa = nueva_bolsa()
        return bolsa.pop()

    actual = sacar_pieza()
    rot = 0
    x = ANCHO_CELDAS//2 - 2
    y = -2
    siguiente = sacar_pieza()

    tiempo_acum = 0
    intervalo_caida = CAIDA_MS
    score = 0
    game_over = False

    # Repetición de teclas sencilla
    move_delay = 100
    last_move = 0

    while True:
        dt = reloj.tick(FPS)
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if ev.type == pygame.KEYDOWN and not game_over:
                if ev.key == pygame.K_UP or ev.key == pygame.K_x:
                    nr = (rot + 1) % 4
                    if not colisiona(tablero, actual, nr, x, y):
                        rot = nr
                if ev.key == pygame.K_z:
                    nr = (rot - 1) % 4
                    if not colisiona(tablero, actual, nr, x, y):
                        rot = nr
                if ev.key == pygame.K_SPACE:
                    # Hard drop
                    y = sombra_y(tablero, actual, rot, x, y)
                    fijar_en_tablero(tablero, actual, rot, x, y)
                    tablero, cleared = limpiar_lineas(tablero)
                    score += (0, 100, 300, 500, 800)[cleared] if cleared <= 4 else 1000
                    actual, rot, x, y = siguiente, 0, ANCHO_CELDAS//2 - 2, -2
                    siguiente = sacar_pieza()
                    if colisiona(tablero, actual, rot, x, y):
                        game_over = True

        teclas = pygame.key.get_pressed()
        ahora = pygame.time.get_ticks()

        if not game_over:
            # Movimiento lateral con autorepetición simple
            if teclas[pygame.K_LEFT] and ahora - last_move > move_delay:
                if not colisiona(tablero, actual, rot, x-1, y):
                    x -= 1
                last_move = ahora
            if teclas[pygame.K_RIGHT] and ahora - last_move > move_delay:
                if not colisiona(tablero, actual, rot, x+1, y):
                    x += 1
                last_move = ahora

            # Caída acelerada
            intervalo = CAIDA_FAST if teclas[pygame.K_DOWN] else intervalo_caida
            tiempo_acum += dt
            if tiempo_acum >= intervalo:
                tiempo_acum = 0
                if not colisiona(tablero, actual, rot, x, y+1):
                    y += 1
                else:
                    # Fijar pieza
                    fijar_en_tablero(tablero, actual, rot, x, y)
                    tablero, cleared = limpiar_lineas(tablero)
                    # Puntuación simple por líneas
                    score += (0, 100, 300, 500, 800)[cleared] if cleared <= 4 else 1000
                    # Nueva pieza
                    actual, rot, x, y = siguiente, 0, ANCHO_CELDAS//2 - 2, -2
                    siguiente = sacar_pieza()
                    # Game over si colisiona al aparecer
                    if colisiona(tablero, actual, rot, x, y):
                        game_over = True

        # ----------------------------
        # Dibujo
        # ----------------------------
        pantalla.fill((10,10,14))

        # Fondo tablero
        pygame.draw.rect(
            pantalla, (18,18,22),
            (MARGEN_IZQ-2, MARGEN_SUP-2, ANCHO_CELDAS*TAM_CELDA+4, ALTO_CELDAS*TAM_CELDA+4), border_radius=4
        )

        # Celdas del tablero
        for yy in range(ALTO_CELDAS):
            for xx in range(ANCHO_CELDAS):
                c = tablero[yy][xx]
                if c is None:
                    # Grid tenue
                    pygame.draw.rect(
                        pantalla, (28,28,36),
                        (MARGEN_IZQ + xx*TAM_CELDA, MARGEN_SUP + yy*TAM_CELDA, TAM_CELDA, TAM_CELDA)
                    )
                    pygame.draw.rect(
                        pantalla, (40,40,50),
                        (MARGEN_IZQ + xx*TAM_CELDA, MARGEN_SUP + yy*TAM_CELDA, TAM_CELDA, TAM_CELDA), 1
                    )
                else:
                    dibujar_celda(pantalla, xx, yy, COLORES[c])

        # Ghost piece (sombra)
        if not game_over:
            gy = sombra_y(tablero, actual, rot, x, y)
            for (bx,by) in posiciones_pieza(actual, rot, x, gy):
                if by >= 0:
                    px = MARGEN_IZQ + bx*TAM_CELDA
                    py = MARGEN_SUP + by*TAM_CELDA
                    pygame.draw.rect(pantalla, (200,200,200), (px, py, TAM_CELDA, TAM_CELDA), 1)

        # Pieza actual
        for (bx,by) in posiciones_pieza(actual, rot, x, y):
            if by >= 0:
                dibujar_celda(pantalla, bx, by, COLORES[actual])

        # UI lateral
        ui_x = MARGEN_IZQ + ANCHO_CELDAS*TAM_CELDA + 20
        texto = grande.render("TETRIS", True, BLANCO)
        pantalla.blit(texto, (ui_x, MARGEN_SUP))

        sc = fuente.render(f"Score: {score}", True, BLANCO)
        pantalla.blit(sc, (ui_x, MARGEN_SUP + 40))

        # Siguiente
        pantalla.blit(fuente.render("Siguiente:", True, BLANCO), (ui_x, MARGEN_SUP + 80))
        # mini-grid 4x4
        start_x = ui_x
        start_y = MARGEN_SUP + 105
        for (dx,dy) in PIEZAS[siguiente][0]:
            px = start_x + dx*TAM_CELDA//1.5
            py = start_y + dy*TAM_CELDA//1.5
            rect = pygame.Rect(px, py, int(TAM_CELDA//1.5), int(TAM_CELDA//1.5))
            pygame.draw.rect(pantalla, COLORES[siguiente], rect)
            pygame.draw.rect(pantalla, GRIS, rect, 1)

        # Controles
        controles = [
            "←/→: mover",
            "↑ / X: rotar",
            "Z: rotar (antihorario)",
            "↓: caída rápida",
            "ESPACIO: hard drop"
        ]
        for i, linea in enumerate(controles):
            pantalla.blit(fuente.render(linea, True, (200,200,200)), (ui_x, MARGEN_SUP + 180 + i*22))

        if game_over:
            msg = grande.render("GAME OVER", True, (255,120,120))
            pantalla.blit(msg, (ui_x, MARGEN_SUP + 320))
            pantalla.blit(fuente.render("Cierra la ventana", True, (200,200,200)), (ui_x, MARGEN_SUP + 350))

        pygame.display.flip()

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("Error:", e)
        pygame.quit()
        sys.exit(1)
