#!/usr/bin/env python3
"""Gera, sem assets de terceiros, os sprites pixel-art e sons de Órbita Zero.

Requer apenas a biblioteca padrão do Python. Execute na raiz do projeto:
    python tools/generate_assets.py
"""
from __future__ import annotations

import math
import struct
import wave
import zlib
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DIR_IMAGENS = RAIZ / "assets" / "img"
DIR_SONS = RAIZ / "assets" / "audio"
TRANSPARENTE = (0, 0, 0, 0)
TINTA = (12, 22, 38, 255)


class Tela:
    """Pequena tela RGBA para desenhar sprites em blocos, sem dependências."""

    def __init__(self, largura: int, altura: int):
        self.largura = largura
        self.altura = altura
        self.pixels = [[TRANSPARENTE for _ in range(largura)] for _ in range(altura)]

    def retangulo(self, x: int, y: int, largura: int, altura: int, cor):
        for py in range(max(0, y), min(self.altura, y + altura)):
            for px in range(max(0, x), min(self.largura, x + largura)):
                self.pixels[py][px] = cor

    def poligono(self, pontos, cor):
        """Preenchimento scanline simples; suficiente para os poucos cristais."""
        y_min = max(0, min(ponto[1] for ponto in pontos))
        y_max = min(self.altura - 1, max(ponto[1] for ponto in pontos))
        for y in range(y_min, y_max + 1):
            intersecoes = []
            for i, (x1, y1) in enumerate(pontos):
                x2, y2 = pontos[(i + 1) % len(pontos)]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    intersecoes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            intersecoes.sort()
            for i in range(0, len(intersecoes) - 1, 2):
                esquerda = max(0, math.ceil(intersecoes[i]))
                direita = min(self.largura - 1, math.floor(intersecoes[i + 1]))
                for x in range(esquerda, direita + 1):
                    self.pixels[y][x] = cor

    def salvar(self, caminho: Path):
        caminho.parent.mkdir(parents=True, exist_ok=True)
        bruto = bytearray()
        for fileira in self.pixels:
            bruto.append(0)  # filtro PNG: nenhum
            for pixel in fileira:
                bruto.extend(pixel)

        def bloco(tipo: bytes, conteudo: bytes) -> bytes:
            corpo = tipo + conteudo
            return struct.pack(">I", len(conteudo)) + corpo + struct.pack(">I", zlib.crc32(corpo) & 0xFFFFFFFF)

        dados_png = bytearray(b"\x89PNG\r\n\x1a\n")
        dados_png += bloco(b"IHDR", struct.pack(">2I5B", self.largura, self.altura, 8, 6, 0, 0, 0))
        dados_png += bloco(b"IDAT", zlib.compress(bytes(bruto), 9))
        dados_png += bloco(b"IEND", b"")
        caminho.write_bytes(dados_png)


