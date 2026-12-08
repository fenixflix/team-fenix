# Fênix Flix — Repositório oficial Team Fênix (Kodi)

[![Kodi](https://img.shields.io/badge/Kodi-19%2B-blue.svg)](https://kodi.tv)
[![License](https://img.shields.io/badge/License-GPL--2.0--or--later-green.svg)](LICENSE)
[![Repo](https://img.shields.io/badge/Reposit%C3%B3rio-Online-brightgreen.svg)](https://fenixflix.github.io/team-fenix/addons.xml)

Repositório Kodi da **Team Fênix** com o addon **Fênix Flix**: TV ao vivo, filmes, séries, animes, novelas e Pluto TV.

> **Versão atual:** `1.0.0`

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
[plugin.video.fenix.flix-1.0.0.zip](https://github.com/fenixflix/team-fenix/releases/download/v1.0.0/plugin.video.fenix.flix-1.0.0.zip)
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
├── plugin.video.fenix.flix/   # build protegido do addon (pronto para publicar)
└── repository.teamfenix/      # addon do repositorio (icon, fanart, addon.xml)
```

O repositório é servido em **https://fenixflix.github.io/team-fenix/** (GitHub Pages, pasta `docs/`).

## Integridade e proteção

O Fênix Flix é distribuído apenas em formato compilado. Cada arquivo do addon é
conferido no carregamento: se qualquer componente for alterado, o addon recusa a
execução e orienta a reinstalação pela fonte oficial.

Por segurança, não publicamos detalhes de implementação interna, esquema de
empacotamento, chaves ou caminhos do código. Builds de teste seguem a mesma
regra.

Encontrou um problema de segurança? Fale com a Team Fênix em privado. Não abra
issue pública com detalhes técnicos, provas de conceito ou trechos de código.

## Atualizar o repositorio

```powershell
# 1. gere o build protegido do addon e substitua a pasta plugin.video.fenix.flix/
#    (nao edite arquivos internos do build: qualquer alteracao invalida a integridade)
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

---

© Team Fênix — Licenciado sob [GPL-2.0-or-later](LICENSE).
