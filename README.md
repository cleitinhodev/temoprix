<p align="center">
  <img src="src/temoprix/resources/temoprix.png" width="120" alt="Ícone do Temoprix">
</p>

<h1 align="center">Temoprix</h1>

<p align="center">
  <b>A calculadora de tempo completa para Windows</b> — de femtossegundos a milênios.<br>
  Durações, conversões, datas, dias úteis, idade, ponto e banco de horas, fusos horários,
  timecode de vídeo, cronômetro e timer, tudo num programa só.
</p>

<p align="center">
  <a href="https://github.com/cleitinhodev/temoprix/releases/latest"><b>⬇ Baixar para Windows</b></a> ·
  <a href="#recursos">Recursos</a> ·
  <a href="#rodar-pelo-código-fonte">Código-fonte</a> ·
  <a href="#english">English</a>
</p>

<p align="center">
  <a href="https://github.com/cleitinhodev/temoprix/actions/workflows/ci.yml"><img src="https://github.com/cleitinhodev/temoprix/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://github.com/cleitinhodev/temoprix/releases/latest"><img src="https://img.shields.io/github/v/release/cleitinhodev/temoprix?label=vers%C3%A3o" alt="Versão"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licen%C3%A7a-GPL--3.0-blue" alt="GPL-3.0"></a>
</p>

![Calculadora de tempo](docs/screenshots/01-calculadora.png)

O **Temoprix** é a reescrita do zero da antiga *Calculadora de Horas*. Ele mantém a cara do
original (tema escuro, botões grandes de **+** e **−**) e agora soma quantos tempos você quiser,
sem limite de horas, com resultado exato e com sinal.

## Download

