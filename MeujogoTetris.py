import pygame
import random
import sys

# --- 1. Inicialização do Pygame e Configurações ---
pygame.init()

# Cores em Tons de Rosa (RGB)
ROSA_CLARO = (255, 192, 203)
ROSA_MEDIO = (255, 105, 180)
ROSA_ESCURO = (199, 21, 133)
ROSA_BORDAS = (250, 150, 200)
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
FUNDO_JOGO = (255, 230, 240)

# Dimensões e Velocidade
BLOCO_TAMANHO = 30
COLUNAS = 10
LINHAS = 20
LARGURA_JOGO = COLUNAS * BLOCO_TAMANHO
ALTURA_JOGO = LINHAS * BLOCO_TAMANHO
LARGURA_TELA = LARGURA_JOGO + 200
ALTURA_TELA = ALTURA_JOGO

TELA = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
pygame.display.set_caption("💖 My Tetris")
RELOGIO = pygame.time.Clock()

# Fonte
FONTE_GRANDE = pygame.font.Font(None, 40)
FONTE_MEDIA = pygame.font.Font(None, 30)
FONTE_PEQUENA = pygame.font.Font(None, 24)

# --- 2. Definição das Peças de Tetris (Tetrominós) ---
S = [[0, 1, 1, 0], [1, 1, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
Z = [[1, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
I = [[0, 0, 0, 0], [1, 1, 1, 1], [0, 0, 0, 0], [0, 0, 0, 0]]
O = [[0, 1, 1, 0], [0, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
J = [[0, 1, 0, 0], [0, 1, 0, 0], [1, 1, 0, 0], [0, 0, 0, 0]]
L = [[0, 1, 0, 0], [0, 1, 0, 0], [0, 1, 1, 0], [0, 0, 0, 0]]
T_shape = [[0, 1, 0, 0], [1, 1, 1, 0], [0, 0, 0, 0], [0, 0, 0, 0]]

SHAPES = [S, Z, I, O, J, L, T_shape]
CORES = [ROSA_CLARO, ROSA_MEDIO, ROSA_ESCURO, ROSA_CLARO, ROSA_MEDIO, ROSA_ESCURO, ROSA_MEDIO]


# --- 3. Classes do Jogo ---

class Peca:
    def __init__(self, x, y, shape_index):
        self.x = x
        self.y = y
        self.shape_index = shape_index
        self.shape = SHAPES[shape_index]
        self.color = CORES[shape_index]
        self.rotation = 0

    def get_formato_rotacionado(self):
        matriz = self.shape
        r = self.rotation % 4

        nova_matriz = [[0 for _ in range(4)] for _ in range(4)]

        for i in range(4):
            for j in range(4):
                if r == 0:
                    nova_matriz[i][j] = matriz[i][j]
                elif r == 1:
                    nova_matriz[i][j] = matriz[3 - j][i]
                elif r == 2:
                    nova_matriz[i][j] = matriz[3 - i][3 - j]
                elif r == 3:
                    nova_matriz[i][j] = matriz[j][3 - i]
        return nova_matriz


class Tetris:
    def __init__(self, linhas, colunas):
        self.linhas = linhas
        self.colunas = colunas
        self.grid = [[PRETO for _ in range(colunas)] for _ in range(linhas)]
        self.score = 0
        self.level = 1
        self.peca_atual = self.nova_peca()
        self.peca_proxima = self.nova_peca()
        self.jogo_acabou = False

    def nova_peca(self):
        index = random.randint(0, len(SHAPES) - 1)
        peca = Peca(self.colunas // 2 - 2, 0, index)
        if self.colisao(peca, 0, 0):
            self.jogo_acabou = True
        return peca

    def colisao(self, peca, dx, dy):
        matriz = peca.get_formato_rotacionado()
        for i in range(4):
            for j in range(4):
                if matriz[i][j] != 0:
                    nova_x = peca.x + j + dx
                    nova_y = peca.y + i + dy

                    if nova_x < 0 or nova_x >= self.colunas or nova_y >= self.linhas:
                        return True

                    if nova_y >= 0 and self.grid[nova_y][nova_x] != PRETO:
                        return True
        return False

    def get_posicao_fantasma(self):
        # Cria uma cópia temporária da peça para calcular a queda
        fantasma = Peca(self.peca_atual.x, self.peca_atual.y, self.peca_atual.shape_index)
        fantasma.rotation = self.peca_atual.rotation

        # Simula a queda até colidir
        while not self.colisao(fantasma, 0, 1):
            fantasma.y += 1

        return fantasma

    def descer(self):
        self.peca_atual.y += 1
        if self.colisao(self.peca_atual, 0, 0):
            self.peca_atual.y -= 1
            self.congelar()
            self.limpar_linhas()
            self.peca_atual = self.peca_proxima
            self.peca_proxima = self.nova_peca()

    def mover(self, dx):
        if not self.colisao(self.peca_atual, dx, 0):
            self.peca_atual.x += dx

    def girar(self):
        old_rotation = self.peca_atual.rotation
        self.peca_atual.rotation = (self.peca_atual.rotation + 1) % 4
        if self.colisao(self.peca_atual, 0, 0):
            self.peca_atual.rotation = old_rotation

    def cair_ate_base(self):
        while not self.colisao(self.peca_atual, 0, 1):
            self.peca_atual.y += 1
        self.descer()

    def congelar(self):
        matriz = self.peca_atual.get_formato_rotacionado()
        for i in range(4):
            for j in range(4):
                if matriz[i][j] != 0:
                    if 0 <= self.peca_atual.y + i < self.linhas and 0 <= self.peca_atual.x + j < self.colunas:
                        self.grid[self.peca_atual.y + i][self.peca_atual.x + j] = self.peca_atual.color

    def limpar_linhas(self):
        linhas_limpas = 0
        nova_grade = [linha for linha in self.grid if PRETO in linha]
        linhas_limpas = self.linhas - len(nova_grade)

        while len(nova_grade) < self.linhas:
            nova_grade.insert(0, [PRETO for _ in range(self.colunas)])
        self.grid = nova_grade

        if linhas_limpas > 0:
            pontos = {1: 100, 2: 300, 3: 500, 4: 800}
            self.score += pontos.get(linhas_limpas, 0)
            self.level = 1 + self.score // 1000

        # --- 4. Funções de Desenho ---


def desenhar_bloco(surface, cor, x, y):
    rect = (x * BLOCO_TAMANHO, y * BLOCO_TAMANHO, BLOCO_TAMANHO, BLOCO_TAMANHO)
    pygame.draw.rect(surface, cor, rect)
    pygame.draw.rect(surface, ROSA_BORDAS, rect, 1)


def desenhar_peca_fantasma(surface, peca):
    matriz = peca.get_formato_rotacionado()
    for i in range(4):
        for j in range(4):
            if matriz[i][j] != 0:
                rect = (peca.x * BLOCO_TAMANHO + j * BLOCO_TAMANHO,
                        peca.y * BLOCO_TAMANHO + i * BLOCO_TAMANHO,
                        BLOCO_TAMANHO, BLOCO_TAMANHO)
                # Desenha APENAS o contorno
                pygame.draw.rect(surface, ROSA_ESCURO, rect, 1)


def desenhar_grid(surface, grid):
    pygame.draw.rect(surface, FUNDO_JOGO, (0, 0, LARGURA_JOGO, ALTURA_JOGO))

    for i in range(LINHAS):
        for j in range(COLUNAS):
            cor = grid[i][j]
            if cor != PRETO:
                desenhar_bloco(surface, cor, j, i)
            else:
                pygame.draw.rect(surface, ROSA_CLARO, (j * BLOCO_TAMANHO, i * BLOCO_TAMANHO,
                                                       BLOCO_TAMANHO, BLOCO_TAMANHO), 1)


def desenhar_peca(surface, peca):
    matriz = peca.get_formato_rotacionado()
    for i in range(4):
        for j in range(4):
            if matriz[i][j] != 0:
                desenhar_bloco(surface, peca.color, peca.x + j, peca.y + i)


def desenhar_proxima_peca(surface, peca):
    matriz = peca.get_formato_rotacionado()
    x_offset = LARGURA_JOGO + 40
    y_offset = 200

    texto = FONTE_MEDIA.render("Próxima Peça:", True, ROSA_ESCURO)
    surface.blit(texto, (x_offset - 10, y_offset - 40))

    for i in range(4):
        for j in range(4):
            if matriz[i][j] != 0:
                rect = (x_offset + j * BLOCO_TAMANHO // 1.5, y_offset + i * BLOCO_TAMANHO // 1.5,
                        BLOCO_TAMANHO // 1.5, BLOCO_TAMANHO // 1.5)
                pygame.draw.rect(surface, peca.color, rect)
                pygame.draw.rect(surface, ROSA_BORDAS, rect, 1)


def desenhar_informacoes(surface, score, level):
    # Desenha o painel lateral com pontuação e nível
    texto_titulo = FONTE_GRANDE.render("💖 My Tetris", True, ROSA_ESCURO)
    surface.blit(texto_titulo, (LARGURA_JOGO + 10, 20))

    # FRASE DO USUÁRIO
    texto_subtitulo = FONTE_PEQUENA.render("💖 Divirta-se jogando 💖", True, ROSA_MEDIO)
    surface.blit(texto_subtitulo, (LARGURA_JOGO + 10, 55))

    texto_score = FONTE_PEQUENA.render(f"Pontuação: {score}", True, ROSA_MEDIO)
    surface.blit(texto_score, (LARGURA_JOGO + 10, 90))

    texto_level = FONTE_PEQUENA.render(f"Nível: {level}", True, ROSA_MEDIO)
    surface.blit(texto_level, (LARGURA_JOGO + 10, 120))


# --- 5. Loop Principal do Jogo ---

def main():
    T = Tetris(LINHAS, COLUNAS)
    rodando = True
    delay_queda_ms = 1000
    ultimo_tempo_queda = pygame.time.get_ticks()

    while rodando:
        TELA.fill(BRANCO)

        if not T.jogo_acabou:
            agora = pygame.time.get_ticks()
            velocidade_queda = delay_queda_ms / T.level

            if agora - ultimo_tempo_queda > velocidade_queda:
                T.descer()
                ultimo_tempo_queda = agora

            # Eventos (Teclas)
            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    rodando = False
                    pygame.quit()
                    sys.exit()

                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_LEFT:
                        T.mover(-1)
                    if evento.key == pygame.K_RIGHT:
                        T.mover(1)
                    if evento.key == pygame.K_UP:
                        T.girar()
                    if evento.key == pygame.K_DOWN:
                        T.descer()
                        ultimo_tempo_queda = agora

                    if evento.key == pygame.K_SPACE:
                        T.cair_ate_base()
                        ultimo_tempo_queda = agora

                        # Desenho
            desenhar_grid(TELA, T.grid)

            # Desenha a Peça Fantasma antes da peça atual
            peca_fantasma = T.get_posicao_fantasma()
            desenhar_peca_fantasma(TELA, peca_fantasma)

            # Desenha a Peça Atual
            desenhar_peca(TELA, T.peca_atual)

            desenhar_informacoes(TELA, T.score, T.level)
            desenhar_proxima_peca(TELA, T.peca_proxima)

        else:
            # Tela de Game Over
            texto_fim = FONTE_GRANDE.render("GAME OVER", True, ROSA_ESCURO)
            texto_score = FONTE_MEDIA.render(f"Sua Pontuação: {T.score}", True, ROSA_MEDIO)
            texto_reiniciar = FONTE_PEQUENA.render("Pressione ESC para reiniciar", True, ROSA_BORDAS)

            TELA.blit(texto_fim, (LARGURA_JOGO // 2 - 80, ALTURA_JOGO // 2 - 50))
            TELA.blit(texto_score, (LARGURA_JOGO // 2 - 90, ALTURA_JOGO // 2 + 10))
            TELA.blit(texto_reiniciar, (LARGURA_JOGO // 2 - 100, ALTURA_JOGO // 2 + 60))

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    rodando = False
                    pygame.quit()
                    sys.exit()
                if evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_ESCAPE:
                        T = Tetris(LINHAS, COLUNAS)

        pygame.display.update()
        RELOGIO.tick(60)


if __name__ == '__main__':
    main()