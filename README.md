# Sistema de Controle para Motorista de Aplicativo

Este é um sistema de desktop desenvolvido em Python com Tkinter para ajudar motoristas de aplicativo a controlar seus ganhos diários, despesas e desempenho.

## Funcionalidades

- Adição, edição e exclusão de registros diários com seleção de data manual.
- Lançamento de ganhos para múltiplos aplicativos (Uber, 99, inDriver, Particular).
- Registro de informações opcionais como KM rodados e horas trabalhadas.
- Dashboard na tela principal com métricas do dia atual (Ganhos, R$/KM, R$/Hora).
- Geração de relatórios mensais detalhados com totais e médias de performance.

## Tecnologias Utilizadas

- **Linguagem:** Python 3
- **Interface Gráfica:** Tkinter
- **Banco de Dados:** SQLite
- **Dependências:** `tkcalendar`

## Como Executar o Código-Fonte

1. Clone este repositório.
2. Instale as dependências necessárias: `pip install tkcalendar`
3. Execute o arquivo principal: `python main.py`