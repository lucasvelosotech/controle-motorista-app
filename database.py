import sqlite3
from datetime import datetime

DB_NAME = 'controle_motorista.db'

def conectar():
    """Cria uma conexão com o banco de dados e o cursor."""
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row # Permite acessar colunas pelo nome
    return conn, conn.cursor()

def criar_banco():
    """Cria a tabela se ela não existir."""
    conn, cursor = conectar()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS registros_diarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT NOT NULL UNIQUE,
            semana INTEGER, mes INTEGER, ano INTEGER,
            valor_uber REAL DEFAULT 0.0, valor_99 REAL DEFAULT 0.0,
            valor_indriver REAL DEFAULT 0.0, valor_particular REAL DEFAULT 0.0,
            horas_trabalhadas REAL, km_rodados REAL,
            ganho_total_dia REAL
        )
    ''')
    conn.commit()
    conn.close()

def adicionar_registro(data_selecionada, valores, opcionais):
    """Adiciona um novo registro ao banco de dados para uma data específica."""
    conn, cursor = conectar()
    ganho_total = sum(valores.values())
    try:
        data_str = data_selecionada.strftime('%Y-%m-%d')
        cursor.execute('''
            INSERT INTO registros_diarios (
                data, semana, mes, ano, valor_uber, valor_99, valor_indriver, valor_particular,
                horas_trabalhadas, km_rodados, ganho_total_dia
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (data_str, data_selecionada.isocalendar().week, data_selecionada.month, data_selecionada.year,
              valores['uber'], valores['99'], valores['indriver'], valores['particular'],
              opcionais.get('horas'), opcionais.get('km'), ganho_total))
        conn.commit()
        return True, "Registro adicionado com sucesso!"
    except sqlite3.IntegrityError:
        return False, f"Erro: Já existe um registro para a data {data_selecionada.strftime('%d/%m/%Y')}."
    finally:
        conn.close()

def buscar_registros(limite=30):
    """Busca os últimos registros do banco em ordem DESCENDENTE (do mais novo para o mais antigo)."""
    conn, cursor = conectar()
    cursor.execute("SELECT * FROM registros_diarios ORDER BY data DESC LIMIT ?", (limite,))
    registros = cursor.fetchall()
    conn.close()
    return registros

def atualizar_registro(id_reg, valores):
    """Atualiza um registro existente."""
    conn, cursor = conectar()
    ganho_total = sum(valores.values())
    cursor.execute('''
        UPDATE registros_diarios SET
        valor_uber = ?, valor_99 = ?, valor_indriver = ?, valor_particular = ?, ganho_total_dia = ?
        WHERE id = ?
    ''', (valores['uber'], valores['99'], valores['indriver'], valores['particular'], ganho_total, id_reg))
    conn.commit()
    conn.close()

def deletar_registro(id_reg):
    """Deleta um registro pelo seu ID."""
    conn, cursor = conectar()
    cursor.execute("DELETE FROM registros_diarios WHERE id = ?", (id_reg,))
    conn.commit()
    conn.close()

def buscar_registro_hoje():
    """Busca o registro específico para a data de hoje."""
    conn, cursor = conectar()
    hoje_str = datetime.now().strftime('%Y-%m-%d')
    cursor.execute("SELECT * FROM registros_diarios WHERE data = ?", (hoje_str,))
    registro = cursor.fetchone()
    conn.close()
    return registro

def calcular_metricas(ganhos, km, horas):
    """Calcula o ganho por KM e por Hora, tratando divisão por zero."""
    ganho_por_km = ganhos / km if km and km > 0 else 0.0
    ganho_por_hora = ganhos / horas if horas and horas > 0 else 0.0
    # --- CORREÇÃO APLICADA AQUI ---
    return {"ganho_por_km": ganho_por_km, "ganho_por_hora": ganho_por_hora}

def buscar_registros_por_mes(mes, ano):
    """Busca todos os registros de um mês e ano específicos."""
    conn, cursor = conectar()
    cursor.execute("""
        SELECT * FROM registros_diarios 
        WHERE mes = ? AND ano = ? ORDER BY data ASC
    """, (mes, ano))
    registros = cursor.fetchall()
    conn.close()
    return registros

# Garante que a tabela seja criada na primeira vez que o módulo for importado
criar_banco()