def sprite_jogador(passo: int) -> Tela:
    tela = Tela(24, 32)
    # Botas e pernas: os quadros alternam o apoio para sugerir corrida.
    deslocamento_esq = 1 if passo else 0
    deslocamento_dir = 0 if passo else 1
    tela.retangulo(5 + deslocamento_esq, 27, 6, 3, TINTA)
    tela.retangulo(13 + deslocamento_dir, 27, 6, 3, TINTA)
    tela.retangulo(4 + deslocamento_esq, 29, 8, 2, (241, 128, 72, 255))
    tela.retangulo(12 + deslocamento_dir, 29, 8, 2, (241, 128, 72, 255))
    tela.retangulo(7 + deslocamento_esq, 22, 4, 7, TINTA)
    tela.retangulo(13 + deslocamento_dir, 22, 4, 7, TINTA)
    tela.retangulo(8 + deslocamento_esq, 23, 2, 5, (96, 145, 175, 255))
    tela.retangulo(14 + deslocamento_dir, 23, 2, 5, (96, 145, 175, 255))
    tela.retangulo(7, 25, 10, 2, (244, 177, 83, 255))

    # Mochila de propulsão e torso.
    tela.retangulo(3, 14, 5, 10, TINTA)
    tela.retangulo(4, 16, 3, 6, (197, 92, 73, 255))
    tela.retangulo(3, 19, 2, 3, (255, 189, 93, 255))
    tela.retangulo(5, 13, 14, 12, TINTA)
    tela.retangulo(7, 14, 10, 9, (56, 113, 146, 255))
    tela.retangulo(8, 15, 8, 7, (58, 198, 190, 255))
    tela.retangulo(9, 16, 4, 4, (116, 232, 214, 255))
    tela.retangulo(14, 17, 2, 4, (241, 181, 84, 255))
    tela.retangulo(4, 15, 3, 8, TINTA)
    tela.retangulo(4, 17 + (passo % 2), 2, 4, (241, 128, 72, 255))
    tela.retangulo(17, 15, 3, 8, TINTA)
    tela.retangulo(18, 17 + ((passo + 1) % 2), 2, 4, (241, 128, 72, 255))
    tela.retangulo(8, 21, 8, 2, (245, 190, 98, 255))

    # Capacete de exploradora, visor luminoso e antena.
    tela.retangulo(17, 1, 2, 3, TINTA)
    tela.retangulo(18, 0, 1, 2, (255, 207, 103, 255))
    tela.retangulo(4, 3, 16, 11, TINTA)
    tela.retangulo(5, 4, 14, 9, (244, 170, 81, 255))
    tela.retangulo(7, 3, 10, 2, (255, 207, 103, 255))
    tela.retangulo(6, 5, 12, 3, (238, 190, 114, 255))
    tela.retangulo(6, 8, 12, 4, (25, 57, 83, 255))
    tela.retangulo(8, 8, 7, 3, (91, 226, 220, 255))
    tela.retangulo(9, 9, 4, 1, (204, 255, 243, 255))
    tela.retangulo(16, 8, 2, 3, (50, 133, 158, 255))
    tela.retangulo(5, 11, 14, 2, (195, 108, 70, 255))
    tela.retangulo(3, 7, 2, 4, (255, 207, 103, 255))
    tela.retangulo(19, 7, 2, 4, (255, 207, 103, 255))
    return tela


def celula_energia() -> Tela:
    tela = Tela(18, 20)
    tela.retangulo(5, 1, 8, 2, TINTA)
    tela.retangulo(3, 3, 12, 14, TINTA)
    tela.retangulo(5, 0, 8, 2, (153, 188, 197, 255))
    tela.retangulo(4, 4, 10, 12, (77, 187, 210, 255))
    tela.retangulo(6, 5, 6, 9, (26, 111, 155, 255))
    tela.retangulo(7, 6, 4, 7, (99, 244, 226, 255))
    tela.retangulo(8, 7, 2, 4, (222, 255, 242, 255))
    tela.retangulo(5, 17, 8, 2, TINTA)
    tela.retangulo(6, 17, 6, 1, (153, 188, 197, 255))
    tela.retangulo(1, 7, 2, 5, (35, 122, 157, 255))
    tela.retangulo(15, 7, 2, 5, (35, 122, 157, 255))
    return tela


def cartao_acesso() -> Tela:
    tela = Tela(20, 18)
    tela.retangulo(2, 3, 16, 12, TINTA)
    tela.retangulo(3, 4, 14, 10, (239, 177, 72, 255))
    tela.retangulo(5, 6, 4, 5, (255, 227, 128, 255))
    tela.retangulo(10, 6, 5, 2, (111, 71, 53, 255))
    tela.retangulo(10, 9, 5, 2, (255, 237, 178, 255))
    tela.retangulo(0, 7, 3, 4, TINTA)
    tela.retangulo(1, 8, 2, 2, (36, 205, 196, 255))
    tela.retangulo(17, 6, 2, 2, (255, 224, 127, 255))
    tela.retangulo(17, 10, 2, 2, (255, 224, 127, 255))
    tela.retangulo(4, 15, 12, 2, TINTA)
    return tela


def carga_ionica() -> Tela:
    tela = Tela(18, 20)
    tela.retangulo(6, 1, 6, 2, TINTA)
    tela.retangulo(4, 3, 10, 14, TINTA)
    tela.retangulo(5, 4, 8, 12, (102, 81, 186, 255))
    tela.retangulo(7, 5, 4, 9, (190, 136, 255, 255))
    tela.retangulo(8, 6, 2, 2, (240, 225, 255, 255))
    tela.retangulo(6, 17, 6, 2, TINTA)
    tela.retangulo(7, 17, 4, 1, (72, 56, 135, 255))
    tela.retangulo(1, 7, 3, 2, (54, 213, 208, 255))
    tela.retangulo(14, 11, 3, 2, (54, 213, 208, 255))
    tela.retangulo(2, 12, 2, 2, (54, 213, 208, 255))
    return tela


