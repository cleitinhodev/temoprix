# Changelog

Todas as mudanças importantes do Temoprix ficam registradas aqui.
O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e o projeto usa
[versionamento semântico](https://semver.org/lang/pt-BR/).

## [1.0.0] - 2026-12-02

Primeira versão do **Temoprix**, reescrita do zero da antiga *Calculadora de Horas*.

### Novo
- Interface nova em **PySide6 (Qt)**, com barra lateral, tema escuro (baseado nas cores da
  Calculadora de Horas) e tema claro, ícone próprio, janela redimensionável e pronta para HiDPI.
- **Calculadora de tempo**: lista com quantos tempos quiser, cada um com `+` ou `−`, entrada livre
  (`1:30`, `1h30m`, `2d 3h`, `500 ms`, `1,5 h`…) ou por campos de unidade (anos até
  nanossegundos), multiplicar/dividir o total, razão entre tempos, média, resultado com sinal.
- **Conversor** entre 21 unidades (femtossegundo até milênio) com aritmética exata e 4 convenções
  de ano (gregoriano, juliano, 365 e 360 dias).
- **Horas decimais** ⇄ HH:MM:SS, com tabela de minutos para centesimal.
- **Datas**: diferença em anos/meses/dias (e horas), somar/subtrair períodos com meses reais do
  calendário, informações da data (semana ISO, dia do ano, bissexto, dia juliano, Unix), dias
  úteis com feriados nacionais do Brasil, pontos facultativos e feriados personalizados.
- **Idade**: idade exata, próximo aniversário, totais, signo e idade em outros planetas.
- **Horários do relógio**: intervalo virando a meia-noite e horário ± tempo, formato 12/24 h.
- **Ponto e jornada**: até 3 períodos por dia, turnos noturnos, jornada de sábado/domingo, banco
  de horas, horas extras, valor a receber e exportação CSV.
- **Fusos horários** com banco IANA (`tzdata` incluso), horário de verão e relógio mundial.
- **Timecode de vídeo** (23,976 / 24 / 25 / 29,97 DF e NDF / 30 / 48 / 50 / 59,94 / 60 / 120).
- **Cronômetro** com voltas e **timer** com alarme.
- **Histórico** com exportação CSV, atalhos de teclado (Enter, Esc, Ctrl+C, Ctrl+1…9), botão
  copiar em todo resultado, sempre no topo, configurações salvas, interface em português e inglês.
- Mais de 200 testes automatizados (pytest) e build do `.exe` pelo GitHub Actions.

### Corrigido (em relação à Calculadora de Horas)
- Resultados acima de 100.000 horas não apagam mais o que foi digitado: não há limite.
- A subtração mostra o sinal (antes `1h − 2h` dava o mesmo que `2h − 1h`).
- Resultados sempre com zeros à esquerda (`01:02:03`).
- README, licença GPL-3 e `.gitignore` corretos; o `.exe` fica nas Releases, não no código.
