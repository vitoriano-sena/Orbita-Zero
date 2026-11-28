# Órbita Zero: Protocolo Íris

Jogo original 2D arcade em pixel art, feito em Python + pygame-ce para a A3 da UC **Usabilidade, desenvolvimento web, mobile e jogos**. A campanha tem três setores: recolha os componentes certos que caem, desvie dos destroços e ajude Lira a escapar da estação Íris-9.

> **Antes de entregar:** substitua todos os campos `[PREENCHER]` pelos dados reais do grupo, confirme prazo/apresentação com o professor e faça um teste de instalação em outro computador.

## 1. Identificação

- **Jogo:** Órbita Zero: Protocolo Íris
- **Grupo:** [PREENCHER — nome do grupo]
- **Disciplina:** Usabilidade, desenvolvimento web, mobile e jogos
- **Professor:** Elzo Brito dos Santos Filho
- **Integrantes (nome completo e RA):**
  1. [PREENCHER — nome completo — RA]
  2. [PREENCHER — nome completo — RA]
  3. [PREENCHER — nome completo — RA]
  4. [PREENCHER — nome completo — RA]
  5. [PREENCHER — nome completo — RA]
  6. [PREENCHER — nome completo — RA]
- **Prazo de entrega:** [PREENCHER]
- **Data e duração da apresentação:** [PREENCHER]

## 2. Descrição e premissa

Lira, mecânica de bordo, fica presa na estação Íris-9 depois de uma falha no reator. O protocolo autônomo NEXO lacra as saídas enquanto destroços caem pelos corredores. Em três setores, o jogador recolhe células, cartões e componentes de navegação, evitando sucata perigosa. Cada setor acrescenta objetivos e aumenta a velocidade e a frequência dos objetos. Ao reunir as peças e sobreviver, Lira consegue lançar a cápsula de fuga.

## 3. Como rodar

### Pré-requisitos

- Python **3.10 ou superior**
- Dependência `pygame-ce`, instalada pelo `requirements.txt`
- Windows, macOS ou Linux com ambiente gráfico e, para ouvir o jogo, dispositivo de áudio

Os sprites e arquivos de áudio já estão incluídos; não é necessário gerar assets para jogar.

### Instalação e execução

Abra um terminal na pasta do projeto e execute:

```bash
python -m venv .venv
```

Ative o ambiente virtual:

```bash
# Windows PowerShell
.\.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

Instale a dependência e inicie:

```bash
python -m pip install -r requirements.txt
python main.py
```

No Windows, se o comando `python` não estiver configurado, tente `py main.py`. Para testar em uma instalação limpa, repita a criação do ambiente virtual em outro computador.

### Verificações opcionais

```bash
python main.py --smoke-test  # verifica menu, introdução, partida, pausa e reinício
python main.py --capture     # regenera as capturas usadas neste README
python tools/generate_assets.py  # regenera sprites e sons próprios (biblioteca padrão do Python)
```

O recorde é salvo localmente em `save_data/recorde.json` quando o jogo consegue gravar nessa pasta.

## 4. Controles

| Tecla | Ação |
|---|---|
| Setas esquerda/direita ou **A / D** | Mover Lira horizontalmente |
| **P** ou **ESC** durante a partida | Pausar; use P, ESC ou ENTER para retomar |
| **M** | Alternar entre som ligado e silenciado |
| **R** durante a partida, pausa ou tela final | Reiniciar a campanha desde o começo |
| **ENTER** ou **ESPAÇO** no menu | Abrir a introdução |
| **ENTER** ou **ESPAÇO** na introdução | Começar o primeiro setor |
| **ENTER** ou **ESPAÇO** entre setores | Continuar para o próximo setor |
| **ENTER** ou **ESPAÇO** no final | Voltar ao menu |
| **BACKSPACE** na pausa | Voltar ao menu |
| **ESC** na introdução ou entre setores | Voltar ao menu |

Os comandos principais também aparecem nas telas do jogo.

## 5. Regras

- A campanha tem **três setores**, cada um com dois contadores de objetivos apresentados no HUD. A fase termina quando os dois objetivos forem concluídos.
- **Setor 1 — Anel de Reatores:** recolha 6 células de combustível e 2 cartões de acesso.
- **Setor 2 — Porão de Carga:** recolha 7 células de combustível e 4 cargas iônicas.
- **Setor 3 — Ponte de Navegação:** recolha 8 bobinas de salto e 4 sinalizadores.
- **Destroços** são perigos: cada colisão tira uma vida. Há três vidas; após um impacto, Lira fica brevemente invulnerável para evitar dano repetido no mesmo instante.
- Um **escudo de campo** aparece durante a fase e absorve um impacto. Ele é perdido quando bloqueia o destroço.
- Deixar um item de objetivo cair não causa dano; é preciso capturar itens suficientes antes que o cronômetro do setor chegue a zero.
- A derrota ocorre ao perder as três vidas ou ao acabar o tempo. A vitória ocorre ao concluir o terceiro setor.
- Cada coleta concede pontos. Concluir um setor também concede bônus pelo tempo e pelas vidas restantes. O recorde é mantido entre partidas.
- A dificuldade aumenta por setor: objetos caem mais rápido, aparecem em intervalos menores e os destroços ficam mais frequentes.

## 6. Divisão de tarefas

**Preencher com as contribuições reais de cada integrante; não entregar esta tabela com placeholders.** Tarefas sugeridas para registrar a divisão de trabalho:

| Integrante (nome completo e RA) | Contribuição realizada |
|---|---|
| [PREENCHER — Integrante 1] | [Ex.: regras, progressão e balanceamento] |
| [PREENCHER — Integrante 2] | [Ex.: loop principal, estados e controles] |
| [PREENCHER — Integrante 3] | [Ex.: sprites, paleta e feedback visual] |
| [PREENCHER — Integrante 4] | [Ex.: efeitos, música e teste de áudio] |
| [PREENCHER — Integrante 5] | [Ex.: documentação, testes e empacotamento] |
| [PREENCHER — Integrante 6] | [Ex.: roteiro, apresentação e revisão de código] |

A divisão acima é apenas um modelo; atualize-a conforme o trabalho efetivamente feito. Todas as pessoas do grupo devem conseguir explicar a lógica do jogo.

## 7. Créditos de imagens e sons

Não foram incorporados sprites, trilhas ou efeitos de terceiros.

| Arquivos | Origem / autoria | Link e licença |
|---|---|---|
| `assets/img/*.png` | Sprites pixel-art desenhados proceduralmente para este projeto pelo script `tools/generate_assets.py`; sem imagem externa | Não se aplica — criação própria com apoio de IA declarado na seção 9 |
| `assets/audio/*.wav` | Efeitos sintetizados e trilhas geradas proceduralmente pelo mesmo script; sem gravações ou música externa | Não se aplica — criação própria com apoio de IA declarado na seção 9 |
| Textos e elementos de interface | Criados para a história original de Íris-9 | Não se aplica — criação própria com apoio de IA declarado na seção 9 |
| Fonte de interface | Fonte padrão carregada por `pygame.font.Font(None, tamanho)`; não há arquivo de fonte incluído | Fornecida pelo ambiente/biblioteca Pygame; nenhum arquivo de fonte de terceiro foi baixado para o projeto |

As referências do PDF da proposta (POU, RollerCoin, Star Wars e Assassin's Creed) foram tratadas somente como inspiração geral de gênero/estética; o jogo não usa personagens, nomes, sprites, música ou outros assets desses produtos.

## 8. Tecnologia

- **Linguagem:** Python 3.10+
- **Biblioteca:** pygame-ce (API importada como `pygame`)
- **Justificativa:** pygame-ce é a tecnologia sugerida no enunciado e permite aplicar o laço principal, entrada, atualização, desenho, colisões, áudio e estados vistos nas aulas.
- **Estrutura:** `main.py` contém a lógica do jogo; `assets/img/` e `assets/audio/` separam os recursos; `tools/` contém o gerador reprodutível desses recursos.

## 9. Uso de IA

**Declaração de uso:** foi utilizado o **assistente de IA da Arena.ai (Agent Mode)** para apoiar a concepção do jogo, elaborar uma primeira versão da lógica e da estrutura do código, gerar o script dos sprites/sons procedurais e redigir a documentação. Arquivos com conteúdo elaborado com apoio de IA: `main.py`, `tools/generate_assets.py`, `assets/img/*`, `assets/audio/*`, `README.md` e `docs/ANALISE_PROPOSTA.md`. O grupo deve revisar, testar, adaptar e saber explicar esses arquivos antes da apresentação; registre aqui eventuais alterações e revisões feitas pelo grupo: **[PREENCHER]**.

## 10. Capturas de tela

As imagens abaixo são capturas geradas a partir das próprias rotinas de desenho do jogo (`python main.py --capture`).

### Menu e premissa

![Menu de Órbita Zero](docs/screenshots/01_menu.png)

### Partida, HUD e itens

![Partida de Órbita Zero](docs/screenshots/02_partida.png)

### Tela de vitória

![Final de Órbita Zero](docs/screenshots/03_final.png)

## Como o projeto responde à rubrica

- **Gráfico:** pixel art original, paleta por setor, HUD de objetivos, animação de dois quadros, partículas, piscar ao receber dano e feedback de coleta/impacto.
- **Jogabilidade:** menu, introdução, três setores, contadores e cronômetro, vitória/derrota, vidas, progressão de dificuldade, pausa, reinício e recorde local.
- **Som:** trilhas distintas para menu/partida, efeitos de coleta, dano, escudo, mudança de setor, vitória e derrota; tecla M silencia ou reativa.
- **Documentação:** instalação, controles, regras, tarefas (a completar pelo grupo), créditos, tecnologia, declaração de IA e três capturas.
- **História:** premissa no menu e na introdução, conflito com NEXO, progressão narrativa entre setores e desfechos de vitória/derrota dentro do jogo.

## Verificação feita e pendências

No ambiente de construção, foram executados `python -m py_compile main.py tools/generate_assets.py`, `python main.py --smoke-test` e `python main.py --capture`. **Ainda é necessário** instalar e testar em outro computador, preencher os dados reais do grupo e ensaiar a explicação do código e o jogo ao vivo.