def bobina_salto() -> Tela:
    tela = Tela(20, 20)
    tela.poligono([(10, 0), (16, 4), (19, 10), (16, 16), (10, 19), (4, 16), (1, 10), (4, 4)], TINTA)
    tela.poligono([(10, 2), (15, 5), (17, 10), (14, 15), (10, 17), (5, 14), (3, 10), (5, 5)], (121, 97, 220, 255))
    tela.retangulo(8, 5, 4, 10, (34, 45, 92, 255))
    tela.retangulo(5, 8, 10, 4, (34, 45, 92, 255))
    tela.retangulo(8, 7, 4, 6, (103, 244, 220, 255))
    tela.retangulo(9, 8, 2, 4, (233, 255, 227, 255))
    tela.retangulo(0, 9, 3, 2, (253, 183, 96, 255))
    tela.retangulo(17, 9, 3, 2, (253, 183, 96, 255))
    return tela


def sinalizador() -> Tela:
    tela = Tela(20, 20)
    tela.poligono([(10, 0), (13, 7), (20, 10), (13, 13), (10, 20), (7, 13), (0, 10), (7, 7)], TINTA)
    tela.poligono([(10, 2), (12, 8), (18, 10), (12, 12), (10, 18), (8, 12), (2, 10), (8, 8)], (62, 189, 199, 255))
    tela.retangulo(8, 8, 4, 4, (225, 255, 225, 255))
    tela.retangulo(9, 9, 2, 2, (255, 238, 147, 255))
    tela.retangulo(9, 0, 2, 3, (255, 224, 123, 255))
    tela.retangulo(9, 17, 2, 3, (255, 224, 123, 255))
    return tela


def sucata() -> Tela:
    tela = Tela(22, 22)
    tela.poligono([(2, 9), (6, 3), (11, 4), (15, 1), (20, 6), (18, 11), (21, 16), (15, 20), (10, 18), (5, 21), (1, 16)], TINTA)
    tela.poligono([(4, 9), (7, 5), (11, 6), (15, 3), (18, 7), (16, 11), (18, 15), (14, 18), (10, 16), (6, 18), (3, 15)], (141, 72, 79, 255))
    tela.retangulo(7, 7, 6, 3, (196, 116, 100, 255))
    tela.retangulo(12, 12, 4, 3, (74, 52, 72, 255))
    tela.retangulo(4, 12, 3, 2, (242, 122, 93, 255))
    tela.retangulo(15, 8, 3, 2, (244, 153, 100, 255))
    return tela


def escudo() -> Tela:
    tela = Tela(20, 20)
    tela.poligono([(10, 0), (18, 3), (17, 12), (10, 19), (3, 12), (2, 3)], TINTA)
    tela.poligono([(10, 2), (16, 4), (15, 11), (10, 16), (5, 11), (4, 4)], (47, 189, 185, 255))
    tela.poligono([(10, 4), (13, 6), (13, 10), (10, 14), (7, 10), (7, 6)], (154, 250, 224, 255))
    tela.retangulo(9, 6, 2, 6, (236, 255, 232, 255))
    tela.retangulo(6, 8, 8, 2, (236, 255, 232, 255))
    return tela


def escrever_wav(caminho: Path, amostras, taxa_amostragem=22050):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    empacotado = bytearray()
    for valor in amostras:
        valor = max(-1.0, min(1.0, float(valor)))
        empacotado.extend(struct.pack("<h", int(valor * 32767)))
    with wave.open(str(caminho), "wb") as arquivo_wav:
        arquivo_wav.setnchannels(1)
        arquivo_wav.setsampwidth(2)
        arquivo_wav.setframerate(taxa_amostragem)
        arquivo_wav.writeframes(bytes(empacotado))


def envelope_suave(t: float, duracao: float, ataque=0.012, liberacao=0.05) -> float:
    return max(0.0, min(1.0, t / ataque, (duracao - t) / liberacao))


