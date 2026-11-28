#!/usr/bin/env python3
"""Órbita Zero: Protocolo Íris — jogo arcade 2D em Pygame.

Estrutura principal: entrada -> atualização -> desenho. Os sprites e sons do
projeto são próprios e estão em assets/; para reconstruí-los, use
python tools/generate_assets.py.
"""
from __future__ import annotations

import argparse
import json
import os
import random
import sys
from dataclasses import dataclass
from pathlib import Path

# A captura automatizada não deve depender de um monitor ou dispositivo de áudio.
MODO_SEM_JANELA = "--capture" in sys.argv or "--smoke-test" in sys.argv
if MODO_SEM_JANELA:
    os.environ["SDL_VIDEODRIVER"] = "dummy"
    os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame


RAIZ = Path(__file__).resolve().parent
LARGURA, ALTURA = 960, 640
QUADROS_POR_SEGUNDO = 60
ALTURA_HUD = 102
AREA_ESQUERDA, AREA_DIREITA = 46, LARGURA - 46
CHAO_Y = 601
LARGURA_JOGADOR, ALTURA_JOGADOR = 48, 64
VELOCIDADE_JOGADOR = 430.0
BOTAO_SAIR = pygame.Rect(372, 553, 200, 26)

BRANCO = (235, 247, 248)
CINZA = (153, 179, 194)
TURQUESA = (68, 222, 207)
DOURADO = (255, 196, 94)
VERMELHO = (255, 112, 113)
ESCURO = (6, 13, 27)
PAINEL = (7, 20, 37)

SETORES = [
    {
        "name": "ANEL DE REATORES",
        "tagline": "REATIVE A CÁPSULA DE FUGA",
        "time": 70,
        "spawn_interval": 0.72,
        "speed_min": 160,
        "speed_max": 235,
        "hazard_chance": 0.28,
        "brief": "A cápsula está sem energia e o acesso foi trancado. Recupere células e cartões antes que o anel entre em colapso.",
        "clear_text": "A cápsula voltou a responder, mas o protocolo NEXO deslocou o bloqueio para o porão de carga. Lira precisa montar um pulso iônico para abrir a passagem.",
        "objectives": [
            {"kind": "fuel", "label": "CÉLULAS", "goal": 6, "points": 100},
            {"kind": "keycard", "label": "ACESSO", "goal": 2, "points": 160},
        ],
    },
    {
        "name": "PORÃO DE CARGA",
        "tagline": "ABRA A TRAVA DE CONTENÇÃO",
        "time": 75,
        "spawn_interval": 0.64,
        "speed_min": 195,
        "speed_max": 285,
        "hazard_chance": 0.36,
        "brief": "Encontre sete células de energia e quatro cargas iônicas. O pulso desativará a trava automática da ponte.",
        "clear_text": "O pulso abre a ponte, mas a navegação está cega. Para atravessar a chuva de destroços, Lira precisa de bobinas de salto e sinalizadores de rota.",
        "objectives": [
            {"kind": "fuel", "label": "CÉLULAS", "goal": 7, "points": 110},
            {"kind": "ion", "label": "CARGAS", "goal": 4, "points": 170},
        ],
    },
    {
        "name": "PONTE DE NAVEGAÇÃO",
        "tagline": "MARQUE A ROTA E ESCAPE",
        "time": 80,
        "spawn_interval": 0.56,
        "speed_min": 225,
        "speed_max": 335,
        "hazard_chance": 0.43,
        "brief": "Recupere oito bobinas de salto e quatro sinalizadores para traçar uma rota segura para fora de Íris-9.",
        "clear_text": "",
        "objectives": [
            {"kind": "coil", "label": "BOBINAS", "goal": 8, "points": 190},
            {"kind": "beacon", "label": "SINAIS", "goal": 4, "points": 230},
        ],
    },
]

META_ITENS = {
    "fuel": {"image": "fuel_cell.png", "name": "CÉLULA", "color": (83, 232, 230)},
    "keycard": {"image": "keycard.png", "name": "CARTÃO", "color": (255, 206, 104)},
    "ion": {"image": "ion_charge.png", "name": "CARGA IÔNICA", "color": (195, 157, 255)},
    "coil": {"image": "jump_coil.png", "name": "BOBINA", "color": (157, 151, 255)},
    "beacon": {"image": "beacon.png", "name": "SINALIZADOR", "color": (103, 233, 220)},
    "hazard": {"image": "scrap.png", "name": "DESTROÇO", "color": (255, 119, 105)},
    "shield": {"image": "shield.png", "name": "ESCUDO", "color": (93, 250, 218)},
}

PALETAS = [
    {"bg": (8, 17, 34), "mid": (12, 34, 53), "accent": (52, 214, 207), "planet": (27, 57, 82)},
    {"bg": (14, 13, 34), "mid": (32, 25, 59), "accent": (172, 126, 255), "planet": (57, 42, 89)},
    {"bg": (28, 14, 29), "mid": (54, 25, 39), "accent": (255, 150, 96), "planet": (91, 40, 49)},
]


@dataclass
class ItemCaindo:
    tipo: str
    x: float
    y: float
    velocidade: float
    fase: float = 0.0


@dataclass
class Particula:
    x: float
    y: float
    velocidade_x: float
    velocidade_y: float
    cor: tuple
    vida: float
    tamanho: int
    vida_maxima: float

    @classmethod
    def criar(cls, x, y, cor, gerador, velocidade=180.0, vida=0.42):
        import math

        angulo = gerador.random() * math.tau
        velocidade_inicial = gerador.uniform(velocidade * 0.35, velocidade)
        return cls(
            x=x,
            y=y,
            velocidade_x=math.cos(angulo) * velocidade_inicial,
            velocidade_y=math.sin(angulo) * velocidade_inicial,
            cor=cor,
            vida=vida * gerador.uniform(0.65, 1.25),
            tamanho=gerador.choice((2, 3, 4)),
            vida_maxima=vida * 1.25,
        )


@dataclass
class TextoFlutuante:
    texto: str
    x: float
    y: float
    cor: tuple
    vida: float = 0.78