1. Abra a página de [**Releases**](https://github.com/cleitinhodev/temoprix/releases/latest).
2. Em *Assets*, baixe **`Temoprix-v1.0.0-windows.zip`** (ou o `.exe` direto).
3. Extraia e dê dois cliques em **`Temoprix.exe`**. Não precisa instalar nada.

> Se o Windows SmartScreen mostrar um aviso, clique em **Mais informações → Executar assim mesmo**.
> O aviso aparece porque o programa não tem assinatura digital paga; o código é aberto e o `.exe`
> é gerado automaticamente pelo GitHub Actions a partir deste repositório.

Requisitos: Windows 10 ou 11 (64 bits).

## Recursos

| Ferramenta | O que faz |
|---|---|
| **Calculadora de tempo** | Lista com quantos tempos quiser, cada um com `+` ou `−`. Digite livremente (`1:30`, `1h30m`, `2d 3h`, `500 ms`, `1,5 h`, `2 anos 3 meses`) ou use os campos de anos até nanossegundos. Multiplicar e dividir o total, “quantas vezes cabe”, média, resultado com sinal ou absoluto e o total em 13 unidades. |
| **Conversor de unidades** | 21 unidades: fs, ps, ns, µs, ms, centésimo, décimo, s, min, h, dia, semana, quinzena, mês, bimestre, trimestre, semestre, ano, década, século e milênio. Aritmética exata (frações), sem erro de arredondamento. |
| **Horas decimais** | `7,75 h ⇄ 07:45:00`, centesimal com 2 casas e tabela de minutos para fração de hora (folha de pagamento). |
| **Datas** | Diferença em anos, meses e dias (com horário opcional) e totais em semanas, dias, horas…; somar ou subtrair períodos com meses reais do calendário (31/01 + 1 mês = 28 ou 29/02); dia da semana, dia do ano, semana ISO, bissexto, Páscoa, dia juliano e timestamp Unix. |
| **Dias úteis** | Conta e soma dias úteis com feriados nacionais do Brasil, pontos facultativos (Carnaval, Corpus Christi…), feriados personalizados (estaduais/municipais) e sábado opcional. |
| **Idade** | Idade exata, próximo aniversário, totais em meses, semanas, dias e horas, quando você faz 10.000 dias, signo e idade em outros planetas. |
| **Horários do relógio** | Intervalo entre horários virando a meia-noite (23:00 → 01:00 = 2 h) e horário ± tempo (“23:15 + 3h50 = 03:05 (+1 dia)”), formato 24 h ou AM/PM. |
| **Ponto e jornada** | Até 3 períodos por dia, turno noturno, jornada de segunda a sexta, sábado e domingo, banco de horas, horas extras com adicional, valor a receber e exportação CSV. |
| **Fusos horários** | Banco IANA completo (incluído no programa), horário de verão, avisos de horário inexistente/duplicado e relógio mundial com 30 cidades. |
| **Timecode de vídeo** | `HH:MM:SS:FF` em 23,976 / 24 / 25 / 29,97 drop-frame e non-drop / 30 / 48 / 50 / 59,94 / 60 / 120 fps: somar, subtrair e converter entre quadros, tempo real e outras taxas. |
| **Cronômetro e timer** | Cronômetro com voltas e timer regressivo com alarme e atalhos de pomodoro. |
| **Histórico** | Todo cálculo confirmado fica salvo; copie ou exporte para CSV (abre no Excel). |

E mais: botão **Copiar** em todo resultado, tema **escuro** (clássico) e **claro**, **sempre no
topo**, tamanho do texto ajustável, interface em **português e inglês**, vírgula ou ponto
decimal, configurações salvas automaticamente e janela que se adapta a qualquer tamanho.

### Atalhos de teclado

| Tecla | Ação |
|---|---|
| `Enter` | Calcular / adicionar o tempo à lista |
| `Esc` | Limpar a página |
| `Ctrl+C` | Copiar o resultado principal (quando não há texto selecionado) |
| `Ctrl+1` … `Ctrl+9` | Ir para a ferramenta |
| `Ctrl+H` | Histórico |
| `Ctrl+T` | Sempre no topo |
| `Ctrl+L` | Alternar tema claro/escuro |
| `F1` | Sobre |

### Formatos de entrada aceitos

`1:30` (h:mm) · `1:30:15` · `2:01:30:15` (d:hh:mm:ss) · `00:00:01,5` · `1h30m` · `1h30` ·
`90 min` · `2d 3h` · `1,5 h` · `1.5h` · `1/3 h` · `3 semanas` · `2 anos 3 meses` · `1 século` ·
`500 ms` · `250 µs` (ou `us`) · `10 ns` · `1e-9 s` · `-1:00` · `2h + 30min - 5min` ·
`1 hora e 30 minutos` · `1 hour and 30 minutes`. Número sem unidade = horas.

### Quanto vale um mês ou um ano?

Nas durações e no conversor, **mês = 1/12 do ano** e o ano segue a convenção escolhida em
*Configurações*:

| Convenção | 1 ano | 1 mês |
|---|---|---|
| Gregoriano médio (padrão) | 365,2425 dias | 30,436875 dias |
| Juliano / astronômico | 365,25 dias | 30,4375 dias |
| Ano comum | 365 dias | 30,41666… dias |
| Comercial / bancário | 360 dias | 30 dias |

Na página **Datas** os meses e anos são sempre os do calendário real.

## Capturas de tela

| | |
|---|---|
| ![Conversor](docs/screenshots/02-conversor.png) | ![Datas](docs/screenshots/04-datas.png) |
| ![Dias úteis](docs/screenshots/04d-dias-uteis.png) | ![Idade](docs/screenshots/05-idade.png) |
| ![Ponto e jornada](docs/screenshots/07-ponto.png) | ![Fusos horários](docs/screenshots/08-fusos.png) |
| ![Timecode](docs/screenshots/09-timecode.png) | ![Cronômetro](docs/screenshots/10-cronometro.png) |
| ![Tema claro](docs/screenshots/13-tema-claro.png) | ![English](docs/screenshots/15-english.png) |

## Rodar pelo código-fonte

Precisa do [Python 3.12](https://www.python.org/downloads/) (3.10 ou mais novo funciona).

```bash
git clone https://github.com/cleitinhodev/temoprix.git
cd temoprix
python -m venv .venv
.venv\Scripts\activate          # no Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
python -m temoprix
```

### Testes

```bash
pip install pytest
python -m pytest
```

São mais de 200 testes: a parte de cálculo (`src/temoprix/core`) é testada a fundo e a interface
tem um teste de fumaça que abre todas as telas sem mostrar janela (`QT_QPA_PLATFORM=offscreen`).

### Gerar o .exe

No Windows, rode `packaging\build_windows.bat` (cria um ambiente virtual, instala tudo e gera
`dist\Temoprix.exe`). Ou manualmente:

```bash
pip install -r requirements.txt pyinstaller
pyinstaller packaging/temoprix.spec --noconfirm --clean
```

Ao criar uma tag `v*` (por exemplo `git tag v1.0.1 && git push origin v1.0.1`), o GitHub Actions
roda os testes, gera o `.exe`, testa o executável com `--selftest` e publica a Release
automaticamente.

## Organização do projeto

```
src/temoprix/
├── core/            # lógica pura, sem interface, com aritmética exata (fractions)
│   ├── units.py     # 21 unidades e convenções de ano
│   ├── duration.py  # Duration com sinal
│   ├── parsing.py   # leitura de “1h30m”, “1:30”, “2 anos 3 meses”…
│   ├── formatting.py
│   ├── dates.py     # calendário, feriados, dias úteis, idade
│   ├── clock.py     # horários com meia-noite
│   ├── timesheet.py # ponto, banco de horas e horas extras
│   ├── timezones.py # zoneinfo + tzdata
│   ├── timecode.py  # SMPTE e drop-frame
│   └── history.py
├── ui/              # interface PySide6 (uma página por ferramenta)
└── resources/       # ícone
tests/               # pytest
packaging/           # PyInstaller (.spec, versão do .exe, script de build)
scripts/             # ícone, capturas de tela e checagem de traduções
```

## Licença e créditos

Feito por **CleitinhoDEV** — [www.bugzinho.com](https://www.bugzinho.com/).
Gostou? [Apoie o projeto](https://www.bugzinho.com/donate). ❤

Software livre sob a [GNU General Public License v3.0](LICENSE) ou posterior.

---

## English

**Temoprix** is a complete time calculator for Windows (also runs on Linux/macOS from source),
written in Python with PySide6. It covers durations from femtoseconds to millennia with exact
arithmetic, a 21-unit converter, decimal hours, calendar-correct date differences and additions,
business days (Brazilian holidays plus custom ones), age, clock times across midnight,
timesheets with hour bank and overtime pay, time zones (IANA database bundled), SMPTE video
timecode with drop-frame, a stopwatch and countdown timer, history with CSV export, dark and
light themes, and a Portuguese/English UI (*Settings → Language*).

- **Download:** grab `Temoprix-v1.0.0-windows.zip` from
  [Releases](https://github.com/cleitinhodev/temoprix/releases/latest), unzip and run
  `Temoprix.exe`.
- **From source:** `pip install -r requirements.txt && pip install -e . && python -m temoprix`.
- **Tests:** `python -m pytest`.
- **License:** GPL-3.0-or-later. Made by CleitinhoDEV ([www.bugzinho.com](https://www.bugzinho.com/)).
