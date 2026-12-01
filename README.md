# Órbita Zero: Protocolo Íris

Jogo arcade 2D em *pixel art*, original, desenvolvido em **Python** com **pygame-ce**. Você controla Lira, mecânica de bordo presa na estação espacial Íris-9, e precisa **capturar componentes** que caem pelos corredores e **desviar dos destroços** para escapar em três setores de dificuldade crescente.

> Projeto da Atividade A3 da disciplina *Usabilidade, desenvolvimento web, mobile e jogos* — Engenharia de Software, Universidade São Judas Tadeu.

## Sumário

- [Documentação](#documentação)
- [História](#história)
- [Capturas de tela](#capturas-de-tela)
- [Como executar](#como-executar)
- [Como jogar](#como-jogar)
- [Setores e dificuldade](#setores-e-dificuldade)
- [Telas do jogo](#telas-do-jogo)
- [Assets](#assets)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Tecnologias](#tecnologias)
- [Testes](#testes)
- [Uso de IA](#declaração-de-uso-de-ia)
- [Grupo](#grupo)

## Documentação
 
📄 **[Documentação completa do projeto (PDF)](docs/Documentacao_Orbita_Zero.pdf)** — premissa, telas, regras, estrutura, explicação do código e roteiro de testes.

## História

Após uma falha no reator, Lira fica presa na estação Íris-9. O protocolo autônomo **NEXO** lacra as saídas e sela a cápsula de fuga enquanto destroços caem pelos corredores. Em três setores sucessivos, ela precisa reunir células de combustível, cartões de acesso, cargas iônicas, bobinas de salto e sinalizadores para religar a cápsula e escapar.

A narrativa aparece dentro do próprio jogo: no menu, na introdução, nas transições entre setores e nas telas finais de vitória (*Fuga confirmada*) e derrota (*Sinal perdido*).

## Capturas de tela

As imagens são geradas pelas próprias rotinas de desenho do jogo (veja [Testes](#testes)) e salvas em `docs/screenshots/`.

| Menu | Partida | Vitória |
|:---:|:---:|:---:|
| ![Menu](docs/screenshots/01_menu.png) | ![Partida](docs/screenshots/02_partida.png) | ![Final](docs/screenshots/03_final.png) |

## Como executar

### Pré-requisitos

- Python 3 instalado;
- sistema com ambiente gráfico compatível com a pygame-ce;
- dispositivo de áudio (opcional: sem ele o jogo avisa no terminal e continua sem som).

Os sprites e sons já estão em `assets/`; não é preciso regenerá-los para jogar.

### Instalação e execução

```bash
# clonar o repositório
git clone https://github.com/vitoriano-sena/Orbita-Zero.git
cd Orbita-Zero

# criar e ativar o ambiente virtual
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
# macOS / Linux
source .venv/bin/activate

# instalar a dependência e jogar
python -m pip install -r requirements.txt
python main.py
```

O jogo abre em **tela cheia**. Use `F11` ou `ALT + ENTER` para alternar para uma janela redimensionável de 960 × 640 px; a proporção 3:2 é mantida com barras pretas quando necessário.

### Comandos opcionais

| Comando | O que faz |
|---|---|
| `python main.py --smoke-test` | Verifica as transições principais de estado, sem abrir janela |
| `python main.py --capture` | Gera capturas de menu, partida e vitória em `docs/screenshots/` |
| `python tools/generate_assets.py` | Regenera todos os sprites e arquivos de áudio |

## Como jogar

### Controles

| Tecla | Ação |
|---|---|
| `←` `→` ou `A` `D` | Mover Lira (430 px/s) |
| `P` ou `ESC` (na partida) | Pausar. `P`, `ESC`, `ENTER` ou `ESPAÇO` retomam |
| `M` (qualquer tela) | Ligar / silenciar o som |
| `R` (partida, pausa, vitória ou derrota) | Reiniciar a campanha |
| `ENTER` ou `ESPAÇO` | Confirmar / avançar nas telas de menu, introdução, transição e finais |
| `BACKSPACE` (pausa) | Voltar ao menu |
| `ESC` (introdução ou transição) | Voltar ao menu |
| `ESC` ou `Q` (menu) | Encerrar o jogo |
| `F11` ou `ALT + ENTER` | Tela cheia / janela |

No menu, também é possível clicar em **"Q · sair do jogo"** com o mouse.

### Regras

- A campanha tem **3 setores**, cada um com **dois objetivos** exibidos no HUD. O setor termina quando ambos são cumpridos.
- Cada setor tem seu **cronômetro**: se chegar a zero antes dos objetivos, a campanha termina em derrota.
- **Destroços** tiram **1 vida** (você tem 3). Após o impacto, Lira fica invulnerável por 1,2 s.
- Deixar um item de objetivo cair no chão **não** causa dano.
- Um **escudo de campo** pode aparecer (primeira vez entre 7 e 10 s; depois a cada 15–20 s, se não houver escudo ativo). Ele absorve **um impacto** e concede 0,75 s de invulnerabilidade.
- **Pontuação:** cada coleta rende pontos (tabela abaixo). Ao concluir um setor, há bônus de **8 pontos por segundo restante + 75 por vida restante**.
- Pontuação e vidas passam de um setor para o outro; tempo, contadores e escudo são reiniciados.
- O **recorde** é salvo localmente (`save_data/recorde.json`) e exibido no menu, na transição e na tela final.

## Setores e dificuldade

| Setor | Objetivo 1 | Objetivo 2 | Tempo | Intervalo entre itens | Velocidade de queda | Chance de destroço |
|---|---|---|:---:|:---:|:---:|:---:|
| 1 — Anel de Reatores | 6 células (100 pts) | 2 cartões de acesso (160 pts) | 70 s | 0,72 s | 160–235 px/s | 28% |
| 2 — Porão de Carga | 9 células (110 pts) | 6 cargas iônicas (170 pts) | 75 s | 0,58 s | 195–285 px/s | 50% |
| 3 — Ponte de Navegação | 11 bobinas de salto (190 pts) | 6 sinalizadores (230 pts) | 80 s | 0,46 s | 245–365 px/s | 63% |

Cada setor usa uma paleta própria (turquesa, violeta e laranja) para sinalizar o avanço.

**Desfechos:** a vitória ocorre ao concluir o setor 3. A derrota ocorre ao perder as três vidas ou ao esgotar o tempo de qualquer setor.

## Telas do jogo

O jogo é controlado por sete estados (`self.estado`, classe `Jogo`):

| Estado | Tela | Ações principais |
|---|---|---|
| `menu` | Título, premissa, controles e recorde | `ENTER`/`ESPAÇO` inicia; `ESC`/`Q` sai |
| `intro` | Transmissão de emergência | `ENTER`/`ESPAÇO` começa o setor 1; `ESC` volta ao menu |
| `play` | Partida (HUD, itens, cronômetro) | Setas/`A` `D` movem; `P`/`ESC` pausam; `R` reinicia |
| `pause` | Sobreposição de pausa | `P`/`ESC`/`ENTER`/`ESPAÇO` retomam; `BACKSPACE` menu; `R` reinicia |
| `between` | Transição entre setores | `ENTER`/`ESPAÇO` avançam; `ESC` volta ao menu |
| `win` | "Fuga confirmada" | `ENTER`/`ESPAÇO` menu; `R` reinicia |
| `lose` | "Sinal perdido" | `ENTER`/`ESPAÇO` menu; `R` reinicia |

O HUD mostra setor, contadores e barras dos dois objetivos, vidas (três corações), escudo ou estado do áudio, pontuação (seis dígitos) e tempo restante (`mm:ss`).

## Assets

Todos os recursos gráficos e sonoros são **originais do projeto**, gerados proceduralmente por `tools/generate_assets.py`. Nenhum sprite, trilha ou efeito de terceiros foi incorporado.

- **Sprites** (`assets/img/`, PNG): `player_0`, `player_1`, `fuel_cell`, `keycard`, `ion_charge`, `jump_coil`, `beacon`, `scrap`, `shield`.
- **Áudio** (`assets/audio/`, WAV mono, 16 bits, 22.050 Hz): trilhas `menu_theme` e `game_theme` (em *loop*, volume 25%) e efeitos `pickup`, `damage`, `power`, `sector_clear`, `victory` e `defeat`.

O desenho é refeito diretamente na resolução da janela (sem ampliar imagem pronta), o que mantém a nitidez em qualquer tela.

## Estrutura do projeto

```
Orbita-Zero/
├── .gitattributes
├── .gitignore               # ignora ambientes virtuais, save_data/ e *.zip
├── README.md
├── main.py                  # lógica completa do jogo
├── requirements.txt         # pygame-ce>=2.5.2,<3.0
├── assets/
│   ├── img/                 # 9 sprites PNG (personagem, itens, perigo)
│   └── audio/               # 8 arquivos WAV (2 trilhas e 6 efeitos)
├── tools/
│   └── generate_assets.py   # gerador procedural de sprites e sons
├── save_data/               # criada em execução: recorde.json
└── docs/
    └── screenshots/         # criada por --capture
```

`save_data/` e `docs/screenshots/` são criadas automaticamente, não fazem parte do repositório.

### Organização do `main.py`

| Elemento | Responsabilidade |
|---|---|
| Constantes, `SETORES`, `META_ITENS`, `PALETAS` | Dimensões (960 × 640, 60 FPS), cores, setores, itens e paletas |
| `ItemCaindo`, `Particula`, `TextoFlutuante` | Classes de dados: itens em queda, partículas e textos de feedback |
| `GerenciadorAudio` | Músicas, efeitos, volumes, tecla `M`; o jogo segue sem som se o áudio falhar |
| `Grafico` | Desenho em coordenadas lógicas convertidas para a resolução real da janela |
| `Jogo` | Estados, eventos, atualização, regras, telas e laço principal (`executar`) |
| `capturar_telas`, `teste_rapido`, `principal` | `--capture`, `--smoke-test` e ponto de entrada |

O laço principal segue o padrão **entrada → atualização → desenho**, a 60 quadros por segundo, com o intervalo entre quadros limitado a 0,05 s.

## Tecnologias

- **Python 3**
- **pygame-ce** `>=2.5.2,<3.0` — janela, entrada, desenho, colisões por retângulos, áudio e relógio
- **Biblioteca padrão:** `argparse`, `json`, `os`, `random`, `sys`, `dataclasses`, `pathlib` (jogo); `math`, `struct`, `wave`, `zlib`, `pathlib` (gerador de assets)
- **Persistência:** recorde em JSON local
- **Fonte:** padrão do Pygame (`pygame.font.Font(None, tamanho)`), sem arquivo externo

Não há dependência de internet nem de bibliotecas de terceiros além da pygame-ce.

## Testes

**Automatizados** (sem janela e sem dispositivo de áudio):

```bash
python main.py --smoke-test
```

Percorre menu → introdução → partida → pausa → retomada → reinício e imprime `Smoke test OK: menu, introdução, partida, pausa e reinício.`

**Manuais** — roteiro resumido:

| Ação | Resultado esperado |
|---|---|
| Executar `python main.py` | Abre em tela cheia, no menu, com trilha e recorde |
| `ENTER` no menu e na introdução | Inicia o setor 1 com 70 s e três vidas |
| Capturar item de objetivo | Contador e pontuação sobem, aparece "+pontos" e toca o som de coleta |
| Colidir com destroço sem escudo | Perde 1 vida, tela treme, Lira pisca por 1,2 s |
| Pegar o escudo e colidir | "IMPACTO BLOQUEADO"; nenhuma vida perdida |
| `P`/`ESC` na partida | Pausa; ao retomar continua do mesmo ponto |
| Concluir o setor 1 | "SETOR CONCLUÍDO" com bônus; `ENTER` inicia o setor 2 |
| Tempo zerado / 3 vidas perdidas | "SINAL PERDIDO" com o texto do motivo |
| Concluir os 3 setores | "FUGA CONFIRMADA" |
| `R` / `M` / `F11` | Reinicia a campanha / alterna o som / alterna tela cheia |
| Superar o recorde e reabrir o jogo | Novo recorde exibido no menu |

## Declaração de uso de IA

Foi utilizado o assistente de inteligência artificial Claude como apoio à concepção do projeto, à estrutura inicial do código, ao script de geração de recursos gráficos e sonoros. O conteúdo produzido com esse auxílio foi revisado e validado pelos integrantes do grupo, que permanecem responsáveis pelo resultado final. Nenhum recurso de terceiros foi incorporado aos assets.

## Grupo

**Universidade São Judas Tadeu** — Engenharia de Software
**Disciplina:** Usabilidade, desenvolvimento web, mobile e jogos
**Professores orientadores:** Elzo Brito dos Santos Filho e Fabio Tadeu Doro

| Integrante | RA | Contribuição |
|---|---|---|
| Fernanda Victoria Andrade Sena | 826172521 | Desenvolvimento e ajustes no código; documentação técnica |
| Maria Eduarda Vitoriano Sena | 82326262 | Desenvolvimento e ajustes no código; documentação técnica |
| Pedro Henrique Lingeardi | 82526677 | Desenvolvimento e ajustes no código; README |

## Referências

- ÓRBITA ZERO: Protocolo Íris. Código-fonte do jogo. 2026. <https://github.com/vitoriano-sena/Orbita-Zero>
- PYGAME COMMUNITY EDITION. *pygame-ce*. <https://github.com/pygame-community/pygame-ce>