class GerenciadorAudio:
    """Música por tela, efeitos e tecla M; o jogo continua se o áudio falhar."""

    VOLUME_MUSICA = 0.25
    VOLUMES_EFEITOS = {
        "pickup": 0.48,
        "damage": 0.55,
        "power": 0.52,
        "sector_clear": 0.48,
        "victory": 0.55,
        "defeat": 0.5,
    }

    def __init__(self):
        self.disponivel = False
        self.mudo = False
        self.faixa_atual = None
        self.sons = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=1, buffer=512)
            self.disponivel = True
            for nome, volume in self.VOLUMES_EFEITOS.items():
                caminho = RAIZ / "assets" / "audio" / f"{nome}.wav"
                # O efeito de avanço de setor tem nome de arquivo específico.
                if nome == "sector_clear":
                    caminho = RAIZ / "assets" / "audio" / "sector_clear.wav"
                som = pygame.mixer.Sound(str(caminho))
                som.set_volume(volume)
                self.sons[nome] = som
        except (pygame.error, OSError) as excecao:
            # Sem placa de som/dispositivo, mantém o jogo jogável e avisa no terminal.
            print(f"Áudio indisponível; o jogo continuará sem som ({excecao}).")
            self.disponivel = False
            self.sons.clear()

    def tocar_musica(self, faixa: str):
        if not self.disponivel or self.faixa_atual == faixa:
            return
        caminho = RAIZ / "assets" / "audio" / f"{faixa}_theme.wav"
        try:
            pygame.mixer.music.load(str(caminho))
            pygame.mixer.music.set_volume(0.0 if self.mudo else self.VOLUME_MUSICA)
            pygame.mixer.music.play(-1, fade_ms=350)
            self.faixa_atual = faixa
        except (pygame.error, OSError) as excecao:
            print(f"Não foi possível carregar a trilha {faixa}: {excecao}")

    def tocar_efeito(self, nome: str):
        if not self.disponivel or self.mudo:
            return
        som = self.sons.get(nome)
        if som:
            som.play()

    def alternar_mudo(self) -> bool:
        self.mudo = not self.mudo
        if self.disponivel:
            pygame.mixer.music.set_volume(0.0 if self.mudo else self.VOLUME_MUSICA)
            for nome, som in self.sons.items():
                som.set_volume(0.0 if self.mudo else self.VOLUMES_EFEITOS[nome])
        return self.mudo


class Grafico:
    """Desenha em coordenadas lógicas (WIDTH x HEIGHT) direto na resolução real da janela.

    Nada é ampliado depois de pronto: retângulos, linhas, textos e sprites são
    redesenhados já no tamanho final, o que mantém a nitidez em qualquer tela.
    A proporção é preservada, com barras pretas quando a tela não é 3:2.
    """

    def __init__(self, superficie):
        self.tremor_x = self.tremor_y = 0  # deslocamento lógico (tremor de tela)
        self.cache_sprites = {}
        self.cache_fontes = {}
        self.configurar(superficie)

    def configurar(self, superficie):
        self.superficie = superficie
        largura_janela, altura_janela = self.tamanho = superficie.get_size()
        self.escala = min(largura_janela / LARGURA, altura_janela / ALTURA)
        largura_jogo, altura_jogo = round(LARGURA * self.escala), round(ALTURA * self.escala)
        self.margem_x, self.margem_y = (largura_janela - largura_jogo) // 2, (altura_janela - altura_jogo) // 2
        self.area = pygame.Rect(self.margem_x, self.margem_y, largura_jogo, altura_jogo)
        self.cache_sprites.clear()
        self.cache_fontes.clear()

    def sincronizar(self, superficie):
        if superficie.get_size() != self.tamanho or superficie is not self.superficie:
            self.configurar(superficie)

    def iniciar_quadro(self):
        self.superficie.set_clip(None)
        self.superficie.fill((0, 0, 0))
        self.superficie.set_clip(self.area)

    # --- conversões lógico -> pixels reais ---
    def para_logico(self, x, y):
        return ((x - self.margem_x) / self.escala, (y - self.margem_y) / self.escala)

    def para_pixels(self, x, y):
        return (self.margem_x + round((x + self.tremor_x) * self.escala), self.margem_y + round((y + self.tremor_y) * self.escala))

    def caixa(self, retangulo):
        x, y, larg, alt = retangulo
        esquerda, topo = self.para_pixels(x, y)
        direita, inferior = self.para_pixels(x + larg, y + alt)
        return pygame.Rect(esquerda, topo, direita - esquerda, inferior - topo)

    def espessura(self, largura):
        return max(1, round(largura * self.escala)) if largura else 0

    # --- primitivas ---
    def preencher(self, cor):
        self.superficie.fill(cor, self.area)

    def retangulo(self, cor, retangulo, largura=0, raio_borda=0):
        pygame.draw.rect(self.superficie, cor, self.caixa(retangulo), self.espessura(largura), border_radius=round(raio_borda * self.escala))

    def linha(self, cor, inicio, fim, largura=1):
        pygame.draw.line(self.superficie, cor, self.para_pixels(*inicio), self.para_pixels(*fim), self.espessura(largura))

    def circulo(self, cor, centro, raio, largura=0):
        pygame.draw.circle(self.superficie, cor, self.para_pixels(*centro), max(1, round(raio * self.escala)), self.espessura(largura))

    def elipse(self, cor, retangulo, largura=0):
        pygame.draw.ellipse(self.superficie, cor, self.caixa(retangulo), self.espessura(largura))

    def arco(self, cor, retangulo, inicio, parada, largura=1):
        pygame.draw.arc(self.superficie, cor, self.caixa(retangulo), inicio, parada, self.espessura(largura))

    def preencher_alfa(self, retangulo, rgba):
        caixa = self.caixa(retangulo)
        camada = pygame.Surface(caixa.size, pygame.SRCALPHA)
        camada.fill(rgba)
        self.superficie.blit(camada, caixa.topleft)

    # --- sprites e texto ---
    def desenhar_sprite(self, origem, tamanho, centro=None, canto_sup_esq=None):
        tecla = (id(origem), tamanho)
        imagem = self.cache_sprites.get(tecla)
        if imagem is None:
            imagem = pygame.transform.scale(origem, (max(1, round(tamanho[0] * self.escala)), max(1, round(tamanho[1] * self.escala))))
            self.cache_sprites[tecla] = imagem
        if centro is not None:
            destino = imagem.get_rect(center=self.para_pixels(*centro))
        else:
            destino = imagem.get_rect(topleft=self.para_pixels(*canto_sup_esq))
        self.superficie.blit(imagem, destino)

    def escrever(self, fonte, tamanho, texto, cor, x, y, centro=False):
        tecla = (id(fonte), tamanho)
        fonte_escalada = self.cache_fontes.get(tecla)
        if fonte_escalada is None:
            fonte_escalada = pygame.font.Font(None, max(1, round(tamanho * self.escala)))
            self.cache_fontes[tecla] = fonte_escalada
        superficie = fonte_escalada.render(str(texto), True, cor)
        retangulo = superficie.get_rect()
        if centro:
            retangulo.center = self.para_pixels(x, y)
        else:
            retangulo.topleft = self.para_pixels(x, y)
        self.superficie.blit(superficie, retangulo)


