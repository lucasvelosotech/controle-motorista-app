import tkinter as tk
from tkinter import ttk, messagebox, Toplevel
from datetime import datetime
from tkcalendar import DateEntry 
import database

# (A classe JanelaAdicionarEditar permanece a mesma, incluída por completude)
class JanelaAdicionarEditar(Toplevel):
    def __init__(self, parent, registro=None):
        super().__init__(parent)
        self.parent=parent; self.registro=registro
        if self.registro: self.title("Editar Registro"); self.id_registro=registro[0]; self.data_registro=datetime.strptime(registro[1],'%d/%m/%Y')
        else: self.title("Adicionar Novo Registro"); self.data_registro=datetime.now()
        self.geometry("400x350"); self.transient(parent); self.grab_set()
        self.create_form_widgets()
        if self.registro: self.preencher_formulario()
    def create_form_widgets(self):
        frame=ttk.Frame(self,padding="10"); frame.pack(fill="both",expand=True)
        lbl_data=ttk.Label(frame,text="Data do Registro:"); lbl_data.grid(row=0,column=0,sticky="w",pady=(0,10))
        self.cal=DateEntry(frame,selectmode='day',year=self.data_registro.year,month=self.data_registro.month,day=self.data_registro.day,date_pattern='dd/mm/yyyy',locale='pt_BR')
        if self.registro: self.cal.config(state="disabled")
        self.cal.grid(row=0,column=1,sticky="ew",pady=(0,10))
        self.entries={}; campos=["Uber (R$)","99 (R$)","inDriver (R$)","Particular (R$)", "Horas Trabalhadas","KM Rodados"]
        for i,campo in enumerate(campos):
            label=ttk.Label(frame,text=f"{campo}:"); label.grid(row=i+1,column=0,sticky="w",pady=2)
            entry=ttk.Entry(frame,width=25); entry.grid(row=i+1,column=1,sticky="ew",pady=2); self.entries[campo]=entry
        btn_frame=ttk.Frame(frame); btn_frame.grid(row=len(campos)+1,column=0,columnspan=2,pady=15)
        ttk.Button(btn_frame,text="Salvar",command=self.salvar).pack(side="left",padx=10)
        ttk.Button(btn_frame,text="Cancelar",command=self.destroy).pack(side="left",padx=10)
    def preencher_formulario(self):
        def limpar_valor(v): return v.replace("R$ ","").strip()
        self.entries["Uber (R$)"].insert(0,limpar_valor(self.registro[2])); self.entries["99 (R$)"].insert(0,limpar_valor(self.registro[3])); self.entries["inDriver (R$)"].insert(0,limpar_valor(self.registro[4])); self.entries["Particular (R$)"].insert(0,limpar_valor(self.registro[5]))
    def salvar(self):
        try:
            valores={'uber':float(self.entries["Uber (R$)"].get() or 0),'99':float(self.entries["99 (R$)"].get() or 0),'indriver':float(self.entries["inDriver (R$)"].get() or 0),'particular':float(self.entries["Particular (R$)"].get() or 0)}
            opcionais={'horas':float(self.entries["Horas Trabalhadas"].get() or 0) if self.entries["Horas Trabalhadas"].get() else None,'km':float(self.entries["KM Rodados"].get() or 0) if self.entries["KM Rodados"].get() else None}
            if self.registro:
                database.atualizar_registro(self.id_registro,valores); messagebox.showinfo("Sucesso","Registro atualizado com sucesso!",parent=self)
            else:
                data_selecionada=self.cal.get_date(); sucesso,mensagem=database.adicionar_registro(data_selecionada,valores,opcionais)
                if sucesso: messagebox.showinfo("Sucesso",mensagem,parent=self)
                else: messagebox.showerror("Erro",mensagem,parent=self); return
            self.parent.atualizar_tabela(); self.destroy()
        except ValueError: messagebox.showerror("Erro de Entrada","Por favor, insira apenas números válidos.",parent=self)
        except Exception as e: messagebox.showerror("Erro de Banco de Dados",f"Ocorreu um erro: {e}",parent=self)

