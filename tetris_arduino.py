import pygame
import random
import serial
import time

# ----------------------
# CONFIG
# ----------------------
PORTA = "COM5"
BAUD = 9600

LARGURA = 300
ALTURA = 600
BLOCO = 30

COLUNAS = LARGURA // BLOCO
LINHAS = ALTURA // BLOCO

PRETO = (0, 0, 0)
BRANCO = (255, 255, 255)
CINZA = (50, 50, 50)

CORES = [
    (0, 255, 255),   # I
    (255, 255, 0),   # O
    (128, 0, 128),   # T
    (0, 255, 0),     # S
    (255, 0, 0),     # Z
    (0, 0, 255),     # J
    (255, 165, 0),   # L
]

FORMAS = [
    [[1, 1, 1, 1]],

    [[1, 1],
     [1, 1]],

    [[0, 1, 0],
     [1, 1, 1]],

    [[0, 1, 1],
     [1, 1, 0]],

    [[1, 1, 0],
     [0, 1, 1]],

    [[1, 0, 0],
     [1, 1, 1]],

    [[0, 0, 1],
     [1, 1, 1]]
]

pygame.init()

tela = pygame.display.set_mode((LARGURA + 200, ALTURA))
pygame.display.set_caption("Tetris Retro Arduino")

fonte = pygame.font.SysFont("Courier", 28)
clock = pygame.time.Clock()

# Arduino
arduino = serial.Serial(PORTA, BAUD, timeout=0.01)
time.sleep(2)


class Peca:
    def __init__(self):
        self.tipo = random.randint(0, len(FORMAS) - 1)
        self.forma = FORMAS[self.tipo]
        self.cor = CORES[self.tipo]
        self.x = COLUNAS // 2 - 1
        self.y = 0

    def rotacionar(self):
        self.forma = [list(row) for row in zip(*self.forma[::-1])]


grade = [[0 for _ in range(COLUNAS)] for _ in range(LINHAS)]

peca = Peca()

score = 0
game_over = False
pause = False

tempo_queda = 0
velocidade = 500


def colisao(p):
    for y, linha in enumerate(p.forma):
        for x, bloco in enumerate(linha):
            if bloco:
                nx = p.x + x
                ny = p.y + y

                if nx < 0 or nx >= COLUNAS or ny >= LINHAS:
                    return True

                if ny >= 0 and grade[ny][nx]:
                    return True
    return False


def fixar_peca():
    global peca

    for y, linha in enumerate(peca.forma):
        for x, bloco in enumerate(linha):
            if bloco:
                grade[peca.y + y][peca.x + x] = peca.cor

    limpar_linhas()
    peca = Peca()

    if colisao(peca):
        return True

    return False


def limpar_linhas():
    global score, grade

    nova_grade = []

    linhas_removidas = 0

    for linha in grade:
        if 0 not in linha:
            linhas_removidas += 1
        else:
            nova_grade.append(linha)

    while len(nova_grade) < LINHAS:
        nova_grade.insert(0, [0 for _ in range(COLUNAS)])

    grade = nova_grade
    score += linhas_removidas * 100


def mover(dx):
    peca.x += dx
    if colisao(peca):
        peca.x -= dx


def descer():
    global game_over

    peca.y += 1

    if colisao(peca):
        peca.y -= 1
        game_over = fixar_peca()


def hard_drop():
    while not colisao(peca):
        peca.y += 1
    peca.y -= 1
    fixar_peca()


rodando = True

while rodando:
    tela.fill(PRETO)

    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            rodando = False

        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_LEFT:
                mover(-1)

            elif evento.key == pygame.K_RIGHT:
                mover(1)

            elif evento.key == pygame.K_DOWN:
                descer()

            elif evento.key == pygame.K_UP:
                antiga = [linha[:] for linha in peca.forma]
                peca.rotacionar()

                if colisao(peca):
                    peca.forma = antiga

    # Arduino
    try:
        if arduino.in_waiting:
            cmd = arduino.readline().decode().strip()

            if cmd == "LEFT":
                mover(-1)

            elif cmd == "RIGHT":
                mover(1)

            elif cmd == "DOWN":
                descer()

            elif cmd == "UP" or cmd == "A":
                antiga = [linha[:] for linha in peca.forma]
                peca.rotacionar()

                if colisao(peca):
                    peca.forma = antiga

            elif cmd == "B":
                hard_drop()

            elif cmd == "C":
                pause = not pause

            elif cmd == "D":
                grade = [[0 for _ in range(COLUNAS)] for _ in range(LINHAS)]
                score = 0
                game_over = False

    except:
        pass

    if not pause and not game_over:
        tempo_queda += clock.get_rawtime()

        if tempo_queda > velocidade:
            descer()
            tempo_queda = 0

    # grade
    for y in range(LINHAS):
        for x in range(COLUNAS):
            pygame.draw.rect(
                tela,
                CINZA,
                (x * BLOCO, y * BLOCO, BLOCO, BLOCO),
                1
            )

            if grade[y][x]:
                pygame.draw.rect(
                    tela,
                    grade[y][x],
                    (x * BLOCO, y * BLOCO, BLOCO, BLOCO)
                )

    # peça
    for y, linha in enumerate(peca.forma):
        for x, bloco in enumerate(linha):
            if bloco:
                pygame.draw.rect(
                    tela,
                    peca.cor,
                    (
                        (peca.x + x) * BLOCO,
                        (peca.y + y) * BLOCO,
                        BLOCO,
                        BLOCO
                    )
                )

    texto_score = fonte.render(f"SCORE: {score}", True, BRANCO)
    tela.blit(texto_score, (320, 40))

    if pause:
        texto = fonte.render("PAUSE", True, BRANCO)
        tela.blit(texto, (330, 100))

    if game_over:
        texto = fonte.render("GAME OVER", True, BRANCO)
        tela.blit(texto, (310, 150))

    pygame.display.update()
    clock.tick(60)

pygame.quit()