class Jogo:
    def __init__(self):
        pygame.init()
        # Toda a lógica e o layout seguem em coordenadas WIDTH x HEIGHT; o desenho
        # é feito direto na resolução da janela por Grafico (sem ampliar imagem pronta).
        self.tela_cheia = not MODO_SEM_JANELA
        self.janela = self.criar_janela()
        self.desenho = Grafico(self.janela)
        pygame.display.set_caption("Órbita Zero: Protocolo Íris")
        self.relogio = pygame.time.Clock()
        self.executando = True
        self.gerador = random.Random()

        self.fonte_minuscula = pygame.font.Font(None, 19)
        self.fonte_pequena = pygame.font.Font(None, 24)
        self.fonte_corpo = pygame.font.Font(None, 29)
        self.fonte_media = pygame.font.Font(None, 36)
        self.fonte_grande = pygame.font.Font(None, 58)
        self.fonte_titulo = pygame.font.Font(None, 78)
        self.tamanhos_fontes = {
            id(self.fonte_minuscula): 19, id(self.fonte_pequena): 24, id(self.fonte_corpo): 29,
            id(self.fonte_media): 36, id(self.fonte_grande): 58, id(self.fonte_titulo): 78,
        }

        self.imagens = self.carregar_imagens()
        self.quadros_jogador = [
            pygame.transform.scale(self.imagens["player_0"], (LARGURA_JOGADOR, ALTURA_JOGADOR)),
            pygame.transform.scale(self.imagens["player_1"], (LARGURA_JOGADOR, ALTURA_JOGADOR)),
        ]
        self.tamanhos_itens = tamanhos_itens = {
            "fuel": (34, 38),
            "keycard": (40, 36),
            "ion": (36, 40),
            "coil": (40, 40),
            "beacon": (40, 40),
            "hazard": (42, 42),
            "shield": (40, 40),
        }
        self.imagens_itens = {
            tipo: pygame.transform.scale(self.imagens[f"item_{tipo}"], tamanho)
            for tipo, tamanho in tamanhos_itens.items()
        }
        self.imagens_itens_pequenas = {
            tipo: pygame.transform.scale(self.imagens[f"item_{tipo}"], (24, 24))
            for tipo in META_ITENS
        }

        self.audio = GerenciadorAudio()
        self.caminho_recorde = RAIZ / "save_data" / "recorde.json"
        self.recorde = self.carregar_recorde()
        self.estrelas = [
            (
                self.gerador.randrange(LARGURA),
                self.gerador.randrange(ALTURA_HUD, ALTURA - 24),
                self.gerador.uniform(9.0, 56.0),
                self.gerador.choice((1, 1, 2, 2, 3)),
                self.gerador.choice(((87, 132, 161), (120, 156, 175), (66, 104, 132))),
            )
            for _ in range(82)
        ]
        self.tempo_animacao = 0.0
        self.estado = "menu"
        self.indice_setor = 0
        self.pontuacao = 0
        self.vidas = 3
        self.tempo_restante = 0.0
        self.contagens = {}
        self.jogador_x = LARGURA / 2
        self.jogador_y = ALTURA - 91
        self.quadro_jogador = 0
        self.relogio_anim_jogador = 0.0
        self.itens = []
        self.particulas = []
        self.textos_flutuantes = []
        self.tempo_no_setor = 0.0
        self.relogio_geracao = 0.0
        self.proxima_queda_escudo = 8.0
        self.invulneravel = 0.0
        self.escudo_ativo = False
        self.tempo_tremor = 0.0
        self.tempo_flash = 0.0
        self.motivo_derrota = "hull"
        self.audio.tocar_musica("menu")

    def carregar_imagens(self):
        arquivos = {
            "player_0": "player_0.png",
            "player_1": "player_1.png",
            "item_fuel": "fuel_cell.png",
            "item_keycard": "keycard.png",
            "item_ion": "ion_charge.png",
            "item_coil": "jump_coil.png",
            "item_beacon": "beacon.png",
            "item_hazard": "scrap.png",
            "item_shield": "shield.png",
        }
        imagens = {}
        for tecla, nome_arquivo in arquivos.items():
            caminho = RAIZ / "assets" / "img" / nome_arquivo
            imagens[tecla] = pygame.image.load(str(caminho)).convert_alpha()
        return imagens

    def carregar_recorde(self) -> int:
        try:
            dados = json.loads(self.caminho_recorde.read_text(encoding="utf-8"))
            return max(0, int(dados.get("recorde", 0)))
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            return 0

    def salvar_recorde(self):
        if self.pontuacao <= self.recorde:
            return
        self.recorde = self.pontuacao
        try:
            self.caminho_recorde.parent.mkdir(parents=True, exist_ok=True)
            self.caminho_recorde.write_text(
                json.dumps({"recorde": self.recorde}, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError as excecao:
            print(f"Não foi possível salvar o recorde: {excecao}")

    @property
    def setor(self):
        return SETORES[self.indice_setor]

    def iniciar_campanha(self):
        self.pontuacao = 0
        self.vidas = 3
        self.indice_setor = 0
        self.contagens = {}
        self.itens.clear()
        self.particulas.clear()
        self.textos_flutuantes.clear()
        self.escudo_ativo = False
        self.invulneravel = 0.0
        self.estado = "intro"
        self.audio.tocar_musica("menu")

    def iniciar_setor(self, indice: int):
        self.indice_setor = indice
        self.contagens = {objetivo["kind"]: 0 for objetivo in self.setor["objectives"]}
        self.tempo_restante = float(self.setor["time"])
        self.tempo_no_setor = 0.0
        self.relogio_geracao = 0.0
        self.proxima_queda_escudo = self.gerador.uniform(7.0, 10.0)
        self.itens.clear()
        self.particulas.clear()
        self.textos_flutuantes.clear()
        self.jogador_x = LARGURA / 2
        self.jogador_y = ALTURA - 91
        self.quadro_jogador = 0
        self.relogio_anim_jogador = 0.0
        self.invulneravel = 0.0
        self.escudo_ativo = False
        self.tempo_tremor = 0.0
        self.tempo_flash = 0.0
        self.estado = "play"
        self.audio.tocar_musica("game")

    def ir_para_menu(self):
        self.estado = "menu"
        self.itens.clear()
        self.particulas.clear()
        self.textos_flutuantes.clear()
        self.audio.tocar_musica("menu")

    def criar_janela(self):
        if MODO_SEM_JANELA:
            return pygame.display.set_mode((LARGURA, ALTURA))
        if self.tela_cheia:
            return pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        return pygame.display.set_mode((LARGURA, ALTURA), pygame.RESIZABLE)

    def alternar_tela_cheia(self):
        if MODO_SEM_JANELA:
            return
        self.tela_cheia = not self.tela_cheia
        self.janela = self.criar_janela()

    def tratar_evento(self, evento):
        if evento.type == pygame.QUIT:
            self.executando = False
            return
        if evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            if self.estado == "menu" and BOTAO_SAIR.collidepoint(self.desenho.para_logico(*evento.pos)):
                self.executando = False
            return
        if evento.type != pygame.KEYDOWN:
            return

        tecla = evento.key
        if tecla == pygame.K_F11 or (tecla == pygame.K_RETURN and pygame.key.get_mods() & pygame.KMOD_ALT):
            self.alternar_tela_cheia()
            return
        if tecla == pygame.K_m:
            mudo = self.audio.alternar_mudo()
            print("Som silenciado." if mudo else "Som ativado.")
            return

        if self.estado in ("play", "pause", "win", "lose") and tecla == pygame.K_r:
            self.iniciar_campanha()
            return

        if self.estado == "menu":
            if tecla in (pygame.K_RETURN, pygame.K_SPACE):
                self.iniciar_campanha()
            elif tecla in (pygame.K_ESCAPE, pygame.K_q):
                self.executando = False
            return

        if self.estado == "intro":
            if tecla in (pygame.K_RETURN, pygame.K_SPACE):
                self.iniciar_setor(0)
            elif tecla == pygame.K_ESCAPE:
                self.ir_para_menu()
            return

        if self.estado == "play":
            if tecla in (pygame.K_p, pygame.K_ESCAPE):
                self.estado = "pause"
            return

        if self.estado == "pause":
            if tecla in (pygame.K_p, pygame.K_ESCAPE, pygame.K_RETURN, pygame.K_SPACE):
                self.estado = "play"
            elif tecla == pygame.K_BACKSPACE:
                self.ir_para_menu()
            return

        if self.estado == "between":
            if tecla in (pygame.K_RETURN, pygame.K_SPACE):
                self.iniciar_setor(self.indice_setor + 1)
            elif tecla == pygame.K_ESCAPE:
                self.ir_para_menu()
            return

        if self.estado in ("win", "lose"):
            if tecla in (pygame.K_RETURN, pygame.K_SPACE):
                self.ir_para_menu()

    def atualizar(self, delta_t: float):
        self.tempo_animacao += delta_t
        if self.estado == "play":
            self.atualizar_partida(delta_t)
        elif self.estado == "menu":
            # Pequeno movimento no menu para manter a tela viva.
            self.relogio_anim_jogador += delta_t
            self.quadro_jogador = int(self.relogio_anim_jogador / 0.28) % 2

    def atualizar_partida(self, delta_t: float):
        self.tempo_no_setor += delta_t
        self.tempo_restante = max(0.0, self.tempo_restante - delta_t)
        self.invulneravel = max(0.0, self.invulneravel - delta_t)
        self.tempo_tremor = max(0.0, self.tempo_tremor - delta_t)
        self.tempo_flash = max(0.0, self.tempo_flash - delta_t)

        teclas = pygame.key.get_pressed()
        direcao = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            direcao -= 1
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            direcao += 1
        if direcao:
            self.jogador_x += direcao * VELOCIDADE_JOGADOR * delta_t
            self.quadro_jogador = int(self.tempo_animacao / 0.13) % 2
        else:
            self.quadro_jogador = int(self.tempo_animacao / 0.32) % 2 if self.escudo_ativo else 0
        self.jogador_x = max(AREA_ESQUERDA + LARGURA_JOGADOR / 2, min(AREA_DIREITA - LARGURA_JOGADOR / 2, self.jogador_x))

        if self.tempo_restante <= 0.0:
            self.encerrar_campanha("time")
            return

        self.relogio_geracao += delta_t
        while self.relogio_geracao >= self.setor["spawn_interval"]:
            self.relogio_geracao -= self.setor["spawn_interval"]
            self.gerar_item()

        if self.tempo_no_setor >= self.proxima_queda_escudo and not self.escudo_ativo:
            self.itens.append(self.criar_item("shield"))
            self.proxima_queda_escudo += self.gerador.uniform(15.0, 20.0)

        retangulo_jogador = pygame.Rect(0, 0, LARGURA_JOGADOR - 13, ALTURA_JOGADOR - 14)
        retangulo_jogador.center = (round(self.jogador_x), round(self.jogador_y + 2))
        para_remover = []
        for item in self.itens:
            item.y += item.velocidade * delta_t
            item.fase += delta_t * 4.0
            imagem = self.imagens_itens[item.tipo]
            retangulo_item = imagem.get_rect(center=(round(item.x), round(item.y)))
            if retangulo_item.colliderect(retangulo_jogador):
                self.coletar_ou_colidir(item)
                para_remover.append(item)
                if self.estado != "play":
                    break
            elif item.y > CHAO_Y + 28:
                para_remover.append(item)
        for item in para_remover:
            if item in self.itens:
                self.itens.remove(item)

        for particula in self.particulas:
            particula.x += particula.velocidade_x * delta_t
            particula.y += particula.velocidade_y * delta_t
            particula.velocidade_x *= max(0.0, 1.0 - delta_t * 2.2)
            particula.velocidade_y += 210.0 * delta_t
            particula.vida -= delta_t
        self.particulas = [particula for particula in self.particulas if particula.vida > 0]
        for mensagem in self.textos_flutuantes:
            mensagem.y -= 36 * delta_t
            mensagem.vida -= delta_t
        self.textos_flutuantes = [mensagem for mensagem in self.textos_flutuantes if mensagem.vida > 0]

        if self.estado == "play" and all(
            self.contagens.get(meta["kind"], 0) >= meta["goal"] for meta in self.setor["objectives"]
        ):
            self.concluir_setor()

    def gerar_item(self):
        restantes = [
            meta for meta in self.setor["objectives"]
            if self.contagens.get(meta["kind"], 0) < meta["goal"]
        ]
        if not restantes:
            return
        if self.gerador.random() < self.setor["hazard_chance"]:
            tipo = "hazard"
        else:
            tipo = self.gerador.choice(restantes)["kind"]
        self.itens.append(self.criar_item(tipo))

    def criar_item(self, tipo: str) -> ItemCaindo:
        return ItemCaindo(
            tipo=tipo,
            x=float(self.gerador.randint(AREA_ESQUERDA + 28, AREA_DIREITA - 28)),
            y=float(ALTURA_HUD + 19),
            velocidade=float(self.gerador.uniform(self.setor["speed_min"], self.setor["speed_max"])),
            fase=self.gerador.random() * 6.28,
        )

    def coletar_ou_colidir(self, item: ItemCaindo):
        if item.tipo == "hazard":
            self.sofrer_dano(item.x, item.y)
            return
        if item.tipo == "shield":
            self.escudo_ativo = True
            self.audio.tocar_efeito("power")
            self.gerar_particulas(item.x, item.y, META_ITENS["shield"]["color"], 14)
            self.textos_flutuantes.append(TextoFlutuante("ESCUDO ATIVO · 1 IMPACTO", item.x, item.y, TURQUESA))
            return

        objetivo = next((meta for meta in self.setor["objectives"] if meta["kind"] == item.tipo), None)
        if objetivo is None or self.contagens.get(item.tipo, 0) >= objetivo["goal"]:
            return
        self.contagens[item.tipo] += 1
        self.pontuacao += objetivo["points"]
        self.salvar_recorde()
        self.audio.tocar_efeito("pickup")
        self.gerar_particulas(item.x, item.y, META_ITENS[item.tipo]["color"], 9)
        self.textos_flutuantes.append(TextoFlutuante(f"+{objetivo['points']}", item.x, item.y, META_ITENS[item.tipo]["color"]))

    def sofrer_dano(self, x: float, y: float):
        if self.invulneravel > 0:
            self.gerar_particulas(x, y, (255, 136, 108), 5)
            return
        if self.escudo_ativo:
            self.escudo_ativo = False
            self.invulneravel = 0.75
            self.audio.tocar_efeito("power")
            self.gerar_particulas(self.jogador_x, self.jogador_y, TURQUESA, 15)
            self.textos_flutuantes.append(TextoFlutuante("IMPACTO BLOQUEADO", self.jogador_x, self.jogador_y - 40, TURQUESA))
            return

        self.vidas -= 1
        self.invulneravel = 1.2
        self.tempo_tremor = 0.24
        self.tempo_flash = 0.15
        self.audio.tocar_efeito("damage")
        self.gerar_particulas(self.jogador_x, self.jogador_y, VERMELHO, 12)
        self.textos_flutuantes.append(TextoFlutuante("DANO · -1 VIDA", self.jogador_x, self.jogador_y - 40, VERMELHO))
        if self.vidas <= 0:
            self.encerrar_campanha("hull")

    def gerar_particulas(self, x: float, y: float, cor: tuple, quantidade: int):
        self.particulas.extend(Particula.criar(x, y, cor, self.gerador) for _ in range(quantidade))

    def concluir_setor(self):
        if self.estado != "play":
            return
        bonus = int(self.tempo_restante) * 8 + self.vidas * 75
        self.pontuacao += bonus
        self.salvar_recorde()
        self.itens.clear()
        if self.indice_setor == len(SETORES) - 1:
            self.estado = "win"
            self.audio.tocar_efeito("victory")
            self.audio.tocar_musica("menu")
        else:
            self.estado = "between"
            self.audio.tocar_efeito("sector_clear")
            self.audio.tocar_musica("menu")

    def encerrar_campanha(self, motivo: str):
        if self.estado not in ("play", "pause"):
            return
        self.motivo_derrota = motivo
        self.estado = "lose"
        self.itens.clear()
        self.salvar_recorde()
        self.audio.tocar_efeito("defeat")
        self.audio.tocar_musica("menu")

    def desenhar_fundo(self, indice_paleta: int | None = None):
        if indice_paleta is None:
            indice_paleta = min(self.indice_setor, len(PALETAS) - 1)
        paleta = PALETAS[indice_paleta]
        self.desenho.preencher(paleta["bg"])
        # Faixas largas e discretas ajudam a separar planos sem pesar a tela.
        for fileira in range(4):
            tom = tuple(min(255, canal + fileira * 2) for canal in paleta["bg"])
            self.desenho.retangulo(tom, (0, ALTURA_HUD + fileira * 108, LARGURA, 108))
        # Planeta/anel ao fundo, em pixel-art geométrica.
        planeta_x, planeta_y = 792, 210
        self.desenho.circulo(paleta["planet"], (planeta_x, planeta_y), 108)
        self.desenho.circulo(paleta["mid"], (planeta_x - 19, planeta_y - 16), 96)
        self.desenho.arco(paleta["accent"], (planeta_x - 132, planeta_y - 34, 264, 102), 3.35, 6.05, 3)
        self.desenho.arco(paleta["accent"], (planeta_x - 145, planeta_y - 26, 290, 94), 3.38, 6.0, 1)
        # Estrelas em três velocidades para um parallax sutil.
        altura_campo = ALTURA - ALTURA_HUD - 20
        for x, y_base, velocidade, tamanho, cor in self.estrelas:
            y = ALTURA_HUD + ((y_base - ALTURA_HUD + self.tempo_animacao * velocidade) % altura_campo)
            self.desenho.retangulo(cor, (x, int(y), tamanho, tamanho))
        # Painéis verticais da estação e luzes de navegação.
        self.desenho.retangulo((8, 22, 39), (0, ALTURA_HUD, 37, ALTURA - ALTURA_HUD))
        self.desenho.retangulo((8, 22, 39), (LARGURA - 37, ALTURA_HUD, 37, ALTURA - ALTURA_HUD))
        self.desenho.linha(paleta["accent"], (37, ALTURA_HUD), (37, ALTURA), 2)
        self.desenho.linha(paleta["accent"], (LARGURA - 37, ALTURA_HUD), (LARGURA - 37, ALTURA), 2)
        for y in range(ALTURA_HUD + 24, ALTURA - 45, 68):
            self.desenho.retangulo(paleta["accent"], (14, y, 8, 19), raio_borda=2)
            self.desenho.retangulo(paleta["accent"], (LARGURA - 22, y, 8, 19), raio_borda=2)
        self.desenho.retangulo((5, 14, 29), (0, CHAO_Y, LARGURA, ALTURA - CHAO_Y))
        self.desenho.linha(paleta["accent"], (38, CHAO_Y), (LARGURA - 38, CHAO_Y), 2)
        for x in range(58, LARGURA - 58, 76):
            self.desenho.retangulo((34, 77, 95), (x, CHAO_Y + 9, 35, 4))

    def desenhar_painel(self, retangulo, borda=TURQUESA, preenchimento=(7, 20, 37, 239), largura=2):
        self.desenho.preencher_alfa(retangulo, preenchimento)
        self.desenho.retangulo(borda, retangulo, largura, raio_borda=6)
        # Cortes de canto com assinatura visual consistente.
        canto = 14
        self.desenho.linha(borda, retangulo.topleft, (retangulo.left + canto, retangulo.top), 4)
        self.desenho.linha(borda, retangulo.topleft, (retangulo.left, retangulo.top + canto), 4)
        self.desenho.linha(borda, retangulo.bottomright, (retangulo.right - canto, retangulo.bottom), 4)
        self.desenho.linha(borda, retangulo.bottomright, (retangulo.right, retangulo.bottom - canto), 4)

    def desenhar_texto(self, texto, x, y, fonte=None, cor=BRANCO, centro=False):
        fonte = fonte or self.fonte_corpo
        self.desenho.escrever(fonte, self.tamanhos_fontes[id(fonte)], texto, cor, x, y, centro)

    def quebrar_texto(self, texto: str, fonte, largura_maxima: int):
        linhas = []
        for paragrafo in texto.split("\n"):
            palavras = paragrafo.split()
            if not palavras:
                linhas.append("")
                continue
            linha = palavras[0]
            for palavra in palavras[1:]:
                candidata = linha + " " + palavra
                if fonte.size(candidata)[0] <= largura_maxima:
                    linha = candidata
                else:
                    linhas.append(linha)
                    linha = palavra
            linhas.append(linha)
        return linhas

    def desenhar_texto_quebrado(self, texto, x, y, largura_maxima, fonte=None, cor=BRANCO, espaco_linhas=6, centro=False):
        fonte = fonte or self.fonte_corpo
        linhas = self.quebrar_texto(texto, fonte, largura_maxima)
        altura_linha = fonte.get_linesize() + espaco_linhas
        for indice, linha in enumerate(linhas):
            self.desenhar_texto(linha, x, y + indice * altura_linha, fonte, cor, centro=centro)
        return len(linhas) * altura_linha

    def desenhar_menu(self):
        self.desenhar_fundo(0)
        # Marca e quadro principal.
        self.desenhar_texto("ESTAÇÃO ÍRIS-9  /  CANAL DE EMERGÊNCIA", 28, 22, self.fonte_minuscula, CINZA)
        self.desenhar_texto("ÓRBITA ZERO", LARGURA / 2, 91, self.fonte_titulo, DOURADO, centro=True)
        self.desenhar_texto("PROTOCOLO ÍRIS  ·  ARCADE 2D PIXEL ART", LARGURA / 2, 148, self.fonte_pequena, TURQUESA, centro=True)
        painel = pygame.Rect(84, 195, 792, 286)
        self.desenhar_painel(painel, borda=TURQUESA)
        # Personagem e distintivo original do jogo.
        self.desenho.desenhar_sprite(self.imagens[f"player_{self.quadro_jogador}"], (96, 128), centro=(174, 334))
        self.desenhar_texto("LIRA", 174, 414, self.fonte_pequena, DOURADO, centro=True)
        self.desenhar_texto("MECÂNICA DE BORDO", 174, 438, self.fonte_minuscula, CINZA, centro=True)
        self.desenho.linha((42, 91, 111), (250, 218), (250, 458), 2)
        self.desenhar_texto("SINAL DE SOCORRO", 282, 220, self.fonte_pequena, DOURADO)
        historia = (
            "Após uma falha no reator, Lira ficou presa na estação Íris-9. "
            "O protocolo autônomo NEXO lacrou as saídas; destroços caem pelos corredores. "
            "Recupere peças de fuga, desvie dos perigos e escape antes do colapso."
        )
        self.desenhar_texto_quebrado(historia, 282, 258, 540, self.fonte_corpo, BRANCO, espaco_linhas=8)
        self.desenhar_texto("ENTER  ·  INICIAR CAMPANHA", LARGURA / 2, 464, self.fonte_media, TURQUESA, centro=True)
        self.desenhar_texto("SETAS ou A / D  ·  mover", 111, 520, self.fonte_pequena, BRANCO)
        self.desenhar_texto("P ou ESC  ·  pausar", 380, 520, self.fonte_pequena, BRANCO)
        self.desenhar_texto("M  ·  silenciar / ativar som", 605, 520, self.fonte_pequena, BRANCO)
        self.desenhar_texto(f"RECORDE  {self.recorde:06d}", 111, 559, self.fonte_pequena, DOURADO)
        self.desenhar_texto("R  ·  reiniciar durante uma partida", 605, 559, self.fonte_pequena, CINZA)
        sobre = BOTAO_SAIR.collidepoint(self.desenho.para_logico(*pygame.mouse.get_pos()))
        self.desenhar_texto("Q  ·  sair do jogo", 380, 559, self.fonte_pequena, VERMELHO if sobre else BRANCO)
        self.desenho.retangulo((5, 14, 29), (0, 594, LARGURA, 46))
        self.desenho.linha((34, 77, 95), (38, 594), (LARGURA - 38, 594), 2)
        self.desenhar_texto(self.status_audio() + "  ·  M para alternar", LARGURA / 2, 609, self.fonte_minuscula, CINZA, centro=True)

    def desenhar_introducao(self):
        self.desenhar_fundo(0)
        self.desenhar_texto("ÓRBITA ZERO  /  REGISTRO DE VOO 01", 30, 22, self.fonte_minuscula, CINZA)
        painel = pygame.Rect(90, 76, 780, 500)
        self.desenhar_painel(painel, borda=DOURADO)
        self.desenhar_texto("TRANSMISSÃO DE EMERGÊNCIA", LARGURA / 2, 122, self.fonte_media, DOURADO, centro=True)
        self.desenhar_texto("ÍRIS-9  ·  SETOR 01", LARGURA / 2, 160, self.fonte_pequena, TURQUESA, centro=True)
        historia = (
            "Lira, mecânica de bordo, desperta quando o reator da estação Íris-9 entra em falha. "
            "O sistema NEXO inicia um bloqueio automático e sela a cápsula de fuga. "
            "Colete os componentes indicados em cada setor e evite os destroços: cada impacto "
            "custa uma vida. Um escudo de campo, quando aparece, absorve um impacto."
        )
        self.desenhar_texto_quebrado(historia, 150, 207, 660, self.fonte_corpo, BRANCO, espaco_linhas=9)
        self.desenho.linha((42, 91, 111), (148, 362), (812, 362), 2)
        self.desenhar_texto("CAMPANHA · 3 SETORES", 150, 383, self.fonte_pequena, DOURADO)
        self.desenhar_texto("SETOR 01: 6 CÉLULAS + 2 CARTÕES DE ACESSO", 150, 414, self.fonte_corpo, BRANCO)
        self.desenhar_texto("3 vidas · cronômetro por setor · pontos por coleta", 150, 447, self.fonte_pequena, CINZA)
        self.desenhar_texto("Pausa: P/ESC   |   Silenciar: M   |   Reiniciar: R", 150, 474, self.fonte_pequena, CINZA)
        self.desenhar_texto("ENTER  ·  COMEÇAR A FUGA", LARGURA / 2, 527, self.fonte_media, TURQUESA, centro=True)
        self.desenhar_texto("ESC  ·  voltar ao menu", LARGURA / 2, 556, self.fonte_minuscula, CINZA, centro=True)

    def desenhar_partida(self):
        paleta = PALETAS[min(self.indice_setor, len(PALETAS) - 1)]
        deslocamento_x = 0
        deslocamento_y = 0
        if self.tempo_tremor > 0:
            forca = int(5 * self.tempo_tremor / 0.24) + 1
            deslocamento_x = self.gerador.randint(-forca, forca)
            deslocamento_y = self.gerador.randint(-forca, forca)
        if deslocamento_x or deslocamento_y:
            self.desenho.preencher(ESCURO)
            self.desenho.tremor_x, self.desenho.tremor_y = deslocamento_x, deslocamento_y
        self.desenhar_fundo(min(self.indice_setor, len(PALETAS) - 1))
        self.desenhar_hud(paleta)

        # Itens e perigos caem dentro do corredor.
        for item in self.itens:
            imagem = self.imagens_itens[item.tipo]
            oscilacao = int(2 * pygame.math.Vector2(0, 1).rotate(item.fase * 18).y)
            retangulo = imagem.get_rect(center=(round(item.x), round(item.y + oscilacao)))
            if item.tipo in ("shield", "fuel", "beacon"):
                brilho = META_ITENS[item.tipo]["color"]
                self.desenho.circulo(brilho, retangulo.center, max(retangulo.width, retangulo.height) // 2 + 4, 1)
            self.desenho.desenhar_sprite(self.imagens[f"item_{item.tipo}"], self.tamanhos_itens[item.tipo], centro=retangulo.center)

        # Partículas quadradas e textos de feedback.
        for particula in self.particulas:
            proporcao_alfa = max(0.0, min(1.0, particula.vida / max(0.001, particula.vida_maxima)))
            cor = tuple(int(canal_cor * proporcao_alfa) for canal_cor in particula.cor[:3])
            self.desenho.retangulo(cor, (int(particula.x), int(particula.y), particula.tamanho, particula.tamanho))
        for mensagem in self.textos_flutuantes:
            self.desenhar_texto(mensagem.texto, mensagem.x, mensagem.y, self.fonte_pequena, mensagem.cor, centro=True)

        # Personagem piscando após dano; animação de corrida em dois quadros.
        visivel = self.invulneravel <= 0 or int(self.tempo_animacao * 14) % 2 == 0
        retangulo_jogador = self.quadros_jogador[self.quadro_jogador].get_rect(
            center=(round(self.jogador_x), round(self.jogador_y))
        )
        if visivel:
            if self.escudo_ativo:
                pulso = 2 * (1 + int((1 + pygame.math.Vector2(1, 0).rotate(self.tempo_animacao * 170).x) * 2))
                self.desenho.elipse(
                    TURQUESA,
                    retangulo_jogador.inflate(22 + pulso, 18 + pulso),
                    2,
                )
            self.desenho.desenhar_sprite(self.imagens[f"player_{self.quadro_jogador}"], (LARGURA_JOGADOR, ALTURA_JOGADOR), centro=retangulo_jogador.center)
        if self.tempo_flash > 0:
            self.desenho.preencher_alfa((0, 0, LARGURA, ALTURA), (255, 68, 76, int(60 * self.tempo_flash / 0.15)))
        self.desenho.retangulo((5, 14, 29), (0, 608, LARGURA, 32))
        self.desenho.linha(paleta["accent"], (38, 608), (LARGURA - 38, 608), 1)
        self.desenhar_texto("SETAS ou A/D MOVER   ·   P/ESC PAUSAR   ·   M SOM", LARGURA / 2, 619, self.fonte_minuscula, CINZA, centro=True)

        self.desenho.tremor_x = self.desenho.tremor_y = 0

    def desenhar_hud(self, paleta):
        self.desenho.preencher_alfa((0, 0, LARGURA, ALTURA_HUD), (4, 12, 26, 242))
        self.desenho.linha(paleta["accent"], (0, ALTURA_HUD - 2), (LARGURA, ALTURA_HUD - 2), 2)
        self.desenhar_texto(f"SETOR {self.indice_setor + 1:02d} / 03", 22, 12, self.fonte_minuscula, paleta["accent"])
        self.desenhar_texto(self.setor["name"], 22, 31, self.fonte_pequena, BRANCO)
        self.desenhar_texto(f"PONTOS  {self.pontuacao:06d}", 628, 14, self.fonte_pequena, DOURADO)
        self.desenhar_texto(f"TEMPO  {self.formatar_tempo(self.tempo_restante)}", 814, 14, self.fonte_pequena, TURQUESA)
        # Alvos com ícones/counters para que as regras estejam sempre visíveis.
        posicoes_x = (22, 236)
        for indice, objetivo in enumerate(self.setor["objectives"]):
            x = posicoes_x[indice]
            self.desenho.desenhar_sprite(self.imagens[f"item_{objetivo['kind']}"], (24, 24), canto_sup_esq=(x, 62))
            self.desenhar_texto(objetivo["label"], x + 30, 59, self.fonte_minuscula, CINZA)
            contagem = self.contagens.get(objetivo["kind"], 0)
            self.desenhar_texto(f"{contagem}/{objetivo['goal']}", x + 30, 76, self.fonte_pequena, BRANCO)
            x_barra, y_barra, larg_barra = x + 95, 70, 112
            self.desenho.retangulo((29, 49, 65), (x_barra, y_barra, larg_barra, 8), raio_borda=4)
            proporcao = min(1.0, contagem / objetivo["goal"])
            self.desenho.retangulo(paleta["accent"], (x_barra, y_barra, int(larg_barra * proporcao), 8), raio_borda=4)
        self.desenhar_texto("VIDAS", 472, 63, self.fonte_minuscula, CINZA)
        for i in range(3):
            cor = VERMELHO if i < self.vidas else (56, 66, 78)
            self.desenhar_coracao(520 + i * 25, 75, cor)
        if self.escudo_ativo:
            self.desenho.desenhar_sprite(self.imagens["item_shield"], (24, 24), canto_sup_esq=(615, 59))
            self.desenhar_texto("ESCUDO", 642, 65, self.fonte_minuscula, TURQUESA)
        else:
            self.desenhar_texto(self.status_audio(), 702, 72, self.fonte_minuscula, CINZA)

    def desenhar_coracao(self, x, y, cor):
        # Coração em pixels, sem asset externo.
        self.desenho.retangulo(cor, (x, y, 6, 5))
        self.desenho.retangulo(cor, (x + 9, y, 6, 5))
        self.desenho.retangulo(cor, (x - 3, y + 4, 21, 5))
        self.desenho.retangulo(cor, (x, y + 9, 15, 4))
        self.desenho.retangulo(cor, (x + 3, y + 13, 9, 4))
        self.desenho.retangulo(cor, (x + 6, y + 17, 3, 3))

    @staticmethod
    def formatar_tempo(segundos: float) -> str:
        total = max(0, int(segundos))
        return f"{total // 60:02d}:{total % 60:02d}"

    def status_audio(self):
        if not self.audio.disponivel:
            return "ÁUDIO INDISPONÍVEL"
        return "SOM: OFF" if self.audio.mudo else "SOM: ON"

    def desenhar_sobreposicao_pausa(self):
        self.desenho.preencher_alfa((0, 0, LARGURA, ALTURA), (2, 8, 18, 190))
        painel = pygame.Rect(220, 188, 520, 264)
        self.desenhar_painel(painel, borda=DOURADO)
        self.desenhar_texto("PAUSA", LARGURA / 2, 237, self.fonte_grande, DOURADO, centro=True)
        self.desenhar_texto("P / ESC / ENTER  ·  RETOMAR", LARGURA / 2, 303, self.fonte_corpo, BRANCO, centro=True)
        self.desenhar_texto("R  ·  reiniciar campanha", LARGURA / 2, 343, self.fonte_pequena, TURQUESA, centro=True)
        self.desenhar_texto("BACKSPACE  ·  voltar ao menu", LARGURA / 2, 373, self.fonte_pequena, CINZA, centro=True)
        self.desenhar_texto(self.status_audio() + "  ·  M para alternar", LARGURA / 2, 422, self.fonte_minuscula, CINZA, centro=True)

    def desenhar_entre_setores(self):
        self.desenhar_fundo(min(self.indice_setor, len(PALETAS) - 1))
        self.desenhar_texto("ÓRBITA ZERO  /  REGISTRO DE VOO", 30, 22, self.fonte_minuscula, CINZA)
        proximo_setor = SETORES[self.indice_setor + 1]
        painel = pygame.Rect(92, 70, 776, 500)
        self.desenhar_painel(painel, borda=TURQUESA)
        self.desenhar_texto("SETOR CONCLUÍDO", LARGURA / 2, 117, self.fonte_grande, DOURADO, centro=True)
        self.desenhar_texto(f"BÔNUS DE SOBREVIVÊNCIA  ·  RECORDE {self.recorde:06d}", LARGURA / 2, 161, self.fonte_pequena, CINZA, centro=True)
        self.desenhar_texto_quebrado(self.setor["clear_text"], LARGURA / 2, 211, 660, self.fonte_corpo, BRANCO, espaco_linhas=8, centro=True)
        self.desenho.linha((42, 91, 111), (170, 326), (790, 326), 2)
        self.desenhar_texto(f"PRÓXIMO · SETOR {self.indice_setor + 2:02d}", LARGURA / 2, 355, self.fonte_pequena, TURQUESA, centro=True)
        self.desenhar_texto(proximo_setor["name"], LARGURA / 2, 388, self.fonte_media, BRANCO, centro=True)
        self.desenhar_texto_quebrado(proximo_setor["brief"], LARGURA / 2, 428, 650, self.fonte_pequena, CINZA, espaco_linhas=5, centro=True)
        self.desenhar_texto("ENTER  ·  CONTINUAR", LARGURA / 2, 535, self.fonte_media, DOURADO, centro=True)

    def desenhar_final(self):
        indice_paleta = len(PALETAS) - 1 if self.estado == "win" else min(self.indice_setor, len(PALETAS) - 1)
        self.desenhar_fundo(indice_paleta)
        painel = pygame.Rect(110, 74, 740, 490)
        borda = TURQUESA if self.estado == "win" else VERMELHO
        self.desenhar_painel(painel, borda=borda)
        if self.estado == "win":
            titulo, cor_destaque = "FUGA CONFIRMADA", DOURADO
            historia = (
                "A cápsula atravessa a chuva de fragmentos. Lira transmite as coordenadas de Íris-9 "
                "e segue para uma rota segura; o protocolo NEXO finalmente se cala."
            )
        else:
            titulo, cor_destaque = "SINAL PERDIDO", VERMELHO
            if self.motivo_derrota == "time":
                historia = "O tempo se esgota e o bloqueio de NEXO sela a cápsula. A transmissão de Lira fica gravada: tente outra rota e chegue ao próximo setor mais rápido."
            else:
                historia = "Os destroços vencem o escudo da exploradora. NEXO mantém a estação em contenção, mas o registro de voo salvou o caminho para uma nova tentativa."
        self.desenhar_texto(titulo, LARGURA / 2, 132, self.fonte_grande, cor_destaque, centro=True)
        self.desenhar_texto("FIM DA CAMPANHA", LARGURA / 2, 174, self.fonte_pequena, CINZA, centro=True)
        self.desenhar_texto_quebrado(historia, LARGURA / 2, 225, 600, self.fonte_corpo, BRANCO, espaco_linhas=9, centro=True)
        self.desenho.linha((42, 91, 111), (205, 342), (755, 342), 2)
        self.desenhar_texto(f"PONTUAÇÃO  {self.pontuacao:06d}", LARGURA / 2, 378, self.fonte_media, DOURADO, centro=True)
        self.desenhar_texto(f"RECORDE  {self.recorde:06d}     VIDAS RESTANTES  {self.vidas}", LARGURA / 2, 416, self.fonte_pequena, CINZA, centro=True)
        self.desenhar_texto("R  ·  jogar novamente", LARGURA / 2, 475, self.fonte_pequena, TURQUESA, centro=True)
        self.desenhar_texto("ENTER  ·  voltar ao menu", LARGURA / 2, 509, self.fonte_pequena, BRANCO, centro=True)

    def desenhar(self):
        self.janela = pygame.display.get_surface()
        self.desenho.sincronizar(self.janela)
        self.desenho.iniciar_quadro()
        if self.estado == "play":
            self.desenhar_partida()
        elif self.estado == "pause":
            self.desenhar_partida()
            self.desenhar_sobreposicao_pausa()
        elif self.estado == "menu":
            self.desenhar_menu()
        elif self.estado == "intro":
            self.desenhar_introducao()
        elif self.estado == "between":
            self.desenhar_entre_setores()
        elif self.estado in ("win", "lose"):
            self.desenhar_final()

    def executar(self):
        while self.executando:
            delta_t = min(self.relogio.tick(QUADROS_POR_SEGUNDO) / 1000.0, 0.05)
            for evento in pygame.event.get():
                self.tratar_evento(evento)
            self.atualizar(delta_t)
            self.desenhar()
            pygame.display.flip()
        pygame.quit()


def capturar_telas():
    """Gera imagens de demonstração usando exatamente os métodos de desenho do jogo."""
    jogo = Jogo()
    saida = RAIZ / "docs" / "screenshots"
    saida.mkdir(parents=True, exist_ok=True)

    jogo.estado = "menu"
    jogo.tempo_animacao = 1.3
    jogo.desenhar()
    pygame.display.flip()
    pygame.image.save(jogo.janela, str(saida / "01_menu.png"))

    jogo.iniciar_campanha()
    jogo.iniciar_setor(0)
    jogo.estado = "play"
    jogo.tempo_animacao = 6.8
    jogo.pontuacao = 1470
    jogo.tempo_restante = 54
    jogo.contagens = {"fuel": 3, "keycard": 1}
    jogo.jogador_x = 504
    jogo.jogador_y = ALTURA - 91
    jogo.escudo_ativo = True
    jogo.itens = [
        ItemCaindo("fuel", 245, 244, 205, 1.1),
        ItemCaindo("keycard", 655, 344, 185, 2.3),
        ItemCaindo("hazard", 790, 472, 250, 3.4),
        ItemCaindo("shield", 390, 426, 170, 0.6),
    ]
    jogo.particulas = [Particula.criar(504 + i * 3, 500 - i * 2, TURQUESA, jogo.gerador, velocidade=55, vida=0.55) for i in range(7)]
    jogo.textos_flutuantes = [TextoFlutuante("+100", 530, 458, DOURADO, 0.65)]
    jogo.desenhar()
    pygame.display.flip()
    pygame.image.save(jogo.janela, str(saida / "02_partida.png"))

    jogo.estado = "win"
    jogo.indice_setor = 2
    jogo.pontuacao = 8420
    jogo.recorde = max(jogo.recorde, jogo.pontuacao)
    jogo.vidas = 2
    jogo.desenhar()
    pygame.display.flip()
    pygame.image.save(jogo.janela, str(saida / "03_final.png"))
    pygame.quit()
    print(f"Capturas salvas em {saida}")


def teste_rapido():
    jogo = Jogo()
    jogo.tratar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert jogo.estado == "intro", "Enter deve abrir a introdução"
    jogo.tratar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert jogo.estado == "play", "Enter deve iniciar a partida"
    jogo.atualizar(1 / QUADROS_POR_SEGUNDO)
    jogo.desenhar()
    jogo.tratar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p))
    assert jogo.estado == "pause", "P deve pausar"
    jogo.tratar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert jogo.estado == "play", "ESC deve retomar"
    jogo.tratar_evento(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r))
    assert jogo.estado == "intro", "R deve iniciar novamente a campanha"
    pygame.quit()
    print("Smoke test OK: menu, introdução, partida, pausa e reinício.")


def principal():
    analisador = argparse.ArgumentParser(description="Órbita Zero: Protocolo Íris")
    analisador.add_argument("--capture", action="store_true", help="gera capturas de menu, partida e final")
    analisador.add_argument("--smoke-test", action="store_true", help="verifica estados principais sem abrir janela")
    argumentos = analisador.parse_args()
    if argumentos.capture:
        capturar_telas()
    elif argumentos.smoke_test:
        teste_rapido()
    else:
        Jogo().executar()


if __name__ == "__main__":
    principal()