# --- NOVA CLASSE PARA A JANELA DE RELATÓRIOS ---
class JanelaRelatorio(Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Relatório Mensal")
        self.geometry("900x600")
        self.transient(parent)
        self.grab_set()

        self.create_report_widgets()

    def create_report_widgets(self):
        # Frame para os filtros
        filter_frame = ttk.Frame(self, padding="10")
        filter_frame.pack(side="top", fill="x")

        ttk.Label(filter_frame, text="Mês:").pack(side="left", padx=(0, 5))
        self.mes_var = tk.StringVar(value=str(datetime.now().month))
        self.mes_combo = ttk.Combobox(filter_frame, textvariable=self.mes_var, width=5,
                                      values=[str(i) for i in range(1, 13)])
        self.mes_combo.pack(side="left")

        ttk.Label(filter_frame, text="Ano:").pack(side="left", padx=(10, 5))
        self.ano_var = tk.StringVar(value=str(datetime.now().year))
        self.ano_entry = ttk.Entry(filter_frame, textvariable=self.ano_var, width=7)
        self.ano_entry.pack(side="left")

        ttk.Button(filter_frame, text="Gerar Relatório", command=self.gerar_relatorio).pack(side="left", padx=10)

        # Frame para a tabela do relatório
        table_frame = ttk.Frame(self, padding="10")
        table_frame.pack(fill="both", expand=True)
        
        colunas = ('data', 'uber', '99', 'indriver', 'particular', 'km', 'horas', 'total')
        self.tabela_relatorio = ttk.Treeview(table_frame, columns=colunas, show='headings')
        
        self.tabela_relatorio.heading('data', text='Data'); self.tabela_relatorio.heading('uber', text='Uber (R$)'); self.tabela_relatorio.heading('99', text='99 (R$)'); self.tabela_relatorio.heading('indriver', text='inDriver (R$)'); self.tabela_relatorio.heading('particular', text='Particular (R$)'); self.tabela_relatorio.heading('km', text='KM Rodados'); self.tabela_relatorio.heading('horas', text='Horas Trab.'); self.tabela_relatorio.heading('total', text='Total Dia (R$)')
        self.tabela_relatorio.column('data', width=80, anchor='center'); self.tabela_relatorio.column('uber', width=100, anchor='e'); self.tabela_relatorio.column('99', width=100, anchor='e'); self.tabela_relatorio.column('indriver', width=100, anchor='e'); self.tabela_relatorio.column('particular', width=100, anchor='e'); self.tabela_relatorio.column('km', width=80, anchor='e'); self.tabela_relatorio.column('horas', width=80, anchor='e'); self.tabela_relatorio.column('total', width=110, anchor='e')
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tabela_relatorio.yview)
        self.tabela_relatorio.configure(yscrollcommand=scrollbar.set)
        self.tabela_relatorio.grid(row=0, column=0, sticky='nsew'); scrollbar.grid(row=0, column=1, sticky='ns')
        table_frame.grid_rowconfigure(0, weight=1); table_frame.grid_columnconfigure(0, weight=1)

        # Frame para os totais e métricas
        summary_frame = ttk.LabelFrame(self, text="Resumo do Período", padding="10")
        summary_frame.pack(side="bottom", fill="x", padx=10, pady=10)
        self.lbl_total_geral = ttk.Label(summary_frame, text="Faturamento Total: R$ 0.00")
        self.lbl_total_geral.pack(anchor="w")
        self.lbl_media_km = ttk.Label(summary_frame, text="Ganho Médio por KM: R$ 0.00")
        self.lbl_media_km.pack(anchor="w")
        self.lbl_media_hora = ttk.Label(summary_frame, text="Ganho Médio por Hora: R$ 0.00")
        self.lbl_media_hora.pack(anchor="w")


    def gerar_relatorio(self):
        try:
            mes = int(self.mes_var.get())
            ano = int(self.ano_var.get())
        except ValueError:
            messagebox.showerror("Erro de Entrada", "Por favor, insira um mês e ano válidos.", parent=self)
            return

        for i in self.tabela_relatorio.get_children(): self.tabela_relatorio.delete(i)
        
        registros = database.buscar_registros_por_mes(mes, ano)
        if not registros:
            messagebox.showinfo("Sem Dados", f"Nenhum registro encontrado para {mes:02d}/{ano}.", parent=self)
            return

        total_geral, total_km, total_horas = 0.0, 0.0, 0.0
        for reg in registros:
            data_f = datetime.strptime(reg['data'], '%Y-%m-%d').strftime('%d/%m/%Y')
            km = reg['km_rodados'] or 0
            horas = reg['horas_trabalhadas'] or 0
            self.tabela_relatorio.insert('', 'end', values=(
                data_f, f"R$ {reg['valor_uber']:.2f}", f"R$ {reg['valor_99']:.2f}",
                f"R$ {reg['valor_indriver']:.2f}", f"R$ {reg['valor_particular']:.2f}",
                f"{km:.1f}", f"{horas:.1f}", f"R$ {reg['ganho_total_dia']:.2f}"
            ))
            total_geral += reg['ganho_total_dia']; total_km += km; total_horas += horas
        
        metricas = database.calcular_metricas(total_geral, total_km, total_horas)
        self.lbl_total_geral.config(text=f"Faturamento Total: R$ {total_geral:.2f}")
        self.lbl_media_km.config(text=f"Ganho Médio por KM: R$ {metricas['ganho_por_km']:.2f}")
        self.lbl_media_hora.config(text=f"Ganho Médio por Hora: R$ {metricas['ganho_por_hora']:.2f} (Total de {total_horas:.1f}h)")


