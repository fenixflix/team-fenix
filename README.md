# Fênix Flix — Addon para Kodi

[![Kodi](https://img.shields.io/badge/Kodi-19%2B-blue.svg)](https://kodi.tv)
[![Python](https://img.shields.io/badge/Python-3.x-yellow.svg)](https://www.python.org)
[![License](https://img.shields.io/badge/License-GPL--2.0--or--later-green.svg)](LICENSE)

Addon de vídeo para **Kodi** da **Team Fênix**: TV ao vivo, filmes, séries, animes, novelas e Pluto TV.

> **Versão atual:** `1.0.0`

---

## Requisitos

| Requisito | Versão mínima |
|---|---|
| Kodi | 19 (Matrix) ou superior |
| `xbmc.python` | 3.0.0 |
| `script.module.requests` | — |
| `inputstream.adaptive` | — |

## Instalação

1. Baixe o repositório (ou o arquivo `.zip` da release).
2. No Kodi: **Complementos → Instalar a partir de arquivo zip**.
3. Selecione o `.zip` contendo a pasta `plugin.video.fenix.flix/`.
4. Aguarde o aviso de instalação e abra o addon pelo menu **Vídeos → Complementos**.

## Estrutura

```
plugin.video.fenix.flix/
├── addon.xml                  # Manifesto do addon (id, versão, dependências)
├── default.py                 # Ponto de entrada (plugin)
├── service.py                 # Serviço em segundo plano
├── default.enc / service.enc  # Módulos compilados/ofuscados (PyArmor)
├── pytransform/               # Runtime do PyArmor
└── resources/
    ├── settings.xml           # Configurações do addon
    ├── lib/                   # Módulos internos (VOD, live, proxy, EPG, TMDB...)
    ├── fenix_live/            # Dados do catálogo de TV ao vivo
    ├── images/                # Ícones e bandeiras
    ├── language/              # Traduções (pt_BR, en_gb)
    ├── screenshots/           # Capturas de tela
    └── skins/Default/         # Janelas e mídia da skin
```

Os arquivos `.enc` são os módulos protegidos com [PyArmor](https://pyarmor.readthedocs.io/); o código-fonte correspondente não é distribuído neste repositório.

## Configuração

As opções ficam em **Complementos → Fênix Flix → Configurar** (`resources/settings.xml`), incluindo fontes de catálogo, proxy, legendas e preferências de reprodução.

## Desenvolvimento

```bash
# clonar
git clone https://github.com/fenixflix/team-fenix.git

# empacotar para instalação no Kodi (PowerShell)
Compress-Archive -Path plugin.video.fenix.flix -DestinationPath plugin.video.fenix.flix-1.0.0.zip -Force
```

## Aviso legal

O autor não hospeda nem possui nenhum conteúdo encontrado neste addon e não é responsável pelo uso do conteúdo acessado. Este addon não é afiliado à Kodi, à Team Kodi ou à XBMC Foundation. Projeto sem fins lucrativos, disponibilizado para fins educacionais.

## Créditos

- **Team Fênix** — desenvolvimento e manutenção
- Baseado em projeto de código aberto sob licença **GPL-2.0-or-later**

---

© Team Fênix — Licenciado sob [GPL-2.0-or-later](LICENSE).
