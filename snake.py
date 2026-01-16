#bibilitoecas
import pygame
import random
import sys
import os

# ==================================================
# Função para localizar arquivos (PY ou EXE)
# ==================================================
def caminho_arquivo(nome):
    if getattr(sys, 'frozen', False):
        return os.path.join(sys._MEIPASS, nome)
    return os.path.join(os.path.dirname(__file__), nome)

#inicializador
pygame.init()
pygame.mixer.init() #sons do jogo


#configuração básica da tela
largura = 1920
altura = 1080
tela = pygame.display.set_mode((largura, altura), pygame.RESIZABLE)  # permite redimensionar a janela
fullscreen = False
pygame.display.set_caption("SnakeGame")

# Para a cobra vamos carregar várias (cabeça em 4 direções + corpo)
# DICA: Adicionei o scale aqui para as imagens ficarem do tamanho do quadrado do jogo
tamanho_quad = 60

# Função auxiliar para carregar e esticar a imagem para o tamanho certo
def carregar_img(arquivo):
    img = pygame.image.load(caminho_arquivo(arquivo)).convert_alpha()
    return pygame.transform.scale(img, (tamanho_quad, tamanho_quad))

# Carregando todas com o tamanho correto
imagem_cabeca_direita  = carregar_img("cabeca_direita.png")
imagem_cabeca_esquerda = carregar_img("cabeca_esquerda.png")
imagem_cabeca_cima     = carregar_img("cabeca_cima.png")
imagem_cabeca_baixo    = carregar_img("cabeca_baixo.png")
imagem_corpo_meio      = carregar_img("corpo_meio.png")
imagem_corpo_reto      = carregar_img("corpo_reto.png")
imagem_comida          = carregar_img("apple.png")

#Cores
white = (255, 255, 255) # Corrigido de 'withe'
black = (0, 0, 0)
red = (220, 20, 60)
green = (50, 205, 50)

# Sons (gerados automaticamente)
# Certifique-se que esses arquivos existem na pasta!
som_comer = pygame.mixer.Sound(caminho_arquivo("comer.mp3"))
som_game_over = pygame.mixer.Sound(caminho_arquivo("gameover.wav"))
pygame.mixer.music.load(caminho_arquivo("bgmusic.mp3")) # Removida a variável pois music usa canal fixo

#Fonte para o placar
fonte = pygame.font.SysFont("Arial", 25)

#velocidade do jogo
FPS = 10
relogio = pygame.time.Clock()

