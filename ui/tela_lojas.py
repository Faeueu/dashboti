"""
tela_lojas.py — Tela de visualização das lojas cadastradas.

Exibe as lojas pré-cadastradas no banco com seus dados.
Edição pontual é rara mas disponível.
"""

import threading

import customtkinter as ctk

from core.database import SupabaseClient


class TelaLojas(ctk.CTkFrame):
    """Frame da tela de lojas."""

    def __init__(self, master, db: SupabaseClient, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.lojas = []

        self._criar_widgets()
        self._carregar_dados()

    def _criar_widgets(self):
        """Constrói a interface da tela de lojas."""

        # ── Cabeçalho ──
        frame_header = ctk.CTkFrame(self, fg_color="transparent")
        frame_header.pack(fill="x", padx=20, pady=(20, 10))

        titulo = ctk.CTkLabel(
            frame_header,
            text="🏪  Lojas Cadastradas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#1a1a2e", "#e0e0e0"),
        )
        titulo.pack(side="left")

        btn_recarregar = ctk.CTkButton(
            frame_header,
            text="🔄 Recarregar",
            width=120,
            height=38,
            font=ctk.CTkFont(size=13),
            fg_color=("#6366f1", "#4f46e5"),
            hover_color=("#4f46e5", "#4338ca"),
            command=self._carregar_dados,
        )
        btn_recarregar.pack(side="right")

        subtitulo = ctk.CTkLabel(
            self,
            text="Lojas pré-cadastradas no sistema. O cadastro de novas lojas é feito pelo administrador.",
            font=ctk.CTkFont(size=13),
            text_color=("#555", "#aaa"),
        )
        subtitulo.pack(pady=(0, 10), padx=20, anchor="w")

        sep = ctk.CTkFrame(self, height=2, fg_color=("#ddd", "#333"))
        sep.pack(fill="x", padx=20, pady=(0, 5))

        # ── Cabeçalho da tabela ──
        frame_tabela_header = ctk.CTkFrame(self, fg_color=("#e2e8f0", "#1e293b"))
        frame_tabela_header.pack(fill="x", padx=20, pady=(5, 0))

        headers = [
            ("Código PDV", 0.15),
            ("Nome", 0.35),
            ("Sigla Cidade", 0.2),
            ("Status", 0.15),
            ("Cadastrado em", 0.15),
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

        # ── Status ──
        self.label_status = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=("#16a34a", "#4ade80"),
        )
        self.label_status.pack(pady=(5, 20))

    def _carregar_dados(self):
        """Carrega lojas do banco."""
        self.label_status.configure(text="Carregando...", text_color=("#6366f1", "#818cf8"))

        def _fetch():
            try:
                self.lojas = self.db.listar_lojas(apenas_ativas=False)
                self.after(0, self._renderizar_tabela)
                self.after(0, lambda: self.label_status.configure(
                    text=f"✅ {len(self.lojas)} lojas carregadas",
                    text_color=("#16a34a", "#4ade80"),
                ))
            except Exception as e:
                self.after(0, lambda: self.label_status.configure(
                    text=f"❌ Erro ao carregar lojas: {str(e)}",
                    text_color=("#dc2626", "#ef4444"),
                ))

        threading.Thread(target=_fetch, daemon=True).start()

    def _renderizar_tabela(self):
        """Renderiza a tabela de lojas."""
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        if not self.lojas:
            lbl_vazio = ctk.CTkLabel(
                self.scroll_frame,
                text="Nenhuma loja cadastrada.\nAs lojas são pré-cadastradas pelo administrador do sistema.",
                font=ctk.CTkFont(size=14),
                text_color=("#9ca3af", "#6b7280"),
                justify="center",
            )
            lbl_vazio.pack(pady=40)
            return

        for i, loja in enumerate(self.lojas):
            cor_bg = ("#f8fafc", "#1e293b") if i % 2 == 0 else ("#f1f5f9", "#0f172a")

            row_frame = ctk.CTkFrame(self.scroll_frame, fg_color=cor_bg, corner_radius=4)
            row_frame.pack(fill="x", pady=1)

            # Código PDV
            lbl_codigo = ctk.CTkLabel(
                row_frame,
                text=str(loja.get("codigo", "")),
                font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
                text_color=("#3b82f6", "#60a5fa"),
            )
            lbl_codigo.pack(side="left", fill="x", expand=True, padx=10, pady=8)

            # Nome
            lbl_nome = ctk.CTkLabel(
                row_frame,
                text=loja.get("nome", ""),
                font=ctk.CTkFont(size=13),
            )
            lbl_nome.pack(side="left", fill="x", expand=True, padx=10, pady=8)

            # Sigla cidade
            lbl_sigla = ctk.CTkLabel(
                row_frame,
                text=loja.get("sigla_cidade", ""),
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=("#8b5cf6", "#a78bfa"),
            )
            lbl_sigla.pack(side="left", fill="x", expand=True, padx=10, pady=8)

            # Status
            ativo = loja.get("ativo", True)
            status_texto = "✅ Ativa" if ativo else "⛔ Inativa"
            status_cor = ("#16a34a", "#4ade80") if ativo else ("#dc2626", "#ef4444")
            lbl_status = ctk.CTkLabel(
                row_frame,
                text=status_texto,
                font=ctk.CTkFont(size=12),
                text_color=status_cor,
            )
            lbl_status.pack(side="left", fill="x", expand=True, padx=10, pady=8)

            # Data de criação
            criado = loja.get("criado_em", "")
            if criado:
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(criado.replace("Z", "+00:00"))
                    criado = dt.strftime("%d/%m/%Y")
                except Exception:
                    criado = str(criado)[:10]

            lbl_data = ctk.CTkLabel(
                row_frame,
                text=criado,
                font=ctk.CTkFont(size=12),
                text_color=("#6b7280", "#9ca3af"),
            )
            lbl_data.pack(side="left", fill="x", expand=True, padx=10, pady=8)
