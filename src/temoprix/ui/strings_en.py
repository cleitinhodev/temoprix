"""English translations (Portuguese source string -> English)."""

EN: dict[str, str] = {
    # about / window
    "Sobre o Temoprix": "About Temoprix",
    "Versão": "Version",
    "A calculadora de tempo completa": "The complete time calculator",
    "Feito com carinho por": "Made with love by",
    "Gostou? Apoie o projeto:": "Like it? Support the project:",
    "Código-fonte": "Source code",
    "Software livre sob a licença GNU GPL versão 3 ou posterior. Sem qualquer garantia.":
        "Free software under the GNU GPL version 3 or later. No warranty.",
    "Sucessor da Calculadora de Horas.": "Successor of Calculadora de Horas.",
    "Divisão por zero.": "Division by zero.",
    "Data fora do intervalo suportado (anos 1 a 9999).":
        "Date out of the supported range (years 1 to 9999).",
    "Erro: {d}": "Error: {d}",
    "Dica: Enter calcula, Esc limpa, Ctrl+C copia o resultado.":
        "Tip: Enter calculates, Esc clears, Ctrl+C copies the result.",
    "Sempre no topo": "Always on top",
    "Tema claro/escuro": "Light/dark theme",
    "Sobre": "About",
    "calculadora de tempo": "time calculator",
    "Sempre no topo: ligado": "Always on top: on",
    "Sempre no topo: desligado": "Always on top: off",
    # age
    "Idade": "Age",
    "Calcula a idade exata, quanto falta para o próximo aniversário e curiosidades.":
        "Exact age, days until the next birthday and fun facts.",
    "dia": "day", "dias": "days", "ano": "year", "anos": "years", "mês": "month",
    "meses": "months", "semana": "week", "semanas": "weeks", "e": "and",
    "dia útil": "business day", "dias útil": "business days", "dias úteis": "business days",
    "Informação": "Information",
    "Valor": "Value",
    "Nasceu numa": "Born on a",
    "Total de meses": "Total months",
    "Total de semanas": "Total weeks",
    "Total de dias": "Total days",
    "Total de horas (aprox.)": "Total hours (approx.)",
    "Total de minutos (aprox.)": "Total minutes (approx.)",
    "Total de segundos (aprox.)": "Total seconds (approx.)",
    "Próximo aniversário": "Next birthday",
    "Dias até o próximo aniversário": "Days until next birthday",
    "Faz 10.000 dias em": "10,000 days old on",
    "Signo": "Zodiac sign",
    "Horóscopo chinês (aprox.)": "Chinese zodiac (approx.)",
    "A data de referência é anterior ao nascimento.": "The reference date is before the birth date.",
    "Feliz aniversário! Hoje completa {n} anos.": "Happy birthday! {n} years old today.",
    "Faltam {n} dias para o aniversário de {k} anos, em {d}.":
        "{n} days until turning {k}, on {d}.",
    "Data de nascimento": "Date of birth",
    "Calcular na data": "Age on",
    "Hoje": "Today",
    "Idade em {p}": "Age on {p}",
    "Mercúrio": "Mercury", "Vênus": "Venus", "Marte": "Mars", "Júpiter": "Jupiter",
    "Saturno": "Saturn", "Urano": "Uranus", "Netuno": "Neptune",
    # clock
    "Horários do relógio": "Clock times",
    "Quanto tempo vai de um horário a outro (virando a meia-noite: 23:00 → 01:00 = 2 h) e que "
    "horas serão depois de somar ou subtrair um tempo.":
        "How long from one time of day to another (wrapping midnight: 23:00 → 01:00 = 2 h) "
        "and what time it will be after adding or subtracting a duration.",
    "Intervalo entre dois horários": "Interval between two times",
    "Virar a meia-noite quando o fim for menor que o início":
        "Wrap past midnight when the end is earlier than the start",
    "Duração": "Duration",
    "Horário ± tempo": "Time ± duration",
    "Novo horário": "New time",
    "Formatos aceitos: 08:30, 8h30, 0830, 8:30:15, 8:30 pm.":
        "Accepted formats: 08:30, 8h30, 0830, 8:30:15, 8:30 pm.",
    "Horário": "Time",
    "(mesmo dia)": "(same day)",
    "Início": "Start",
    "Fim": "End",
    "Atravessa a meia-noite. ": "Crosses midnight. ",
    "{h} horas decimais": "{h} decimal hours",
    # converter
    "Conversor de unidades": "Unit converter",
    "Converte entre 21 unidades de tempo, de femtossegundos a milênios, com aritmética exata. "
    "Aceita números (1,5) ou tempos compostos (1h30, 2 anos 3 meses).":
        "Converts between 21 time units, from femtoseconds to millennia, with exact arithmetic. "
        "Accepts numbers (1.5) or compound times (1h30, 2 years 3 months).",
    "Define quanto valem mês, ano, década, século e milênio nas conversões.":
        "Sets the length of month, year, decade, century and millennium in conversions.",
    "Equivale a": "Equals",
    "Todas as unidades": "All units",
    "Unidade": "Unit",
    "Símbolo": "Symbol",
    "Convenção de mês/ano:": "Month/year convention:",
    "Copiar tabela": "Copy table",
    "1 ano = {y} dias · 1 mês = {m} dias · 1 século = {c} dias":
        "1 year = {y} days · 1 month = {m} days · 1 century = {c} days",
    "Gregoriano médio (365,2425 dias)": "Mean Gregorian (365.2425 days)",
    "Juliano / astronômico (365,25 dias)": "Julian / astronomical (365.25 days)",
    "Ano comum (365 dias)": "Common year (365 days)",
    "Comercial / bancário (360 dias)": "Commercial / banking (360 days)",
    # dates
    "Datas": "Dates",
    "Diferença entre datas, somar ou subtrair períodos com meses e anos reais do calendário, "
    "informações da data e dias úteis com feriados nacionais.":
        "Difference between dates, add or subtract periods with real calendar months and years, "
        "date details and business days with Brazilian national holidays.",
    "Feriado personalizado": "Custom holiday",
    "Incluir horário": "Include time",
    "Considerar pontos facultativos (Carnaval, Corpus Christi…)":
        "Also treat optional days off as holidays (Carnival, Corpus Christi…)",
    "Diferença": "Difference",
    "Contar “Dias” como dias úteis (pula fins de semana e feriados)":
        "Count “Days” as business days (skip weekends and holidays)",
    "Nova data": "New date",
    "Dia da semana": "Weekday",
    "Sim": "Yes", "Não": "No",
    "Contar dias úteis entre duas datas": "Count business days between two dates",
    "Contar o dia inicial": "Count the start day",
    "Contar o dia final": "Count the end day",
    "Pontos facultativos também não são úteis": "Optional days off are not business days either",
    "Sábado é dia útil": "Saturday is a business day",
    "Dias úteis": "Business days",
    "Somar dias úteis a uma data": "Add business days to a date",
    "ex.: 10 ou -5": "e.g. 10 or -5",
    "Data resultante": "Resulting date",
    "Somar / subtrair": "Add / subtract",
    "Informações da data": "Date details",
    "Medida": "Measure",
    "Anos, meses e dias": "Years, months and days",
    "Total de meses completos": "Total full months",
    "Total de horas": "Total hours",
    "Total de minutos": "Total minutes",
    "Total de segundos": "Total seconds",
    "Dias úteis (seg–sex, sem feriados nacionais)": "Business days (Mon–Fri, minus national holidays)",
    "Feriados em dias de semana no período": "Holidays on weekdays in the period",
    "Sábados e domingos": "Saturdays and Sundays",
    "Data inicial": "Start date",
    "Data final": "End date",
    "Dia do ano": "Day of year",
    "Dias restantes no ano": "Days left in the year",
    "Semana ISO": "ISO week",
    "Trimestre / semestre": "Quarter / half",
    "Ano bissexto": "Leap year",
    "Dias no mês": "Days in month",
    "Feriado / ponto facultativo": "Holiday / optional day off",
    "Dia útil": "Business day",
    "Dias a partir de hoje": "Days from today",
    "Páscoa neste ano": "Easter this year",
    "Dia juliano (JDN)": "Julian Day Number (JDN)",
    "Timestamp Unix (00:00 UTC)": "Unix timestamp (00:00 UTC)",
    "Formato ISO 8601": "ISO 8601 format",
    "Feriados extras (estaduais/municipais), um por linha: dd/mm/aaaa ou dd/mm para todo ano. "
    "Texto após a data é comentário.":
        "Extra holidays (state/city), one per line: dd/mm/yyyy, or dd/mm for every year, or "
        "yyyy-mm-dd. Text after the date is a comment.",
    "Feriado no período": "Holiday in the period",
    "Data": "Date",
    "⇅ Inverter": "⇅ Swap",
    "{t} dias no total": "{t} days in total",
    "Data de partida": "Start date",
    "Dia {doy} do ano · semana ISO {w}": "Day {doy} of the year · ISO week {w}",
    "Diferença real: {d} dias": "Actual difference: {d} days",
    "± dias úteis": "± business days",
    "{t} dias corridos entre as datas": "{t} calendar days between the dates",
    "De": "From", "Até": "To",
    "{t} dias corridos": "{t} calendar days",
    "Anos": "Years", "Meses": "Months", "Semanas": "Weeks", "Dias": "Days", "Horas": "Hours",
    "Minutos": "Minutes", "Segundos": "Seconds",
    # decimal hours
    "Horas decimais": "Decimal hours",
    "Converte horas decimais (centesimais, usadas em folha de pagamento) em horas:minutos:segundos "
    "e vice-versa. Ex.: 1,75 h = 01:45:00.":
        "Converts decimal hours (used in payroll) to hours:minutes:seconds and back. "
        "E.g. 1.75 h = 01:45:00.",
    "Decimal → HH:MM:SS": "Decimal → HH:MM:SS",
    "ex.: 7,75": "e.g. 7.75",
    "Tempo": "Time",
    "HH:MM:SS → decimal": "HH:MM:SS → decimal",
    "ex.: 07:45 ou 7h45m10s": "e.g. 07:45 or 7h45m10s",
    "Tabela: minutos → fração de hora": "Table: minutes → fraction of an hour",
    "Centesimal": "2 decimals",
    "horas": "hours",
    "{m} minutos · {s} segundos": "{m} minutes · {s} seconds",
    "Centesimal (2 casas): {c} h": "Two decimals: {c} h",
    "{m} minutos · {dd} dias": "{m} minutes · {dd} days",
    # duration
    "Calculadora de tempo": "Time calculator",
    "Some e subtraia quantos tempos quiser, de nanossegundos a milênios. Digite livremente (1:30, "
    "1h30m, 2d 3h, 500 ms…) ou use os campos por unidade.":
        "Add and subtract as many durations as you like, from nanoseconds to millennia. Type "
        "freely (1:30, 1h30m, 2d 3h, 500 ms…) or use the unit fields.",
    "Resultado": "Result",
    "Novo tempo": "New duration",
    "Adicionar ⏎": "Add ⏎",
    "Adiciona o tempo à lista (Enter)": "Adds the duration to the list (Enter)",
    "Lista de tempos": "List of durations",
    "Operação sobre o total": "Operation on the total",
    "Nenhuma": "None",
    "Multiplicar por número (×)": "Multiply by a number (×)",
    "Dividir por número (÷)": "Divide by a number (÷)",
    "Dividir por um tempo (quantas vezes cabe)": "Divide by a duration (how many times it fits)",
    "Média dos tempos da lista": "Average of the listed durations",
    "ex.: 3, 1,5, 1/3 ou 45 min": "e.g. 3, 1.5, 1/3 or 45 min",
    "Resultado sem sinal (valor absoluto)": "Unsigned result (absolute value)",
    "Total em cada unidade": "Total in every unit",
    "Resultado negativo: os tempos subtraídos são maiores que os somados.":
        "Negative result: the subtracted durations are larger than the added ones.",
    "Somar": "Add", "Subtrair": "Subtract",
    "Ou preencha os campos por unidade (vazio = 0):": "Or fill the unit fields (empty = 0):",
    "Op.": "Op.",
    "Entrada (editável)": "Input (editable)",
    "HH:MM:SS": "HH:MM:SS",
    "Acumulado": "Running total",
    "Total em": "Total in",
    "Clique duas vezes para inverter o sinal": "Double-click to flip the sign",
    "Adicione tempos à lista acima.": "Add durations to the list above.",
    "Inverter sinal": "Flip sign",
    "Remover": "Remove",
    "Subir": "Up",
    "Descer": "Down",
    "Limpar lista": "Clear list",
    "Calcular  (Enter)": "Calculate  (Enter)",
    "Limpar  (Esc)": "Clear  (Esc)",
    "Razão (número de vezes)": "Ratio (number of times)",
    "Média": "Average",
    "O tempo total cabe {n} vez(es) inteiras; sobra {r}.":
        "The total fits {n} whole time(s); remainder {r}.",
    "média": "average",
    # history
    "Histórico": "History",
    "Cada cálculo confirmado (Enter ou botão Calcular) fica salvo aqui. Exporte para CSV e abra "
    "no Excel ou no Google Planilhas.":
        "Every confirmed calculation (Enter or the Calculate button) is saved here. Export to CSV "
        "and open it in Excel or Google Sheets.",
    "Exportar CSV": "Export CSV",
    "Data/hora": "Date/time",
    "Ferramenta": "Tool",
    "Cálculo": "Calculation",
    "Copiar selecionados": "Copy selected",
    "Exportar CSV…": "Export CSV…",
    "Limpar histórico": "Clear history",
    "{n} cálculo(s) no histórico": "{n} calculation(s) in history",
    "Arquivo salvo: {p}": "File saved: {p}",
    # settings
    "Configurações": "Settings",
    "Aparência, idioma e convenções de cálculo. Tudo é salvo automaticamente.":
        "Appearance, language and calculation conventions. Everything is saved automatically.",
    "Aparência": "Appearance",
    "Escuro (clássico)": "Dark (classic)",
    "Claro": "Light",
    "Manter a janela sempre no topo": "Keep the window always on top",
    "Cálculo e exibição": "Calculation and display",
    "Vírgula (1,5)": "Comma (1,5)",
    "Ponto (1.5)": "Dot (1.5)",
    "Mostrar dias no formato de relógio (1d 02:00:00 em vez de 26:00:00)":
        "Show days in clock format (1d 02:00:00 instead of 26:00:00)",
    "Horários em 12 horas (AM/PM)": "12-hour clock (AM/PM)",
    "Guardar o histórico entre sessões": "Keep history between sessions",
    "Atalhos de teclado": "Keyboard shortcuts",
    "Sobre meses e anos: nas calculadoras de duração e no conversor, 1 mês = 1/12 do ano escolhido "
    "acima (no padrão gregoriano, 30,436875 dias). Na página Datas os meses e anos são sempre os do "
    "calendário real (31/01 + 1 mês = 28 ou 29/02).":
        "About months and years: in the duration calculator and the converter, 1 month = 1/12 of "
        "the year chosen above (Gregorian default: 30.436875 days). On the Dates page months and "
        "years always follow the real calendar (Jan 31 + 1 month = Feb 28 or 29).",
    "Calcular / adicionar à lista": "Calculate / add to the list",
    "Limpar a página": "Clear the page",
    "Copiar o resultado principal (sem texto selecionado)":
        "Copy the main result (when no text is selected)",
    "Ir para a ferramenta": "Go to tool",
    "Alternar tema claro/escuro": "Toggle light/dark theme",
    "Restaurar padrões": "Restore defaults",
    "Tema": "Theme", "Idioma": "Language", "Tamanho do texto": "Text size",
    "Mês e ano valem": "Month and year length",
    "Separador decimal": "Decimal separator",
    "Casas decimais máximas": "Maximum decimal places",
    # stopwatch
    "Cronômetro e timer": "Stopwatch & timer",
    "Cronômetro com voltas e timer regressivo com alarme (ótimo para pomodoro).":
        "Stopwatch with laps and a countdown timer with alarm (great for pomodoro).",
    "▶ Iniciar": "▶ Start",
    "Volta": "Lap",
    "↺ Zerar": "↺ Reset",
    "ex.: 5 min, 1:30:00, 25min (pomodoro)": "e.g. 5 min, 1:30:00, 25min (pomodoro)",
    "❚❚ Pausar": "❚❚ Pause",
    "Timer": "Timer",
    "Tempo esgotado": "Time is up",
    "Cronômetro": "Stopwatch",
    "Atalhos: Espaço inicia/pausa (com foco no botão), Esc zera.":
        "Shortcuts: Space starts/pauses (with the button focused), Esc resets.",
    "Tempo da volta": "Lap time",
    "Total": "Total",
    "▶ Continuar": "▶ Resume",
    "Tempo esgotado!": "Time is up!",
    # timecode
    "Timecode de vídeo": "Video timecode",
    "Some e subtraia timecodes HH:MM:SS:FF, converta entre quadros, tempo real e outras taxas "
    "(23,976 / 24 / 25 / 29,97 drop-frame / 30 / 50 / 59,94 / 60…).":
        "Add and subtract HH:MM:SS:FF timecodes, convert between frames, real time and other "
        "rates (23.976 / 24 / 25 / 29.97 drop-frame / 30 / 50 / 59.94 / 60…).",
    "Calculadora de timecode": "Timecode calculator",
    "Converter": "Convert",
    "Timecode": "Timecode",
    "Quadros (frames)": "Frames",
    "Tempo real (ex.: 1h, 00:01:30,5)": "Real time (e.g. 1h, 00:01:30.5)",
    "Drop-frame usa “;” antes dos quadros. Em 29,97 DF os rótulos ;00 e ;01 são pulados a cada "
    "minuto, exceto nos minutos múltiplos de 10.":
        "Drop-frame uses “;” before the frames. In 29.97 DF the labels ;00 and ;01 are skipped "
        "every minute except multiples of 10.",
    "Taxa": "Rate",
    "Quadros": "Frames",
    "Taxa de quadros": "Frame rate",
    "{f} quadros · {t} de tempo real": "{f} frames · {t} real time",
    "{tc} @ {r} = {f} quadros = {t} de tempo real": "{tc} @ {r} = {f} frames = {t} real time",
    # timesheet
    "Ponto e jornada": "Timesheet",
    "Registre entradas e saídas (até 3 períodos por dia, turnos noturnos viram a meia-noite). "
    "Calcula total, banco de horas, horas extras e valor a receber.":
        "Enter clock-in/clock-out times (up to 3 periods a day, night shifts wrap midnight). "
        "Computes totals, hour bank, overtime and pay.",
    "Configuração": "Setup",
    "ex.: 25,50": "e.g. 25.50",
    "ex.: 15 min": "e.g. 15 min",
    "Batidas da semana": "This week's punches",
    "Dia": "Day",
    "Saldo": "Balance",
    "Total trabalhado": "Total worked",
    "Dica: dias sem batidas são folga e não contam como jornada esperada. Use 08:00, 8h ou 0800.":
        "Tip: days without punches are days off and are not expected work. Use 08:00, 8h or 0800.",
    "Resumo": "Summary",
    "Total em horas decimais": "Total in decimal hours",
    "Jornada esperada": "Expected hours",
    "Banco de horas (saldo)": "Hour bank (balance)",
    "Horas normais": "Regular hours",
    "Horas extras": "Overtime",
    "Horas faltantes": "Missing hours",
    "Dias trabalhados": "Days worked",
    "Preencher padrão (seg–sex 08–12 / 13–17)": "Fill default (Mon–Fri 08–12 / 13–17)",
    "+ Linha": "+ Row", "− Linha": "− Row",
    "Limpar": "Clear",
    "Dia {n}": "Day {n}",
    "{h} horas decimais · banco de horas {b}": "{h} decimal hours · hour bank {b}",
    "Média por dia trabalhado": "Average per day worked",
    "Valor das horas normais": "Regular pay",
    "Valor das horas extras": "Overtime pay",
    "Valor total": "Total pay",
    "Jornada (seg–sex)": "Daily hours (Mon–Fri)",
    "Valor da hora (R$)": "Hourly rate",
    "Jornada de sábado": "Saturday hours",
    "Adicional de hora extra (%)": "Overtime premium (%)",
    "Jornada de domingo": "Sunday hours",
    "Adicional no domingo (%)": "Sunday premium (%)",
    "Desconto fixo por dia trabalhado": "Fixed unpaid break per day worked",
    "Entrada {n}": "In {n}",
    "Saída {n}": "Out {n}",
    "Valor estimado: {v}": "Estimated pay: {v}",
    "Semana ({n} dias)": "Week ({n} days)",
    "Segunda": "Monday", "Terça": "Tuesday", "Quarta": "Wednesday", "Quinta": "Thursday",
    "Sexta": "Friday", "Sábado": "Saturday", "Domingo": "Sunday",
    # time zones
    "Fusos horários": "Time zones",
    "Converte um horário entre fusos do mundo inteiro (banco IANA, com horário de verão) e mostra "
    "a mesma hora em várias cidades.":
        "Converts a time between zones worldwide (IANA database, with daylight saving time) and "
        "shows the same instant in many cities.",
    "Horário convertido": "Converted time",
    "Relógio mundial (mesmo instante)": "World clock (same instant)",
    "Cidade / fuso": "City / zone",
    "UTC": "UTC",
    "Atenção: esse horário não existe na origem (pulado pelo horário de verão).":
        "Warning: this time does not exist in the source zone (skipped by DST).",
    "Atenção: esse horário acontece duas vezes na origem (fim do horário de verão); usando a "
    "primeira ocorrência.":
        "Warning: this time happens twice in the source zone (end of DST); using the first one.",
    "Data e hora": "Date and time",
    "No fuso": "In zone",
    "Converter para": "Convert to",
    "horário de verão": "daylight saving time",
    "Diferença: {h} h em relação à origem ({o}).": "Difference: {h} h from the source ({o}).",
    "Agora": "Now",
    # widgets / errors
    "Copiar para a área de transferência": "Copy to clipboard",
    "Clique duas vezes numa linha para copiar o valor": "Double-click a row to copy the value",
    "Copiar": "Copy",
    "Item": "Item",
    "ex.: 1:30, 1h30m, 90 min, 2d 3h": "e.g. 1:30, 1h30m, 90 min, 2d 3h",
    "Copiado: {t}": "Copied: {t}",
    "Campo vazio.": "Empty field.",
    "Não entendi: “{d}”.": "Could not understand: “{d}”.",
    "Número inválido: “{d}”.": "Invalid number: “{d}”.",
    "Unidade desconhecida: “{d}”.": "Unknown unit: “{d}”.",
    "Horário inválido: “{d}”.": "Invalid time: “{d}”.",
    "Horário inválido: “{d}”. Use 08:30, 8h30 ou 0830.": "Invalid time: “{d}”. Use 08:30, 8h30 or 0830.",
    "Timecode inválido: “{d}”.": "Invalid timecode: “{d}”.",
    "Par de batidas incompleto: “{d}”.": "Incomplete in/out pair: “{d}”.",
}
