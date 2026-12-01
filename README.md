# Fênix Flix — Repositório oficial Team Fênix (Kodi)

[![Kodi](https://img.shields.io/badge/Kodi-19%2B-blue.svg)](https://kodi.tv)
[![License](https://img.shields.io/badge/License-GPL--2.0--or--later-green.svg)](LICENSE)
[![Repo](https://img.shields.io/badge/Reposit%C3%B3rio-Online-brightgreen.svg)](https://fenixflix.github.io/team-fenix/addons.xml)

Repositório Kodi da **Team Fênix** com o addon **Fênix Flix**: TV ao vivo, filmes, séries, animes, novelas e Pluto TV.

> **Versão atual:** `1.0.1`

---

## Instalação (pelo repositório)

1. Baixe o **zip do repositório**:
   [repository.teamfenix-1.0.0.zip](https://github.com/fenixflix/team-fenix/raw/main/docs/repository.teamfenix/repository.teamfenix-1.0.0.zip)
2. No Kodi: **Complementos → Instalar a partir de arquivo zip** → selecione o zip baixado.
3. Vá em **Complementos → Instalar a partir do repositório**.
4. Escolha **Team Fênix Repository → Complementos de vídeo → Fênix Flix** → **Instalar**.
5. Abra pelo menu **Vídeos → Complementos**.

Pronto: a partir daí as atualizações do addon chegam automaticamente pelo repositório.

## Instalação (zip direto do addon)

Se preferir instalar só o addon, baixe
[plugin.video.fenix.flix-1.0.1.zip](https://github.com/fenixflix/team-fenix/releases/download/v1.0.1/plugin.video.fenix.flix-1.0.1.zip)
e use **Complementos → Instalar a partir de arquivo zip**.

## Requisitos

| Requisito | Versão mínima |
|---|---|
| Kodi | 19 (Matrix) ou superior |
| `xbmc.python` | 3.0.0 |
| `script.module.requests` | — |
| `inputstream.adaptive` | — |

## Estrutura do repositório

```
team-fenix/
├── build.ps1                  # gera docs/ (addons.xml + zips) a partir das pastas de addon
├── docs/                      # site publicado no GitHub Pages
│   ├── addons.xml             # indice de addons lido pelo Kodi
│   ├── addons.xml.md5         # checksum do indice
│   ├── plugin.video.fenix.flix/
│   └── repository.teamfenix/
├── plugin.video.fenix.flix/   # codigo-fonte do addon
└── repository.teamfenix/      # addon do repositorio (icon, fanart, addon.xml)
```

O repositório é servido em **https://fenixflix.github.io/team-fenix/** (GitHub Pages, pasta `docs/`).

## Estrutura do addon

```
plugin.video.fenix.flix/
├── addon.xml                  # Manifesto do addon (id, versao, dependencias)
├── default.py                 # Loader do ponto de entrada (plugin)
├── service.py                 # Loader do servico em segundo plano
├── _fenix_core.py             # Runtime de carga (decifra e executa o bytecode)
├── *.fbc                      # Bytecode comprimido e cifrado, por versao de Python
└── resources/
    ├── settings.xml           # Configuracoes do addon
    ├── lib/                   # Modulos internos (VOD, live, proxy, EPG, TMDB...)
    ├── fenix_live/            # Dados do catalogo de TV ao vivo
    ├── images/                # Icones e bandeiras
    ├── language/              # Traducoes (pt_BR, en_gb)
    ├── screenshots/           # Capturas de tela
    └── skins/Default/         # Janelas e midia da skin
```

Cada `.py` do addon e apenas um loader de ~15 linhas; o codigo real esta no
container `.fbc` correspondente, gravado como **bytecode** (nao como fonte),
comprimido com zlib e cifrado com HMAC-SHA256 (encrypt-then-MAC).

O container traz uma variante por versao de Python, escolhida em tempo de
execucao, o que cobre **todas as versoes atuais do Kodi**:

| Kodi | Python |
|---|---|
| 19 Matrix | 3.9 |
| 20 Nexus / 21 Omega | 3.11 |
| 22 Piers | 3.14 |
| 23 (master) | 3.15 |

Essa abordagem substituiu o PyArmor: o Kodi cria um sub-interpretador novo a
cada execucao de addon (`Py_NewInterpreter`), e o runtime nativo do PyArmor 7
so gera bytecode para o Python usado no build (3.8) e o do PyArmor 8/9 falha a
partir do segundo sub-interpretador. O loader atual nao usa runtime nativo.

## Atualizar o repositorio

```powershell
# 1. substitua/edite a pasta do addon e ajuste a versao no addon.xml
# 2. regenere docs/
powershell -ExecutionPolicy Bypass -File .\build.ps1

# 3. publique
git add -A
git commit -m "Atualiza addon para vX.Y.Z"
git push
```

O `build.ps1` empacota cada pasta de addon em `docs/<id>/<id>-<versao>.zip`
(com caminhos usando `/`, exigido pelo Kodi), copia `icon.png`/`fanart.jpg` e
regenera `addons.xml` + `addons.xml.md5`.

## Aviso legal

O autor nao hospeda nem possui nenhum conteudo encontrado neste addon e nao e
responsavel pelo uso do conteudo acessado. Este addon nao e afiliado a Kodi, a
Team Kodi ou a XBMC Foundation. Projeto sem fins lucrativos, disponibilizado
para fins educacionais.

## Creditos

- **Team Fênix** — desenvolvimento e manutencao
- Baseado em projeto de codigo aberto sob licenca **GPL-2.0-or-later**

---

© Team Fênix — Licenciado sob [GPL-2.0-or-later](LICENSE).
