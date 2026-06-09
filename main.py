"""
╔══════════════════════════════════════════════════════╗
║         CYBER THREAT DASHBOARD                       ║
║         IP & Domain Intelligence Tool                ║
║                                                      ║
║  Ferramenta educacional de Threat Intelligence       ║
║  Uso ético: apenas consultas a dados públicos.       ║
╚══════════════════════════════════════════════════════╝
"""

import os
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

# Permite importar os módulos da pasta src/
sys.path.insert(0, os.path.dirname(__file__))

from api_client import lookup_ip, lookup_domain
from database   import init_db, save_query, get_history, clear_history, count_history
from exporter   import export_to_csv
from utils      import classify_input, format_coordinates, truncate, resolve_domain_to_ip


# ══════════════════════════════════════════════════════
#  PALETA DE CORES — tema escuro estilo SOC/terminal
# ══════════════════════════════════════════════════════
C = {
    # Fundos
    "bg":        "#0A0F1E",   # fundo principal (azul-marinho quase preto)
    "panel":     "#0D1526",   # painéis e cards
    "panel2":    "#111D35",   # cards internos
    "border":    "#1E3A5F",   # bordas sutis
    "input_bg":  "#0D1A2E",   # campo de entrada

    # Texto
    "text":      "#C8D8E8",   # texto principal
    "dim":       "#4A6A8A",   # texto secundário/apagado
    "white":     "#FFFFFF",

    # Destaques
    "accent":    "#00D4FF",   # ciano elétrico — cor principal
    "accent2":   "#0099CC",   # ciano mais escuro
    "green":     "#00FF88",   # sucesso / online
    "yellow":    "#FFD700",   # aviso
    "red":       "#FF4455",   # erro / perigo
    "purple":    "#7B68EE",   # domínio

    # Tabela
    "row_odd":   "#0D1526",
    "row_even":  "#111D35",
    "row_sel":   "#1E3A5F",
}

FONT_MONO  = ("Courier New", 10)
FONT_LABEL = ("Segoe UI", 9)
FONT_BOLD  = ("Segoe UI", 10, "bold")
FONT_TITLE = ("Courier New", 18, "bold")
FONT_SUB   = ("Segoe UI", 10)
FONT_CARD  = ("Courier New", 11)
FONT_CARD_VAL = ("Courier New", 12, "bold")


# ══════════════════════════════════════════════════════
#  WIDGET AUXILIAR: CARD DE RESULTADO
# ══════════════════════════════════════════════════════

class InfoCard(tk.Frame):
    """
    Card estilo terminal para exibir um par label → valor.
    Usado nos resultados de IP e domínio.
    """
    def __init__(self, parent, label: str, value: str = "—",
                 value_color: str = None, **kwargs):
        super().__init__(parent, bg=C["panel2"],
                         highlightbackground=C["border"],
                         highlightthickness=1, **kwargs)

        tk.Label(
            self, text=label.upper(),
            font=("Courier New", 8), fg=C["dim"], bg=C["panel2"],
            anchor="w"
        ).pack(anchor="w", padx=10, pady=(8, 0))

        self.value_label = tk.Label(
            self, text=value,
            font=FONT_CARD_VAL,
            fg=value_color or C["accent"],
            bg=C["panel2"],
            anchor="w", wraplength=280
        )
        self.value_label.pack(anchor="w", padx=10, pady=(2, 8))

    def set(self, value: str, color: str = None):
        """Atualiza o valor exibido no card."""
        self.value_label.config(
            text=value or "—",
            fg=color or C["accent"]
        )


# ══════════════════════════════════════════════════════
#  APLICAÇÃO PRINCIPAL
# ══════════════════════════════════════════════════════