#criando a cobrinha
cobra_x = (largura // 2 // tamanho_quad) * tamanho_quad
cobra_y = (altura // 2 // tamanho_quad) * tamanho_quad

#Inicio da cobra (cabeça)
cobra = [
    [cobra_x, cobra_y] #cabeça
]

#variável que controla se o jogo começou ou não
estado = "TELA_INICIAL"

#direção inicial
direcao = "DIREITA"

#Comida
def gerar_comida():
    x = random.randrange(0, largura, tamanho_quad)
    y = random.randrange(0, altura, tamanho_quad)
    return [x, y]
comida = gerar_comida()

#loop do jogo
rodando = True
pontos = 0

while rodando:
    relogio.tick(FPS)

    # =============================================
    # 1. TELA INICIAL
    # =============================================
    if estado == "TELA_INICIAL":
        tela.fill(black)
        fonte_grande = pygame.font.SysFont("Arial", 25, bold=True)
        texto = fonte_grande.render("Pressione ESPAÇO para começar", True, white)
        rect = texto.get_rect(center=(largura//2, altura//2))
        tela.blit(texto, rect)
        pygame.display.update()

        # só processa eventos aqui
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    # reinicia o jogo
                    cobra = [[largura//2, altura//2]]
                    cobra_x = largura // 2
                    cobra_y = altura // 2
                    direcao = "DIREITA"
                    pontos = 0
                    comida = gerar_comida()
                    pygame.mixer.music.play(-1) # -1 = toca em loop infinito
                    estado = "JOGANDO"
        continue

    # =============================================
    # 2. JOGANDO (o jogo normal)
    # =============================================
    elif estado == "JOGANDO":
        # captura eventos (setas + fechar janela)
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_UP    and direcao != "BAIXO":    direcao = "CIMA"
                if evento.key == pygame.K_DOWN  and direcao != "CIMA":     direcao = "BAIXO"
                if evento.key == pygame.K_LEFT  and direcao != "DIREITA":  direcao = "ESQUERDA"
                if evento.key == pygame.K_RIGHT and direcao != "ESQUERDA": direcao = "DIREITA"

        # movimenta a cobra
        if direcao == "CIMA":     cobra_y -= tamanho_quad
        if direcao == "BAIXO":    cobra_y += tamanho_quad
        if direcao == "ESQUERDA": cobra_x -= tamanho_quad
        if direcao == "DIREITA":  cobra_x += tamanho_quad

        nova_cabeca = [cobra_x, cobra_y]

        # colisão parede → game over
        if (cobra_x < 0 or cobra_x >= largura or cobra_y < 0 or cobra_y >= altura):
            estado = "GAME_OVER"
            som_game_over.play() #som perdeu
            pygame.mixer.music.stop() #para a musica bg
            continue

        # colisão com o próprio corpo → game over
        if nova_cabeca in cobra:
            estado = "GAME_OVER"
            som_game_over.play() #som perdeu
            pygame.mixer.music.stop() #para a musica bg
            continue

        # insere nova cabeça
        cobra.insert(0, nova_cabeca)

        # comeu?
        if nova_cabeca == comida:
            pontos += 1
            comida = gerar_comida()
            som_comer.play()  #Toca o som!
        else:
            cobra.pop()

        # desenha tudo
        tela.fill(black)

        # Desenha a comida com imagem
        tela.blit(imagem_comida, (comida[0], comida[1]))

        # Desenha a cobra
        for i, pedaco in enumerate(cobra):
            x, y = pedaco

            # CABEÇA
            if i == 0:
                if direcao == "DIREITA":    tela.blit(imagem_cabeca_direita, (x, y))
                elif direcao == "ESQUERDA": tela.blit(imagem_cabeca_esquerda, (x, y))
                elif direcao == "CIMA":     tela.blit(imagem_cabeca_cima, (x, y))
                elif direcao == "BAIXO":    tela.blit(imagem_cabeca_baixo, (x, y))

            # RABO (O último da lista)
            elif i == len(cobra) - 1:
                img_rabo = imagem_corpo_reto
                if direcao in ["CIMA", "BAIXO"]:
                    img_rabo = pygame.transform.rotate(img_rabo, 90)
                tela.blit(img_rabo, (x, y))

            # CORPO MEIO (Tudo entre a cabeça e o rabo)
            else:
                img_meio = imagem_corpo_meio
                if direcao in ["CIMA", "BAIXO"]:
                    img_meio = pygame.transform.rotate(img_meio, 90)
                tela.blit(img_meio, (x, y))

        # Desenha o placar (CORRIGIDO: Fora do loop da cobra)
        texto_pontos = fonte.render(f"Pontos: {pontos}", True, white)
        tela.blit(texto_pontos, (10, 10))

        pygame.display.update()

    # =============================================
    # 3. GAME OVER
    # =============================================
    elif estado == "GAME_OVER":
        tela.fill(black)
        fonte_titulo = pygame.font.SysFont("Arial", 60, bold=True)
        texto_go = fonte_titulo.render("GAME OVER", True, red)
        rect_go = texto_go.get_rect(center=(largura//2, altura//2 - 80))
        tela.blit(texto_go, rect_go)

        fonte_p = pygame.font.SysFont("Arial", 40)
        texto_pontos = fonte_p.render(f"Pontos: {pontos}", True, white)
        rect_p = texto_pontos.get_rect(center=(largura//2, altura//2))
        tela.blit(texto_pontos, rect_p)

        fonte_i = pygame.font.SysFont("Arial", 30)
        texto_espaco = fonte_i.render("Pressione ESPAÇO para jogar novamente", True, white)
        rect_esp = texto_espaco.get_rect(center=(largura//2, altura//2 + 80))
        tela.blit(texto_espaco, rect_esp)

        pygame.display.update()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    estado = "TELA_INICIAL"

# Quando sair do loop 'while rodando', aí sim fechamos o jogo:
pygame.quit()
sys.exit()