# --- CLASSE PRINCIPAL DA APLICAÇÃO ---
class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistema de Controle para Motorista"); self.geometry("950x600"); self.minsize(800, 500)
        style = ttk.Style(self); style.configure("Treeview.Heading", font=("Helvetica", 10, "bold")); style.configure("Treeview", rowheight=25, font=("Helvetica", 9))
        self.create_widgets()
        self.atualizar_tabela()

    def create_widgets(self):
        top_frame = ttk.Frame(self, padding="10"); top_frame.pack(side="top", fill="x")
        ttk.Button(top_frame, text="Adicionar Registro", command=self.abrir_janela_adicionar).pack(side="left", padx=5)
        ttk.Button(top_frame, text="Editar Selecionado", command=self.abrir_janela_editar).pack(side="left", padx=5)
        ttk.Button(top_frame, text="Deletar Selecionado", command=self.deletar_registro_selecionado).pack(side="left", padx=5)
        # --- BOTÃO DE RELATÓRIOS CONECTADO ---
        ttk.Button(top_frame, text="Ver Relatórios", command=self.abrir_janela_relatorio).pack(side="left", padx=5)
        
        main_frame = ttk.Frame(self, padding="10"); main_frame.pack(side="top", fill="both", expand=True)
        colunas = ('id', 'data', 'uber', '99', 'indriver', 'particular', 'total')
        self.tabela = ttk.Treeview(main_frame, columns=colunas, show='headings')
        self.tabela.heading('id', text='ID'); self.tabela.heading('data', text='Data'); self.tabela.heading('uber', text='Uber (R$)'); self.tabela.heading('99', text='99 (R$)'); self.tabela.heading('indriver', text='inDriver (R$)'); self.tabela.heading('particular', text='Particular (R$)'); self.tabela.heading('total', text='Total do Dia (R$)')
        self.tabela.column('id', width=40, anchor='center'); self.tabela.column('data', width=100, anchor='center'); self.tabela.column('uber', width=120, anchor='e'); self.tabela.column('99', width=120, anchor='e'); self.tabela.column('indriver', width=120, anchor='e'); self.tabela.column('particular', width=120, anchor='e'); self.tabela.column('total', width=150, anchor='e')
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.tabela.yview); self.tabela.configure(yscrollcommand=scrollbar.set)
        self.tabela.grid(row=0, column=0, sticky='nsew'); scrollbar.grid(row=0, column=1, sticky='ns')
        main_frame.grid_rowconfigure(0, weight=1); main_frame.grid_columnconfigure(0, weight=1)
        dashboard_frame = ttk.LabelFrame(self, text="Dashboard do Dia", padding="10"); dashboard_frame.pack(side="bottom", fill="x", padx=10, pady=10)
        self.lbl_ganhos = ttk.Label(dashboard_frame, text="Ganhos Totais: R$ 0.00", font=("Helvetica", 10)); self.lbl_ganhos.pack(side="left", padx=20)
        self.lbl_ganho_km = ttk.Label(dashboard_frame, text="Ganho por KM: R$ 0.00", font=("Helvetica", 10)); self.lbl_ganho_km.pack(side="left", padx=20)
        self.lbl_ganho_hora = ttk.Label(dashboard_frame, text="Ganho por Hora: R$ 0.00", font=("Helvetica", 10)); self.lbl_ganho_hora.pack(side="left", padx=20)

    def atualizar_tabela(self):
        for i in self.tabela.get_children(): self.tabela.delete(i)
        registros = database.buscar_registros()
        for reg in registros:
            data_formatada = datetime.strptime(reg['data'], '%Y-%m-%d').strftime('%d/%m/%Y')
            self.tabela.insert('', 'end', values=(reg['id'], data_formatada, f"R$ {reg['valor_uber']:.2f}",f"R$ {reg['valor_99']:.2f}", f"R$ {reg['valor_indriver']:.2f}",f"R$ {reg['valor_particular']:.2f}", f"R$ {reg['ganho_total_dia']:.2f}"))
        self.atualizar_dashboard()

    def atualizar_dashboard(self):
        registro_hoje = database.buscar_registro_hoje()
        if registro_hoje:
            ganhos, km, horas = registro_hoje['ganho_total_dia'], registro_hoje['km_rodados'], registro_hoje['horas_trabalhadas']
            metricas = database.calcular_metricas(ganhos, km, horas)
            self.lbl_ganhos.config(text=f"Ganhos Totais: R$ {ganhos:.2f}"); self.lbl_ganho_km.config(text=f"Ganho por KM: R$ {metricas['ganho_por_km']:.2f}"); self.lbl_ganho_hora.config(text=f"Ganho por Hora: R$ {metricas['ganho_por_hora']:.2f}")
        else: self.lbl_ganhos.config(text="Ganhos Totais: R$ 0.00"); self.lbl_ganho_km.config(text="Ganho por KM: R$ 0.00"); self.lbl_ganho_hora.config(text="Ganho por Hora: R$ 0.00")
    
    # --- NOVA FUNÇÃO PARA ABRIR A JANELA DE RELATÓRIOS ---
    def abrir_janela_relatorio(self):
        JanelaRelatorio(self)

    def abrir_janela_adicionar(self): JanelaAdicionarEditar(self)
    def abrir_janela_editar(self):
        selecionado = self.tabela.selection();
        if not selecionado: messagebox.showwarning("Nenhuma Seleção", "Por favor, selecione um registro para editar."); return
        item_id = selecionado[0]; registro_selecionado = self.tabela.item(item_id, 'values'); JanelaAdicionarEditar(self, registro=registro_selecionado)
    def deletar_registro_selecionado(self):
        selecionado = self.tabela.selection()
        if not selecionado: messagebox.showwarning("Nenhuma Seleção", "Por favor, selecione um registro para deletar."); return
        item_id = selecionado[0]; registro_selecionado = self.tabela.item(item_id, 'values'); id_db, data_db = registro_selecionado[0], registro_selecionado[1]
        if messagebox.askyesno("Confirmar Exclusão", f"Tem certeza que deseja deletar o registro do dia {data_db}?"):
            try: database.deletar_registro(id_db); messagebox.showinfo("Sucesso", "Registro deletado com sucesso."); self.atualizar_tabela()
            except Exception as e: messagebox.showerror("Erro", f"Não foi possível deletar: {e}")

if __name__ == "__main__":
    app = App()
    app.mainloop()