class CyberThreatDashboard:

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Cyber Threat Dashboard  //  IP & Domain Intelligence")
        self.root.geometry("1100x750")
        self.root.minsize(900, 650)
        self.root.configure(bg=C["bg"])

        # Inicializa o banco de dados na primeira execução
        init_db()

        self._build_ui()
        self._refresh_history()

    # ─────────────────────────────────────────────────
    #  CONSTRUÇÃO DA INTERFACE
    # ─────────────────────────────────────────────────

    def _build_ui(self):
        self._build_header()
        self._build_search_bar()

        # Área central: resultado à esquerda, histórico à direita
        center = tk.Frame(self.root, bg=C["bg"])
        center.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        center.columnconfigure(0, weight=3)
        center.columnconfigure(1, weight=2)
        center.rowconfigure(0, weight=1)

        self._build_result_panel(center)
        self._build_history_panel(center)
        self._build_statusbar()

    def _build_header(self):
        """Cabeçalho com título e subtítulo estilo terminal."""
        hdr = tk.Frame(self.root, bg=C["panel"],
                       highlightbackground=C["border"], highlightthickness=1)
        hdr.pack(fill="x", padx=16, pady=(12, 8))

        inner = tk.Frame(hdr, bg=C["panel"])
        inner.pack(pady=14, padx=20)

        # Indicador pulsante (simulado como texto colorido)
        tk.Label(inner, text="◉", font=("Courier New", 14),
                 fg=C["green"], bg=C["panel"]).pack(side="left", padx=(0, 12))

        tk.Label(inner, text="CYBER THREAT DASHBOARD",
                 font=FONT_TITLE, fg=C["accent"], bg=C["panel"]).pack(side="left")

        tk.Label(inner, text="  //  IP & Domain Intelligence Tool",
                 font=("Segoe UI", 11), fg=C["dim"], bg=C["panel"]).pack(side="left")

        # Contador de consultas no canto direito
        self.header_count = tk.Label(
            hdr, text="", font=FONT_MONO,
            fg=C["dim"], bg=C["panel"]
        )
        self.header_count.pack(side="right", padx=20)

    def _build_search_bar(self):
        """Barra de busca: campo de entrada + botão Analisar."""
        bar = tk.Frame(self.root, bg=C["panel"],
                       highlightbackground=C["border"], highlightthickness=1)
        bar.pack(fill="x", padx=16, pady=(0, 8))

        inner = tk.Frame(bar, bg=C["panel"])
        inner.pack(fill="x", padx=20, pady=12)

        tk.Label(inner, text="TARGET ›", font=("Courier New", 10, "bold"),
                 fg=C["accent2"], bg=C["panel"]).pack(side="left", padx=(0, 10))

        # Campo de entrada
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(
            inner, textvariable=self.entry_var,
            font=("Courier New", 13),
            fg=C["accent"], bg=C["input_bg"],
            insertbackground=C["accent"],
            relief="flat",
            highlightbackground=C["border"],
            highlightcolor=C["accent"],
            highlightthickness=1,
            width=40
        )
        self.entry.pack(side="left", ipady=7, padx=(0, 12))
        self.entry.bind("<Return>", lambda e: self._start_analysis())
        self.entry.focus()

        # Botão Analisar
        self.analyze_btn = tk.Button(
            inner, text="▶  ANALISAR",
            font=("Courier New", 10, "bold"),
            fg=C["bg"], bg=C["accent"],
            activeforeground=C["bg"],
            activebackground=C["accent2"],
            relief="flat", padx=18, pady=7,
            cursor="hand2",
            command=self._start_analysis
        )
        self.analyze_btn.pack(side="left", padx=(0, 8))

        # Indicador de tipo (IP / DOMAIN / ?)
        self.type_badge = tk.Label(
            inner, text="  ?  ",
            font=("Courier New", 9, "bold"),
            fg=C["dim"], bg=C["panel2"],
            relief="flat", padx=6, pady=4
        )
        self.type_badge.pack(side="left", padx=4)

        # Atualiza badge ao digitar
        self.entry_var.trace_add("write", self._update_type_badge)

        # Dica de uso
        tk.Label(
            inner,
            text="Ex: 8.8.8.8 | 192.168.0.1 | google.com | github.com",
            font=("Segoe UI", 8), fg=C["dim"], bg=C["panel"]
        ).pack(side="left", padx=16)

    def _build_result_panel(self, parent):
        """Painel esquerdo: cards de resultado da consulta."""
        panel = tk.Frame(parent, bg=C["panel"],
                         highlightbackground=C["border"], highlightthickness=1)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        # Cabeçalho do painel
        top = tk.Frame(panel, bg=C["panel"])
        top.pack(fill="x", padx=16, pady=(12, 8))

        tk.Label(top, text="◈ RESULTADO DA ANÁLISE",
                 font=("Courier New", 10, "bold"),
                 fg=C["accent"], bg=C["panel"]).pack(side="left")

        self.result_status = tk.Label(
            top, text="aguardando...",
            font=("Courier New", 9), fg=C["dim"], bg=C["panel"]
        )
        self.result_status.pack(side="right")

        tk.Frame(panel, bg=C["border"], height=1).pack(fill="x", padx=16, pady=(0, 12))

        # Área scrollável para os cards
        self.result_frame = tk.Frame(panel, bg=C["panel"])
        self.result_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self._show_welcome()

    def _build_history_panel(self, parent):
        """Painel direito: tabela de histórico de consultas."""
        panel = tk.Frame(parent, bg=C["panel"],
                         highlightbackground=C["border"], highlightthickness=1)
        panel.grid(row=0, column=1, sticky="nsew")

        # Cabeçalho
        top = tk.Frame(panel, bg=C["panel"])
        top.pack(fill="x", padx=16, pady=(12, 8))

        tk.Label(top, text="◈ HISTÓRICO",
                 font=("Courier New", 10, "bold"),
                 fg=C["accent"], bg=C["panel"]).pack(side="left")

        self.history_count_label = tk.Label(
            top, text="0 registros",
            font=("Courier New", 9), fg=C["dim"], bg=C["panel"]
        )
        self.history_count_label.pack(side="right")

        tk.Frame(panel, bg=C["border"], height=1).pack(fill="x", padx=16, pady=(0, 8))

        # Tabela (Treeview)
        tree_frame = tk.Frame(panel, bg=C["panel"])
        tree_frame.pack(fill="both", expand=True, padx=12)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Cyber.Treeview",
                         background=C["row_odd"],
                         foreground=C["text"],
                         fieldbackground=C["row_odd"],
                         borderwidth=0,
                         font=("Courier New", 9),
                         rowheight=26)
        style.configure("Cyber.Treeview.Heading",
                         background=C["panel2"],
                         foreground=C["accent"],
                         font=("Courier New", 9, "bold"),
                         borderwidth=0)
        style.map("Cyber.Treeview",
                  background=[("selected", C["row_sel"])],
                  foreground=[("selected", C["white"])])

        self.tree = ttk.Treeview(
            tree_frame,
            columns=("value", "type", "time", "result"),
            show="headings",
            style="Cyber.Treeview",
            selectmode="browse"
        )

        # Colunas
        self.tree.heading("value",  text="IP / DOMÍNIO")
        self.tree.heading("type",   text="TIPO")
        self.tree.heading("time",   text="HORÁRIO")
        self.tree.heading("result", text="RESULTADO")

        self.tree.column("value",  width=120, minwidth=80)
        self.tree.column("type",   width=60,  minwidth=50)
        self.tree.column("time",   width=80,  minwidth=70)
        self.tree.column("result", width=160, minwidth=100)

        # Scrollbar vertical
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical",
                                  command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Botões do histórico
        btn_frame = tk.Frame(panel, bg=C["panel"])
        btn_frame.pack(fill="x", padx=12, pady=10)

        tk.Button(
            btn_frame, text="⬇  EXPORTAR CSV",
            font=("Courier New", 9, "bold"),
            fg=C["accent"], bg=C["panel2"],
            activeforeground=C["white"],
            activebackground=C["border"],
            relief="flat", padx=10, pady=6,
            cursor="hand2",
            command=self._export_csv
        ).pack(side="left", fill="x", expand=True, padx=(0, 4))

        tk.Button(
            btn_frame, text="🗑  LIMPAR",
            font=("Courier New", 9, "bold"),
            fg=C["red"], bg=C["panel2"],
            activeforeground=C["white"],
            activebackground=C["border"],
            relief="flat", padx=10, pady=6,
            cursor="hand2",
            command=self._clear_history
        ).pack(side="left", fill="x", expand=True, padx=(4, 0))

    def _build_statusbar(self):
        """Barra de status na parte inferior da janela."""
        bar = tk.Frame(self.root, bg=C["panel"],
                       highlightbackground=C["border"], highlightthickness=1)
        bar.pack(fill="x", padx=16, pady=(0, 12))

        self.status_var = tk.StringVar(value="Pronto. Digite um IP ou domínio e clique em Analisar.")
        tk.Label(
            bar, textvariable=self.status_var,
            font=("Courier New", 9), fg=C["dim"], bg=C["panel"],
            anchor="w"
        ).pack(side="left", padx=16, pady=6)

        tk.Label(
            bar, text="⚠ Uso ético — apenas dados públicos",
            font=("Courier New", 8), fg=C["yellow"], bg=C["panel"]
        ).pack(side="right", padx=16)

    # ─────────────────────────────────────────────────
    #  LÓGICA DE ANÁLISE
    # ─────────────────────────────────────────────────

    def _update_type_badge(self, *_):
        """Atualiza o badge de tipo (IP/DOMAIN/?) conforme o usuário digita."""
        val = self.entry_var.get().strip()
        kind = classify_input(val)
        if kind == "ip":
            self.type_badge.config(text=" IP ", fg=C["green"], bg="#003320")
        elif kind == "domain":
            self.type_badge.config(text=" DOM ", fg=C["purple"], bg="#1a1040")
        else:
            self.type_badge.config(text="  ?  ", fg=C["dim"], bg=C["panel2"])

    def _start_analysis(self):
        """Valida a entrada e dispara a consulta em thread separada."""
        value = self.entry_var.get().strip()

        if not value:
            messagebox.showwarning("Entrada vazia", "Digite um IP ou domínio antes de analisar.")
            return

        kind = classify_input(value)
        if kind == "invalid":
            messagebox.showerror(
                "Entrada inválida",
                f"'{value}' não parece ser um IP ou domínio válido.\n\n"
                "Exemplos válidos:\n  IP:      8.8.8.8\n  Domínio: google.com"
            )
            return

        # Desabilita o botão durante a consulta
        self.analyze_btn.config(state="disabled", text="⏳ ANALISANDO...")
        self._set_status(f"Consultando {kind.upper()}: {value}...")
        self._show_loading()

        # Executa a consulta em thread separada para não travar a GUI
        thread = threading.Thread(
            target=self._run_analysis,
            args=(value, kind),
            daemon=True
        )
        thread.start()

    def _run_analysis(self, value: str, kind: str):
        """
        Executa a consulta à API (roda em thread separada).

        Fluxo:
          - IP  → consulta direta à ip-api.com
          - Domínio → resolve DNS para IP, depois consulta ip-api.com
                      e enriquece o resultado com o domínio original.

        Ao terminar, agenda a atualização da GUI na thread principal.
        """
        resolved_ip = None  # IP que efetivamente foi consultado (só para domínios)

        if kind == "ip":
            # Consulta direta — nenhuma resolução DNS necessária
            result = lookup_ip(value)

        else:
            # ── Passo 1: resolver domínio → IP via DNS ──────────────
            dns = resolve_domain_to_ip(value)
            if not dns["success"]:
                # Não conseguiu resolver: devolve erro sem chamar a API
                result = {"success": False, "error": dns["error"], "data": {}}
            else:
                resolved_ip = dns["ip"]

                # ── Passo 2: consultar geolocalização do IP resolvido ─
                result = lookup_ip(resolved_ip)

                if result["success"]:
                    # Injeta domínio original e IP resolvido no payload
                    # para que _show_domain_ip_result possa exibi-los
                    result["data"]["domain"]      = value
                    result["data"]["resolved_ip"] = resolved_ip

        # ── Monta resumo para o histórico ──────────────────────────
        if result["success"]:
            data = result["data"]
            if kind == "ip":
                summary = (
                    f"{data.get('city','?')}, {data.get('country','?')} "
                    f"| {data.get('isp','?')}"
                )
            else:
                # Para domínios: guarda "dominio → IP | cidade, país | ISP"
                summary = (
                    f"{value} → {resolved_ip} | "
                    f"{data.get('city','?')}, {data.get('country','?')} "
                    f"| {data.get('isp','?')}"
                )
        else:
            summary = f"ERRO: {result['error'][:60]}"

        # ── Persiste no SQLite ──────────────────────────────────────
        # Para domínios, salva o domínio original na coluna 'value'
        # e o tipo como 'domain' para manter consistência no histórico.
        save_query(value, kind, summary, result["success"])

        # ── Atualiza GUI na thread principal (thread-safe) ──────────
        self.root.after(0, self._on_analysis_done, value, kind, result, summary)

    def _on_analysis_done(self, value: str, kind: str, result: dict, summary: str):
        """Chamado na thread principal após a consulta terminar."""
        self.analyze_btn.config(state="normal", text="▶  ANALISAR")
        self._refresh_history()

        if result["success"]:
            self._set_status(f"✔ Consulta de {kind.upper()} concluída: {value}")
            if kind == "ip":
                self._show_ip_result(result["data"])
            else:
                # Domínios agora exibem geolocalização do IP resolvido
                self._show_domain_ip_result(result["data"])
        else:
            self._set_status(f"✘ Erro ao consultar {value}")
            self._show_error(result["error"])

    # ─────────────────────────────────────────────────
    #  EXIBIÇÃO DE RESULTADOS
    # ─────────────────────────────────────────────────

    def _clear_result_frame(self):
        """Remove todos os widgets do painel de resultado."""
        for widget in self.result_frame.winfo_children():
            widget.destroy()

    def _show_welcome(self):
        """Tela inicial antes de qualquer consulta."""
        self._clear_result_frame()
        msg = tk.Frame(self.result_frame, bg=C["panel"])
        msg.pack(expand=True)

        tk.Label(msg, text="◉", font=("Courier New", 40),
                 fg=C["border"], bg=C["panel"]).pack(pady=(40, 8))
        tk.Label(msg, text="SISTEMA PRONTO",
                 font=("Courier New", 14, "bold"),
                 fg=C["dim"], bg=C["panel"]).pack()
        tk.Label(msg, text="Digite um IP ou domínio acima\ne clique em Analisar",
                 font=("Segoe UI", 10), fg=C["dim"], bg=C["panel"],
                 justify="center").pack(pady=8)

    def _show_loading(self):
        """Exibe indicador de carregamento."""
        self._clear_result_frame()
        self.result_status.config(text="consultando API...", fg=C["yellow"])
        msg = tk.Frame(self.result_frame, bg=C["panel"])
        msg.pack(expand=True)
        tk.Label(msg, text="⏳ Consultando...",
                 font=("Courier New", 14), fg=C["yellow"], bg=C["panel"]).pack(pady=60)

    def _show_error(self, error_msg: str):
        """Exibe mensagem de erro no painel de resultado."""
        self._clear_result_frame()
        self.result_status.config(text="erro", fg=C["red"])
        frame = tk.Frame(self.result_frame, bg=C["panel"])
        frame.pack(expand=True)
        tk.Label(frame, text="✘ FALHA NA CONSULTA",
                 font=("Courier New", 13, "bold"),
                 fg=C["red"], bg=C["panel"]).pack(pady=(40, 8))
        tk.Label(frame, text=error_msg,
                 font=("Segoe UI", 10), fg=C["dim"], bg=C["panel"],
                 wraplength=380, justify="center").pack(padx=20)

    def _show_ip_result(self, data: dict):
        """Exibe os cards de resultado para uma consulta de IP."""
        self._clear_result_frame()
        self.result_status.config(text=f"IP: {data['ip']}", fg=C["green"])

        # Linha 1: IP e país
        row1 = tk.Frame(self.result_frame, bg=C["panel"])
        row1.pack(fill="x", pady=(0, 6))
        row1.columnconfigure(0, weight=1)
        row1.columnconfigure(1, weight=1)

        card_ip = InfoCard(row1, "endereço ip", data["ip"],
                           value_color=C["green"])
        card_ip.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        card_country = InfoCard(row1, "país",
                                f"{data['country']}  [{data['countryCode']}]")
        card_country.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Linha 2: cidade e região
        row2 = tk.Frame(self.result_frame, bg=C["panel"])
        row2.pack(fill="x", pady=(0, 6))
        row2.columnconfigure(0, weight=1)
        row2.columnconfigure(1, weight=1)

        InfoCard(row2, "cidade", data["city"]).grid(
            row=0, column=0, sticky="ew", padx=(0, 4))
        InfoCard(row2, "região", data["region"]).grid(
            row=0, column=1, sticky="ew", padx=(4, 0))

        # Linha 3: ISP e organização
        InfoCard(self.result_frame, "provedor / isp", data["isp"]).pack(
            fill="x", pady=(0, 6))
        InfoCard(self.result_frame, "organização", data["org"]).pack(
            fill="x", pady=(0, 6))

        # Linha 4: ASN e coordenadas
        row4 = tk.Frame(self.result_frame, bg=C["panel"])
        row4.pack(fill="x", pady=(0, 6))
        row4.columnconfigure(0, weight=1)
        row4.columnconfigure(1, weight=1)

        InfoCard(row4, "asn", data["asn"], value_color=C["dim"]).grid(
            row=0, column=0, sticky="ew", padx=(0, 4))
        coords = format_coordinates(data["lat"], data["lon"])
        InfoCard(row4, "coordenadas", coords, value_color=C["dim"]).grid(
            row=0, column=1, sticky="ew", padx=(4, 0))

    def _show_domain_ip_result(self, data: dict):
        """
        Exibe resultado de domínio com DNS resolution + geolocalização de IP.

        Mostra: domínio consultado, IP resolvido, país, cidade, ISP e organização.
        O layout reutiliza os mesmos InfoCards do resultado de IP puro.
        """
        self._clear_result_frame()
        domain = data.get("domain", "—")
        ip     = data.get("resolved_ip", data.get("ip", "—"))

        self.result_status.config(text=f"DOMAIN: {domain}  →  {ip}", fg=C["purple"])

        # Linha 1: domínio e IP resolvido
        row1 = tk.Frame(self.result_frame, bg=C["panel"])
        row1.pack(fill="x", pady=(0, 6))
        row1.columnconfigure(0, weight=1)
        row1.columnconfigure(1, weight=1)

        InfoCard(row1, "domínio consultado", domain,
                 value_color=C["purple"]).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        InfoCard(row1, "ip resolvido (dns)", ip,
                 value_color=C["green"]).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Linha 2: país e cidade
        row2 = tk.Frame(self.result_frame, bg=C["panel"])
        row2.pack(fill="x", pady=(0, 6))
        row2.columnconfigure(0, weight=1)
        row2.columnconfigure(1, weight=1)

        InfoCard(row2, "país",
                 f"{data.get('country','—')}  [{data.get('countryCode','—')}]"
                 ).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        InfoCard(row2, "cidade",
                 data.get("city", "—")
                 ).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Linha 3: ISP e organização
        InfoCard(self.result_frame, "provedor / isp",
                 data.get("isp", "—")).pack(fill="x", pady=(0, 6))
        InfoCard(self.result_frame, "organização",
                 data.get("org", "—")).pack(fill="x", pady=(0, 6))

        # Linha 4: ASN e coordenadas (informações complementares)
        row4 = tk.Frame(self.result_frame, bg=C["panel"])
        row4.pack(fill="x", pady=(0, 6))
        row4.columnconfigure(0, weight=1)
        row4.columnconfigure(1, weight=1)

        InfoCard(row4, "asn", data.get("asn", "—"),
                 value_color=C["dim"]).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        coords = format_coordinates(data.get("lat", 0.0), data.get("lon", 0.0))
        InfoCard(row4, "coordenadas", coords,
                 value_color=C["dim"]).grid(row=0, column=1, sticky="ew", padx=(4, 0))

    def _show_domain_result(self, data: dict):
        """Exibe os cards de resultado para uma consulta de domínio."""
        self._clear_result_frame()
        self.result_status.config(text=f"DOMAIN: {data['domain']}", fg=C["purple"])

        InfoCard(self.result_frame, "domínio",
                 data["domain"], value_color=C["purple"]).pack(fill="x", pady=(0, 6))

        InfoCard(self.result_frame, "status rdap",
                 data["status"], value_color=C["green"]).pack(fill="x", pady=(0, 6))

        row2 = tk.Frame(self.result_frame, bg=C["panel"])
        row2.pack(fill="x", pady=(0, 6))
        row2.columnconfigure(0, weight=1)
        row2.columnconfigure(1, weight=1)

        InfoCard(row2, "registrado em",
                 data["registered"]).grid(row=0, column=0, sticky="ew", padx=(0, 4))
        InfoCard(row2, "expira em",
                 data["expiration"]).grid(row=0, column=1, sticky="ew", padx=(4, 0))

        InfoCard(self.result_frame, "nameservers",
                 data["nameservers"], value_color=C["dim"]).pack(fill="x", pady=(0, 6))

        InfoCard(self.result_frame, "handle / id",
                 data["handle"], value_color=C["dim"]).pack(fill="x", pady=(0, 6))

    # ─────────────────────────────────────────────────
    #  HISTÓRICO
    # ─────────────────────────────────────────────────

    def _refresh_history(self):
        """Recarrega o histórico da tabela a partir do banco de dados."""
        # Limpa a tabela
        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = get_history(limit=100)
        total = count_history()

        for i, row in enumerate(rows):
            tag = "even" if i % 2 == 0 else "odd"
            # Formata o horário: mostra só HH:MM:SS
            time_short = row["timestamp"][11:19] if len(row["timestamp"]) >= 19 else row["timestamp"]
            tipo = row["type"].upper()
            result_short = truncate(row["result"], 40)

            self.tree.insert("", "end",
                             values=(row["value"], tipo, time_short, result_short),
                             tags=(tag,))

        # Cores alternadas das linhas
        self.tree.tag_configure("odd",  background=C["row_odd"])
        self.tree.tag_configure("even", background=C["row_even"])

        self.history_count_label.config(text=f"{total} registro(s)")
        self.header_count.config(text=f"[ {total} consultas ]")

    def _clear_history(self):
        """Limpa todo o histórico após confirmação do usuário."""
        total = count_history()
        if total == 0:
            messagebox.showinfo("Histórico vazio", "Não há registros para limpar.")
            return

        confirm = messagebox.askyesno(
            "Limpar histórico",
            f"Tem certeza que deseja apagar todos os {total} registro(s)?\n\nEsta ação não pode ser desfeita."
        )
        if confirm:
            clear_history()
            self._refresh_history()
            self._set_status("Histórico limpo.")

    def _export_csv(self):
        """Exporta o histórico para CSV e informa o caminho ao usuário."""
        try:
            path = export_to_csv()
            messagebox.showinfo(
                "Exportação concluída",
                f"Histórico exportado com sucesso!\n\nArquivo salvo em:\n{path}"
            )
            self._set_status(f"✔ CSV exportado: {path}")
        except RuntimeError as e:
            messagebox.showwarning("Nada para exportar", str(e))
        except Exception as e:
            messagebox.showerror("Erro ao exportar", str(e))

    # ─────────────────────────────────────────────────
    #  UTILITÁRIOS
    # ─────────────────────────────────────────────────

    def _set_status(self, msg: str):
        """Atualiza a barra de status."""
        self.status_var.set(msg)


# ══════════════════════════════════════════════════════
#  PONTO DE ENTRADA
# ══════════════════════════════════════════════════════

if __name__ == "__main__":
    root = tk.Tk()
    app  = CyberThreatDashboard(root)
    root.mainloop()