def efeito_coleta():
    taxa, duracao = 22050, 0.22
    amostras = []
    for n in range(int(taxa * duracao)):
        t = n / taxa
        frequencia = 620 + 700 * (t / duracao)
        envelope = envelope_suave(t, duracao, 0.008, 0.07)
        amostras.append(0.30 * envelope * math.sin(2 * math.pi * frequencia * t))
    return amostras


def efeito_dano():
    taxa, duracao = 22050, 0.34
    amostras = []
    for n in range(int(taxa * duracao)):
        t = n / taxa
        frequencia = 210 - 115 * (t / duracao)
        envelope = envelope_suave(t, duracao, 0.006, 0.12)
        onda = math.sin(2 * math.pi * frequencia * t) + 0.22 * math.sin(2 * math.pi * frequencia * 2.01 * t)
        amostras.append(0.31 * envelope * onda)
    return amostras


def efeito_poder():
    taxa, duracao = 22050, 0.46
    notas = [660, 880, 1100]
    amostras = []
    for n in range(int(taxa * duracao)):
        t = n / taxa
        indice_nota_acorde = min(2, int(t / (duracao / 3)))
        tempo_local = t - indice_nota_acorde * (duracao / 3)
        frequencia = notas[indice_nota_acorde]
        envelope = envelope_suave(tempo_local, duracao / 3, 0.006, 0.045)
        amostras.append(0.25 * envelope * math.sin(2 * math.pi * frequencia * t))
    return amostras


def efeito_setor():
    # Dó maior ascendente, três pulsos curtos e um acorde final.
    taxa, duracao = 22050, 0.82
    notas = [523.25, 659.25, 783.99, 1046.5]
    amostras = []
    for n in range(int(taxa * duracao)):
        t = n / taxa
        indice_nota = min(3, int(t / 0.19))
        tempo_local = t - indice_nota * 0.19
        envelope = envelope_suave(tempo_local, 0.30 if indice_nota == 3 else 0.19, 0.01, 0.08)
        onda = math.sin(2 * math.pi * notas[indice_nota] * t)
        if indice_nota == 3:
            onda += 0.35 * math.sin(2 * math.pi * 1318.5 * t)
        amostras.append(0.22 * envelope * onda)
    return amostras


def efeito_vitoria():
    taxa, duracao = 22050, 1.45
    notas = [523.25, 659.25, 783.99, 1046.5, 1318.5]
    amostras = []
    for n in range(int(taxa * duracao)):
        t = n / taxa
        indice_nota = min(4, int(t / 0.24))
        tempo_local = t - indice_nota * 0.24
        envelope = envelope_suave(tempo_local, 0.34, 0.01, 0.12)
        onda = math.sin(2 * math.pi * notas[indice_nota] * t)
        if indice_nota >= 3:
            onda += 0.25 * math.sin(2 * math.pi * notas[indice_nota] * 2 * t)
        amostras.append(0.19 * envelope * onda)
    return amostras


def efeito_derrota():
    taxa, duracao = 22050, 1.15
    notas = [392.0, 329.63, 261.63, 196.0]
    amostras = []
    for n in range(int(taxa * duracao)):
        t = n / taxa
        indice_nota = min(3, int(t / 0.27))
        tempo_local = t - indice_nota * 0.27
        envelope = envelope_suave(tempo_local, 0.34, 0.01, 0.13)
        onda = math.sin(2 * math.pi * notas[indice_nota] * t)
        amostras.append(0.20 * envelope * onda)
    return amostras


