"""
tela_metas.py — Tela de upload de planilha de metas.

Feature em construção. Exibe interface preparada para quando
a planilha modelo de metas estiver finalizada.
"""

import os
import threading
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from core.database import SupabaseClient


class TelaMetas(ctk.CTkFrame):
    """Frame da tela de upload de metas."""

    def __init__(self, master, db: SupabaseClient, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db

        self._criar_widgets()

    def _criar_widgets(self):
        """Constrói a interface da tela de metas."""

        # ── Título ──
        titulo = ctk.CTkLabel(
            self,
            text="🎯  Upload de Metas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#1a1a2e", "#e0e0e0"),
        )
        titulo.pack(pady=(20, 5), padx=20, anchor="w")

        subtitulo = ctk.CTkLabel(
            self,
            text="Envie a planilha de metas mensais preenchida pelo gestor comercial.",
            font=ctk.CTkFont(size=13),
            text_color=("#555", "#aaa"),
        )
        subtitulo.pack(pady=(0, 15), padx=20, anchor="w")

        sep = ctk.CTkFrame(self, height=2, fg_color=("#ddd", "#333"))
        sep.pack(fill="x", padx=20, pady=(0, 15))

        # ── Aviso de feature em construção ──
        frame_aviso = ctk.CTkFrame(
            self,
            fg_color=("#fef3c7", "#422006"),
            corner_radius=12,
            border_width=1,
            border_color=("#fbbf24", "#92400e"),
        )
        frame_aviso.pack(fill="x", padx=20, pady=10)

        aviso_icon = ctk.CTkLabel(
            frame_aviso,
            text="🚧",
            font=ctk.CTkFont(size=32),
        )
        aviso_icon.pack(pady=(15, 5))

        aviso_titulo = ctk.CTkLabel(
            frame_aviso,
            text="Feature em Desenvolvimento",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=("#92400e", "#fbbf24"),
        )
        aviso_titulo.pack(pady=(0, 5))

        aviso_texto = ctk.CTkLabel(
            frame_aviso,
            text="A planilha modelo de metas ainda está sendo finalizada.\n"
                 "Esta funcionalidade será habilitada em uma próxima versão.",
            font=ctk.CTkFont(size=13),
            text_color=("#78350f", "#fcd34d"),
            justify="center",
        )
        aviso_texto.pack(pady=(0, 15), padx=20)

        # ── Seleção de arquivo (desabilitado) ──
        frame_arquivo = ctk.CTkFrame(self, fg_color="transparent")
        frame_arquivo.pack(fill="x", padx=20, pady=(15, 10))

        label_arquivo = ctk.CTkLabel(
            frame_arquivo,
            text="Planilha de metas:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=("#9ca3af", "#4b5563"),
        )
        label_arquivo.pack(anchor="w", pady=(0, 5))

        frame_input = ctk.CTkFrame(frame_arquivo, fg_color="transparent")
        frame_input.pack(fill="x")

        self.entry_arquivo = ctk.CTkEntry(
            frame_input,
            placeholder_text="Nenhum arquivo selecionado...",
            height=40,
            font=ctk.CTkFont(size=13),
            state="disabled",
        )
        self.entry_arquivo.pack(side="left", fill="x", expand=True, padx=(0, 10))

        btn_selecionar = ctk.CTkButton(
            frame_input,
            text="📁 Selecionar",
            width=130,
            height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=("#9ca3af", "#4b5563"),
            state="disabled",
        )
        btn_selecionar.pack(side="right")

        # Botão desabilitado
        self.btn_processar = ctk.CTkButton(
            self,
            text="⚡ Processar Metas",
            width=250,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#9ca3af", "#4b5563"),
            state="disabled",
        )
        self.btn_processar.pack(pady=15)

        # ── Informações do formato esperado ──
        frame_formato = ctk.CTkFrame(
            self,
            fg_color=("#f1f5f9", "#1e293b"),
            corner_radius=12,
        )
        frame_formato.pack(fill="x", padx=20, pady=(10, 20))

        lbl_formato_titulo = ctk.CTkLabel(
            frame_formato,
            text="📝 Formato esperado da planilha de metas:",
            font=ctk.CTkFont(size=13, weight="bold"),
        )
        lbl_formato_titulo.pack(anchor="w", padx=15, pady=(10, 5))

        colunas = [
            "nome_sistema  →  Nome exato da consultora no sistema",
            "codigo_loja   →  Código PDV da loja",
            "mes           →  Número do mês (1 a 12)",
            "ano           →  Ano de referência (ex: 2026)",
            "meta_receita  →  Valor em reais",
            "meta_atendimentos → Quantidade",
        ]

        for col in colunas:
            lbl = ctk.CTkLabel(
                frame_formato,
                text=f"  •  {col}",
                font=ctk.CTkFont(family="Consolas", size=11),
                text_color=("#64748b", "#94a3b8"),
                anchor="w",
            )
            lbl.pack(anchor="w", padx=15, pady=1)

        # Espaçamento final
        ctk.CTkLabel(frame_formato, text="").pack(pady=5)
