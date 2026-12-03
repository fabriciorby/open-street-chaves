# open-street-chaves

[Português](#português) · [English](#english)

---

## English

**open-street-chaves** is a faithful, open-source reimplementation in **C17 +
SDL3** of *Street Chaves — O Lutador da Vila* (version 1.5A, 2004), the
Brazilian freeware fighting game by **CyberGamba** based on the TV show
*El Chavo del Ocho*. The original is a Windows / Delphi 5 + DelphiX
executable; this project rebuilds its engine so the game runs on Windows,
macOS, Linux and in the browser, frame-exact where possible.

The game logic was recovered by reverse engineering `Chaves.exe`; the
findings live in [`docs/spec/`](docs/spec/) (tick timing, state machine,
move tables, hit boxes, effects, screens). Those documents are the
contract the port follows.

### You need the original game

This repository contains **no game assets**: no sprites, sounds, music,
stage art or in-game text. Those belong to CyberGamba and must come from
your own copy of **Street Chaves 1.5A** (`StreetChaves_1.5A.rar` /
`Chaves.exe` with the folders `Animacoes`, `Cenarios`, `Efeitos`, `Falas`,
`Lutadores`, `Musicas`, `Rostos`, `Sons`). The port reads them at runtime:

```
open-street-chaves --data /path/to/StreetChaves
```

### Status

Complete arcade flow: attract/title cinematic (the pictures are read from
inside your `Chaves.exe`, like all the game text), demo fight, coins and
start buttons, character select, VS ladder, fights, continue, top-10
records, the 15 endings with their dialogues and the credits. The fight engine has walking, jumping, crouching, the four normals
standing/crouching/jumping, blocking (high/low rules), hit, knockdown and
lie-down states, hit boxes, damage, hit-stop, combos, super meter and
stocks, the command parser for the special moves (quarter circles, charges,
mash) with their frames, hit boxes and projectiles/effects, a CPU opponent
with the original's per-character decision table, round timer and KO/time-
over flow, stage animations, sounds and music. All numeric data is
generated from `docs/spec` by `tools/gen_tables.py`.

Not there yet: menus and screens (title, select, VS, continue, records,
endings), stage animations, exact per-move projectile offsets, the
per-character AI special choices (approximated), text rendering with the
original font, joystick input, and the web build's data loading.

### Quick start (one command)

```
tools/build.sh
```

This clones the original freeware game data from
[open-street-chaves-data](https://github.com/fabriciorby/open-street-chaves-data)
into `game-data/` (gitignored), builds with CMake and runs the game. Options:
`--data /path/to/StreetChaves` uses your own copy instead of cloning,
`--no-run` only builds, and extra arguments go to the game
(`tools/build.sh --fight --p1 3 --p2 5`). The environment variables
`DATA_REPO` (another repository or URL), `DATA_DIR`, `BUILD_DIR` and
`BUILD_TYPE` override the defaults. On Windows run it from Git Bash.

### Building

Requirements: CMake ≥ 3.24, a C17 compiler, Git (SDL3 is fetched and built
automatically; on Linux install the usual SDL build dependencies first —
see `.github/workflows/build.yml` for the list).

```
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
./build/open-street-chaves --data /path/to/StreetChaves
```

Web (Emscripten): `emcmake cmake -S . -B build-web && cmake --build build-web`
produces `open-street-chaves.html`. The browser build still needs the data
folder to be provided (loading from the user's disk is not wired yet).

Pre-built binaries for every platform are produced by GitHub Actions on each
push (see the *Actions* tab → artifacts). The web build asks for your game
folder (or its `.zip`, by picker or drag and drop); the files are read in the
browser only and cached in its IndexedDB storage.
On touch devices a semi-transparent on-screen gamepad (D-pad on the left; Z X C V as a diamond on the right; FICHA inserts a coin and Z starts) appears once the game starts.
On desktop the canvas fills the window at 4:3; a small toolbar under it offers *Tela cheia* (fullscreen) and *Escala* (Ajustar / 2x / 3x / Pixel perfeito, remembered in the browser).

### Regression test (golden screenshots)

`tests/golden.sh` renders ~40 deterministic headless scenarios (fights, effects,
every screen, endings, menus, Spanish) and compares the sha256 of each
screenshot with `tests/golden.txt` (only names and hashes are committed, never
any image). It needs the original game data, so CI cannot run it.

```
tests/golden.sh build/open-street-chaves /path/to/StreetChaves            # check
tests/golden.sh --update build/open-street-chaves /path/to/StreetChaves   # accept new output
```

Screenshots are written to `build/golden-out/` (gitignored) so a failing
scenario can be compared by eye. `--frames N` is deterministic by design: fixed
RNG seed and one tick per frame.

### Web build on GitHub Pages

`.github/workflows/pages.yml` publishes the web build at
<https://chaves.fabriciorby.me>. Because *Street
Chaves* is freeware ("proibido ser comercializado"), the deployment also
fetches the original game folder from the separate repository
[open-street-chaves-data](https://github.com/fabriciorby/open-street-chaves-data)
and places it next to the page as `game.zip`, so the page starts without
asking for anything. That data is not part of this repository. **To stop
distributing it**, delete that repository (or empty it) and re-run the
`pages` workflow: the page then falls back to the folder picker.

### Controls (current)

Arcade keys as in the original: `5` inserts a coin, `1` / `2` start that
player (on the title screen the first button also inserts a coin and
starts). P1: arrows + `Z` `X` `C` `V` (weak punch, weak kick, strong punch,
strong kick). P2: `W` `A` `S` `D` + `F` `G` `H` `J`, or a gamepad (d-pad or
left stick, `X` `A` `Y` `B` for the four attacks; the first pad goes to P2
like the original's joystick, a second pad to P1). `F1` opens the configuration menu and `F2` the key
configuration on the title screen (saved in SDL's preferences folder, never
in your game folder). `P` pauses, `G` pauses with the move list, `-` / `=` change the game speed, `,` / `.` shift the picture, `B` shows hit/hurt boxes, `Esc` quits. `--fight --p1 N --p2 N` jumps straight into a
fight (`--2p` makes P2 human).

As in the original, empty files with these names in the game folder change the game: `Churros.dat`, `Gentalha.dat`, `Energeticos.dat`, `Satanas.dat`, `Fadiga.dat`, `Mentecapto.dat`, `Bruxa.dat` and `SC01.dat` … `SC12.dat`.

### Credits and license

- *Street Chaves* © 2003–2004 **CyberGamba** (freeware, "proibido ser
  comercializado"); Spanish version by Carlos "C32" Varela. All characters
  belong to their respective owners. This project is a fan reimplementation
  and is not affiliated with CyberGamba or Televisa.
- The source code of open-street-chaves is licensed under the
  **GNU GPL v3.0** (see [LICENSE](LICENSE)). The license covers only this
  code and documentation, never the original game's assets or text.
- Text is drawn with the system's *Comic Sans MS* when present (the font
  the original uses; it is never shipped here). Otherwise the bundled
  [Comic Relief](https://github.com/loudifier/Comic-Relief) by Jeff Davis (a
  metric-compatible Comic Sans MS replacement) is
  used, under the SIL Open Font License (`assets/fonts/OFL.txt`).
  Rasterised with Sean Barrett's public-domain `stb_truetype`.

---

## Português

**open-street-chaves** é uma reimplementação fiel e de código aberto, em
**C17 + SDL3**, de *Street Chaves — O Lutador da Vila* (versão 1.5A, 2004),
o jogo de luta freeware brasileiro do **CyberGamba** baseado no seriado
*Chaves*. O original é um executável Windows feito em Delphi 5 + DelphiX;
este projeto reconstrói o motor para que o jogo rode em Windows, macOS,
Linux e no navegador, com fidelidade de frame sempre que possível.

A lógica do jogo foi recuperada por engenharia reversa do `Chaves.exe`; o
resultado está em [`docs/spec/`](docs/spec/) (tempo de tick, máquina de
estados, tabelas de golpes, hit boxes, efeitos, telas). Esses documentos são
o contrato que o port segue.

### Você precisa do jogo original

Este repositório **não contém nenhum asset do jogo**: nem sprites, sons,
músicas, cenários ou textos. Eles pertencem ao CyberGamba e devem vir da
sua própria cópia do **Street Chaves 1.5A** (`StreetChaves_1.5A.rar` /
`Chaves.exe` com as pastas `Animacoes`, `Cenarios`, `Efeitos`, `Falas`,
`Lutadores`, `Musicas`, `Rostos`, `Sons`). O port lê tudo em tempo de
execução:

```
open-street-chaves --data /caminho/para/StreetChaves
```

### Estado atual

Fluxo de arcade completo: abertura/título (as imagens vêm de dentro do seu
`Chaves.exe`, como todos os textos), luta de demonstração, fichas e botões
de start, seleção de personagem, tela VS com a escada de oponentes, lutas,
continue, recordes, os 15 finais com seus diálogos e os créditos. O motor de luta tem andar, pular, agachar, os quatro
golpes normais em pé/agachado/no ar, defesa (regras alta/baixa), estados
de acerto, queda e levantar, hit boxes, dano, hit-stop, combos, barra de
especial e estoques, o leitor de comandos dos especiais (meia-lua, carga,
repetição) com seus quadros, hit boxes, deslocamento, sons e projéteis/efeitos,
lista de golpes na pausa (`G`), CPU com a tabela
de decisões por personagem do original, relógio do round e fluxo de KO e
tempo esgotado, animações dos cenários, sons e música. Todos os dados
numéricos são gerados de `docs/spec` por `tools/gen_tables.py`.

### Início rápido (um comando)

```
tools/build.sh
```

Clona os dados do jogo original (freeware) de
[open-street-chaves-data](https://github.com/fabriciorby/open-street-chaves-data)
para `game-data/` (ignorado pelo git), compila com CMake e roda o jogo. Opções:
`--data /caminho/para/StreetChaves` usa a sua própria cópia em vez de clonar,
`--no-run` só compila, e argumentos extras vão para o jogo
(`tools/build.sh --fight --p1 3 --p2 5`). As variáveis de ambiente `DATA_REPO`
(outro repositório ou URL), `DATA_DIR`, `BUILD_DIR` e `BUILD_TYPE` trocam os
padrões. No Windows rode pelo Git Bash.

### Como compilar

Requisitos: CMake ≥ 3.24, um compilador C17 e Git (o SDL3 é baixado e
compilado automaticamente; no Linux instale antes as dependências usuais do
SDL — a lista está em `.github/workflows/build.yml`).

```
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
./build/open-street-chaves --data /caminho/para/StreetChaves
```

Web (Emscripten): `emcmake cmake -S . -B build-web && cmake --build build-web`
gera `open-street-chaves.html`. A versão para navegador ainda precisa receber
a pasta de dados (o carregamento a partir do disco do usuário ainda não está
ligado).

Binários prontos para todas as plataformas são gerados pelo GitHub Actions a
cada push (aba *Actions* → artifacts).

### Teste de regressão (screenshots de referência)

`tests/golden.sh` renderiza ~40 cenários determinísticos sem janela (lutas,
efeitos, todas as telas, finais, menus, espanhol) e compara o sha256 de cada
screenshot com `tests/golden.txt` (só nomes e hashes vão para o repositório,
nunca imagens). Precisa dos dados do jogo original, então o CI não consegue
executá-lo.

```
tests/golden.sh build/open-street-chaves /caminho/para/StreetChaves            # verificar
tests/golden.sh --update build/open-street-chaves /caminho/para/StreetChaves   # aceitar a nova saída
```

As imagens ficam em `build/golden-out/` (ignorado pelo git) para comparar a
olho um cenário que falhou. `--frames N` é determinístico de propósito:
semente aleatória fixa e um tick por frame.

### Controles (por enquanto)

Teclas de arcade como no original: `5` insere ficha, `1` / `2` dão start
naquele jogador (na tela de título o primeiro botão também insere a ficha e
dá start). P1: setas + `Z` `X` `C` `V` (soco fraco, chute fraco, soco forte,
chute forte). P2: `W` `A` `S` `D` + `F` `G` `H` `J`, ou um controle (direcional
ou analógico esquerdo, `X` `A` `Y` `B` para os quatro golpes; o primeiro
controle vai para o P2 como o joystick do original, um segundo para o P1).
`F1` abre o menu de configuração e `F2` a configuração de teclas na tela de
título (salvas na pasta de preferências do SDL, nunca na pasta do jogo).
`P` pausa, `G` pausa e mostra a lista de golpes, `-` / `=` mudam a velocidade do
jogo, `,` / `.` deslocam a imagem, `B` mostra as hit boxes, `Esc` sai. `--fight --p1 N --p2 N` vai
direto para uma luta (`--2p` deixa o P2 humano).

Como no original, arquivos vazios com estes nomes na pasta do jogo mudam o jogo: `Churros.dat`, `Gentalha.dat`, `Energeticos.dat`, `Satanas.dat`, `Fadiga.dat`, `Mentecapto.dat`, `Bruxa.dat` e `SC01.dat` … `SC12.dat`.

### Créditos e licença

- *Street Chaves* © 2003–2004 **CyberGamba** (freeware, proibido ser
  comercializado); versão em espanhol de Carlos "C32" Varela. Os personagens
  pertencem aos seus respectivos donos. Este projeto é uma reimplementação
  feita por fãs, sem ligação com o CyberGamba ou com a Televisa.
- O código-fonte do open-street-chaves é licenciado sob a **GNU GPL v3.0**
  (veja [LICENSE](LICENSE)). A licença cobre só este código e documentação,
  nunca os assets ou textos do jogo original.
