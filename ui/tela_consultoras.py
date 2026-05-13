"""
tela_consultoras.py — Tela de visualização e edição de consultoras.

Permite ao usuário:
- Visualizar todas as consultoras cadastradas
- Buscar por nome
- Editar nome_exibicao e tipo (fisica/digital)
- Salvar alterações no banco
"""

import threading
from tkinter import messagebox

import customtkinter as ctk

from core.database import SupabaseClient


class TelaConsultoras(ctk.CTkFrame):
    """Frame da tela de consultoras."""

    def __init__(self, master, db: SupabaseClient, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.consultoras = []
        self.widgets_edicao = []  # Lista de (id, entry_exibicao, combo_tipo)
        self.filtro_texto = ""

        self._criar_widgets()
        self._carregar_dados()

    def _criar_widgets(self):
        """Constrói a interface da tela de consultoras."""

        # ── Cabeçalho ──
        frame_header = ctk.CTkFrame(self, fg_color="transparent")
        frame_header.pack(fill="x", padx=20, pady=(20, 10))

        titulo = ctk.CTkLabel(
            frame_header,
            text="👥  Consultoras Cadastradas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#1a1a2e", "#e0e0e0"),
        )
        titulo.pack(side="left")

        # ── Busca ──
        frame_busca = ctk.CTkFrame(self, fg_color="transparent")
        frame_busca.pack(fill="x", padx=20, pady=(0, 10))

        self.entry_busca = ctk.CTkEntry(
            frame_busca,
            placeholder_text="🔍 Buscar por nome...",
            height=38,
            font=ctk.CTkFont(size=13),
        )
        self.entry_busca.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_busca.bind("<KeyRelease>", self._on_busca)

        btn_recarregar = ctk.CTkButton(
            frame_busca,
            text="🔄 Recarregar",
            width=120,
            height=38,
            font=ctk.CTkFont(size=13),
            fg_color=("#6366f1", "#4f46e5"),
            hover_color=("#4f46e5", "#4338ca"),
            command=self._carregar_dados,
        )
        btn_recarregar.pack(side="right")

        # ── Separador ──
        sep = ctk.CTkFrame(self, height=2, fg_color=("#ddd", "#333"))
        sep.pack(fill="x", padx=20, pady=(0, 5))

        # ── Cabeçalho da tabela ──
        frame_tabela_header = ctk.CTkFrame(self, fg_color=("#e2e8f0", "#1e293b"))
        frame_tabela_header.pack(fill="x", padx=20, pady=(5, 0))

        headers = [
            ("Nome no Sistema", 0.4),
            ("Nome de Exibição", 0.35),
            ("Tipo", 0.15),
            ("Ativo", 0.1),
        ]
        for texto, peso in headers:
            lbl = ctk.CTkLabel(
                frame_tabela_header,
                text=texto,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=("#475569", "#94a3b8"),
            )
            lbl.pack(side="left", fill="x", expand=True, pady=8, padx=10)

        # ── Área scrollável ──
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
        )
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # ── Botão Salvar ──
        frame_botoes = ctk.CTkFrame(self, fg_color="transparent")
        frame_botoes.pack(fill="x", padx=20, pady=(5, 20))

        self.label_status = ctk.CTkLabel(
            frame_botoes,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=("#16a34a", "#4ade80"),
        )
        self.label_status.pack(side="left")

        self.btn_salvar = ctk.CTkButton(
            frame_botoes,
            text="💾 Salvar Alterações",
            width=200,
            height=42,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#16a34a", "#15803d"),
            hover_color=("#15803d", "#166534"),
            command=self._salvar_alteracoes,
        )
        self.btn_salvar.pack(side="right")

    def _carregar_dados(self):
        """Carrega consultoras do banco."""
        self.label_status.configure(text="Carregando...", text_color=("#6366f1", "#818cf8"))

        def _fetch():
            try:
                self.consultoras = self.db.listar_consultoras()
                self.after(0, self._renderizar_tabela)
                self.after(0, lambda: self.label_status.configure(
                    text=f"{len(self.consultoras)} consultoras carregadas",
                    text_color=("#16a34a", "#4ade80"),
                ))
            except Exception as e:
                self.after(0, lambda: self.label_status.configure(
                    text=f"Erro: {str(e)}",
                    text_color=("#dc2626", "#ef4444"),
                ))

        threading.Thread(target=_fetch, daemon=True).start()

    def _renderizar_tabela(self):
        """Renderiza a tabela de consultoras com filtro aplicado."""
        # Limpa tabela anterior
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        self.widgets_edicao.clear()

        filtro = self.filtro_texto.lower()

        for i, c in enumerate(self.consultoras):
            nome_sistema = c.get("nome_sistema", "")
            nome_exibicao = c.get("nome_exibicao", "")

            # Aplica filtro
            if filtro and filtro not in nome_sistema.lower() and filtro not in nome_exibicao.lower():
                continue

            # Cor alternada
            cor_bg = ("#f8fafc", "#1e293b") if i % 2 == 0 else ("#f1f5f9", "#0f172a")

            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color=cor_bg, corner_radius=4)
            row_frame.pack(fill="x", pady=1)

            # Nome no sistema (somente leitura)
            lbl_nome = ctk.CTkLabel(
                row_frame,
                text=nome_sistema,
                font=ctk.CTkFont(size=12),
                anchor="w",
                wraplength=250,
            )
            lbl_nome.pack(side="left", fill="x", expand=True, padx=10, pady=6)

            # Nome de exibição (editável)
            entry_exibicao = ctk.CTkEntry(
                row_frame,
                font=ctk.CTkFont(size=12),
                height=32,
                width=200,
            )
            entry_exibicao.insert(0, nome_exibicao)
            entry_exibicao.pack(side="left", padx=10, pady=6)

            # Tipo (combo)
            tipo_atual = c.get("tipo", "fisica")
            combo_tipo = ctk.CTkComboBox(
                row_frame,
                values=["fisica", "digital"],
                font=ctk.CTkFont(size=12),
                height=32,
                width=120,
                state="readonly",
            )
            combo_tipo.set(tipo_atual)
            combo_tipo.pack(side="left", padx=10, pady=6)

            # Ativo (switch)
            ativo = c.get("ativo", True)
            switch_ativo = ctk.CTkSwitch(
                row_frame,
                text="",
                width=50,
                onvalue=True,
                offvalue=False,
            )
            if ativo:
                switch_ativo.select()
            else:
                switch_ativo.deselect()
            switch_ativo.pack(side="left", padx=10, pady=6)

            self.widgets_edicao.append((c["id"], entry_exibicao, combo_tipo, switch_ativo, c))

    def _on_busca(self, event=None):
        """Filtra a tabela conforme texto digitado."""
        self.filtro_texto = self.entry_busca.get()
        self._renderizar_tabela()

    def _salvar_alteracoes(self):
        """Salva todas as alterações feitas na tabela."""
        self.btn_salvar.configure(state="disabled", text="⏳ Salvando...")
        self.label_status.configure(text="Salvando...", text_color=("#f59e0b", "#fbbf24"))

        def _save():
            alterados = 0
            erros = 0

            for cid, entry, combo, switch, original in self.widgets_edicao:
                novo_nome = entry.get().strip()
                novo_tipo = combo.get()
                novo_ativo = switch.get()

                # Verifica se houve alteração
                mudou = (
                    novo_nome != original.get("nome_exibicao", "")
                    or novo_tipo != original.get("tipo", "fisica")
                    or bool(novo_ativo) != original.get("ativo", True)
                )

                if not mudou:
                    continue

                try:
                    self.db.atualizar_consultora(cid, {
                        "nome_exibicao": novo_nome,
                        "tipo": novo_tipo,
                        "ativo": bool(novo_ativo),
                    })
                    alterados += 1
                except Exception as e:
                    erros += 1

            # Atualiza UI
            self.after(0, lambda: self.btn_salvar.configure(
                state="normal", text="💾 Salvar Alterações"
            ))

            if erros > 0:
                self.after(0, lambda: self.label_status.configure(
                    text=f"{alterados} alterações salvas, {erros} erros",
                    text_color=("#f59e0b", "#fbbf24"),
                ))
            elif alterados > 0:
                self.after(0, lambda: self.label_status.configure(
                    text=f"✅ {alterados} alterações salvas com sucesso!",
                    text_color=("#16a34a", "#4ade80"),
                ))
                # Recarrega dados para refletir alterações
                self.after(100, self._carregar_dados)
            else:
                self.after(0, lambda: self.label_status.configure(
                    text="Nenhuma alteração detectada.",
                    text_color=("#6b7280", "#9ca3af"),
                ))

        threading.Thread(target=_save, daemon=True).start()