def loop_musica(caminho: Path, modo: str):
    """Cria uma trilha curta e original em loop: ambiente no menu, pulso na fase."""
    taxa = 22050
    bpm = 104 if modo == "menu" else 118
    batida = 60.0 / bpm
    compassos = 4
    duracao = batida * 4 * compassos
    # Progressão Ré menor, Si bemol, Fá, Dó; volta suavemente ao início.
    acordes = [
        (50, 53, 57, 60),
        (46, 50, 53, 57),
        (41, 45, 48, 53),
        (48, 52, 55, 60),
    ]
    padroes_arpejo = [(0, 2, 1, 3), (0, 2, 1, 3), (0, 2, 1, 3), (0, 2, 1, 3)]
    amostras = []
    contagem = int(taxa * duracao)
    for n in range(contagem):
        t = n / taxa
        indice_compasso = min(3, int(t / (batida * 4)))
        acorde = acordes[indice_compasso]
        # Pad suave; envelopes muito lentos evitam bordas ásperas.
        colchao = 0.0
        for indice, midi in enumerate(acorde):
            frequencia = 440.0 * (2.0 ** ((midi - 69) / 12.0))
            fase = 2 * math.pi * frequencia * t
            colchao += math.sin(fase + indice * 0.17) * (0.48 if indice == 0 else 0.25)
        colchao *= 0.075
        midi_baixo = acorde[0] - 12
        freq_baixo = 440.0 * (2.0 ** ((midi_baixo - 69) / 12.0))
        baixo = math.sin(2 * math.pi * freq_baixo * t) * (0.085 if modo == "menu" else 0.12)
        lfo = 0.88 + 0.12 * math.sin(2 * math.pi * t / 5.0)
        melodia = 0.0
        percussao = 0.0
        if modo == "game":
            duracao_passo = batida / 2
            passo = int(t / duracao_passo) % 8
            indice_nota_acorde = padroes_arpejo[indice_compasso][passo % 4]
            midi = acorde[indice_nota_acorde] + 12
            frequencia = 440.0 * (2.0 ** ((midi - 69) / 12.0))
            tempo_local = (t % duracao_passo) / duracao_passo
            janela_nota = max(0.0, 1.0 - tempo_local / 0.62)
            melodia = math.sin(2 * math.pi * frequencia * t) * 0.07 * janela_nota
            batida_local = t % batida
            percussao = math.sin(2 * math.pi * 72 * t) * math.exp(-batida_local * 16) * 0.045
            # Shaker discretíssimo nos contratempos.
            oitavo_local = t % duracao_passo
            if passo % 2 == 1 and oitavo_local < 0.025:
                percussao += math.sin(2 * math.pi * 2400 * t) * (0.018 * (1 - oitavo_local / 0.025))
        else:
            # Pequena nota aérea e espaçada para a tela inicial.
            fase_nota = (t % (batida * 2)) / (batida * 2)
            if fase_nota < 0.28:
                midi = acorde[2] + 12
                frequencia = 440.0 * (2.0 ** ((midi - 69) / 12.0))
                melodia = math.sin(2 * math.pi * frequencia * t) * 0.035 * (1 - fase_nota / 0.28)
        valor = (colchao + baixo + melodia + percussao) * lfo
        # Crossfade nos extremos para o loop não estalar.
        comprimento_fade = int(taxa * 0.055)
        if n < comprimento_fade:
            valor *= n / comprimento_fade
        elif n > contagem - comprimento_fade:
            valor *= (contagem - n) / comprimento_fade
        amostras.append(valor)
    escrever_wav(caminho, amostras, taxa)


def principal():
    DIR_IMAGENS.mkdir(parents=True, exist_ok=True)
    DIR_SONS.mkdir(parents=True, exist_ok=True)
    imagens = {
        "player_0.png": sprite_jogador(0),
        "player_1.png": sprite_jogador(1),
        "fuel_cell.png": celula_energia(),
        "keycard.png": cartao_acesso(),
        "ion_charge.png": carga_ionica(),
        "jump_coil.png": bobina_salto(),
        "beacon.png": sinalizador(),
        "scrap.png": sucata(),
        "shield.png": escudo(),
    }
    for nome_arquivo, imagem_pronta in imagens.items():
        imagem_pronta.salvar(DIR_IMAGENS / nome_arquivo)

    efeitos = {
        "pickup.wav": efeito_coleta,
        "damage.wav": efeito_dano,
        "power.wav": efeito_poder,
        "sector_clear.wav": efeito_setor,
        "victory.wav": efeito_vitoria,
        "defeat.wav": efeito_derrota,
    }
    for nome_arquivo, gerar_amostras in efeitos.items():
        escrever_wav(DIR_SONS / nome_arquivo, gerar_amostras())
    loop_musica(DIR_SONS / "menu_theme.wav", "menu")
    loop_musica(DIR_SONS / "game_theme.wav", "game")
    print(f"Sprites: {len(imagens)} | efeitos: {len(efeitos)} | trilhas: 2")
    print(f"Gerados em: {RAIZ / 'assets'}")


if __name__ == "__main__":
    principal()
