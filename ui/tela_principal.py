"""
tela_principal.py — Tela de upload de planilha de vendas.

Tela principal do app onde o usuário seleciona o arquivo .xlsx,
visualiza a data detectada automaticamente, e processa o envio
dos dados para o banco Supabase.
"""

import os
import threading
from datetime import datetime
from tkinter import filedialog

import customtkinter as ctk

from core.parser import (
    extrair_data_da_planilha,
    extrair_data_formatada_br,
    ler_aba_consultor,
    validar_planilha,
)
from core.validador import validar_linha_realizado
from core.database import SupabaseClient


class TelaPrincipal(ctk.CTkFrame):
    """Frame da tela principal de upload de planilha."""

    def __init__(self, master, db: SupabaseClient, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db
        self.caminho_arquivo = None
        self.data_detectada = None

        self._criar_widgets()

    def _criar_widgets(self):
        """Constrói toda a interface da tela principal."""

        # ── Título ──
        titulo = ctk.CTkLabel(
            self,
            text="📊  Upload de Planilha de Vendas",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=("#1a1a2e", "#e0e0e0"),
        )
        titulo.pack(pady=(20, 5), padx=20, anchor="w")

        subtitulo = ctk.CTkLabel(
            self,
            text="Selecione a planilha exportada do sistema para processar e enviar ao banco.",
            font=ctk.CTkFont(size=13),
            text_color=("#555", "#aaa"),
        )
        subtitulo.pack(pady=(0, 15), padx=20, anchor="w")

        # ── Separador ──
        sep = ctk.CTkFrame(self, height=2, fg_color=("#ddd", "#333"))
        sep.pack(fill="x", padx=20, pady=(0, 15))

        # ── Seleção de arquivo ──
        frame_arquivo = ctk.CTkFrame(self, fg_color="transparent")
        frame_arquivo.pack(fill="x", padx=20, pady=(0, 10))

        label_arquivo = ctk.CTkLabel(
            frame_arquivo,
            text="Planilha de vendas:",
            font=ctk.CTkFont(size=14, weight="bold"),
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
            fg_color=("#3b82f6", "#2563eb"),
            hover_color=("#2563eb", "#1d4ed8"),
            command=self._selecionar_arquivo,
        )
        btn_selecionar.pack(side="right")

        # ── Data detectada ──
        frame_data = ctk.CTkFrame(self, fg_color="transparent")
        frame_data.pack(fill="x", padx=20, pady=(5, 10))

        label_data = ctk.CTkLabel(
            frame_data,
            text="Data detectada automaticamente:",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        label_data.pack(anchor="w", pady=(0, 5))

        self.label_data_valor = ctk.CTkLabel(
            frame_data,
            text="—",
            font=ctk.CTkFont(size=16),
            text_color=("#16a34a", "#4ade80"),
        )
        self.label_data_valor.pack(anchor="w")

        # ── Botão Processar ──
        self.btn_processar = ctk.CTkButton(
            self,
            text="⚡ Processar e Enviar",
            width=250,
            height=45,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#16a34a", "#15803d"),
            hover_color=("#15803d", "#166534"),
            command=self._processar,
            state="disabled",
        )
        self.btn_processar.pack(pady=15)

        # ── Área de Log ──
        frame_log = ctk.CTkFrame(self, fg_color="transparent")
        frame_log.pack(fill="both", expand=True, padx=20, pady=(5, 20))

        label_log = ctk.CTkLabel(
            frame_log,
            text="📋 Log de Processamento",
            font=ctk.CTkFont(size=14, weight="bold"),
        )
        label_log.pack(anchor="w", pady=(0, 5))

        self.textbox_log = ctk.CTkTextbox(
            frame_log,
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color=("#f8fafc", "#0f172a"),
            text_color=("#334155", "#cbd5e1"),
            border_width=1,
            border_color=("#e2e8f0", "#334155"),
            corner_radius=8,
        )
        self.textbox_log.pack(fill="both", expand=True)
        self.textbox_log.configure(state="disabled")

    def _log(self, mensagem: str, tipo: str = "info"):
        """Adiciona mensagem ao log com ícone de status."""
        icones = {
            "info": "ℹ️",
            "ok": "✅",
            "erro": "❌",
            "aviso": "⚠️",
            "novo": "🆕",
        }
        icone = icones.get(tipo, "•")
        timestamp = datetime.now().strftime("%H:%M:%S")

        self.textbox_log.configure(state="normal")
        self.textbox_log.insert("end", f"[{timestamp}] {icone} {mensagem}\n")
        self.textbox_log.see("end")
        self.textbox_log.configure(state="disabled")

    def _limpar_log(self):
        """Limpa todo o conteúdo do log."""
        self.textbox_log.configure(state="normal")
        self.textbox_log.delete("1.0", "end")
        self.textbox_log.configure(state="disabled")

    def _selecionar_arquivo(self):
        """Abre diálogo para selecionar a planilha."""
        caminho = filedialog.askopenfilename(
            title="Selecionar planilha de vendas",
            filetypes=[("Planilhas Excel", "*.xlsx"), ("Todos os arquivos", "*.*")],
        )

        if not caminho:
            return

        self.caminho_arquivo = caminho
        nome_arquivo = os.path.basename(caminho)

        # Atualiza campo
        self.entry_arquivo.configure(state="normal")
        self.entry_arquivo.delete(0, "end")
        self.entry_arquivo.insert(0, nome_arquivo)
        self.entry_arquivo.configure(state="disabled")

        self._limpar_log()
        self._log(f"Arquivo selecionado: {nome_arquivo}")

        # Valida a planilha
        resultado = validar_planilha(caminho)

        if resultado["valido"]:
            self.data_detectada = resultado["data"]
            self.label_data_valor.configure(
                text=f"📅  {resultado['data_br']}",
                text_color=("#16a34a", "#4ade80"),
            )
            self._log(f"Data extraída: {resultado['data_br']}", "ok")
            self._log(f"{resultado['total_linhas']} linhas de dados encontradas", "ok")
            self.btn_processar.configure(state="normal")
        else:
            self.data_detectada = None
            self.label_data_valor.configure(
                text="⚠️ Não detectada",
                text_color=("#dc2626", "#ef4444"),
            )
            self._log(resultado["mensagem"], "erro")
            self.btn_processar.configure(state="disabled")

    def _processar(self):
        """Inicia o processamento em thread separada para não travar a UI."""
        self.btn_processar.configure(state="disabled", text="⏳ Processando...")
        thread = threading.Thread(target=self._executar_processamento, daemon=True)
        thread.start()

    def _executar_processamento(self):
        """Lógica principal de processamento da planilha."""
        try:
            self._log("Iniciando processamento...", "info")

            # 1. Ler dados
            df = ler_aba_consultor(self.caminho_arquivo)
            data_iso = self.data_detectada

            self._log(f"Processando {len(df)} linhas para a data {data_iso}...", "info")

            # 2. Cache de lojas e consultoras para evitar queries repetidas
            cache_lojas = {}
            cache_consultoras = {}

            # Pré-carrega lojas
            lojas = self.db.listar_lojas(apenas_ativas=False)
            for loja in lojas:
                cache_lojas[str(loja["codigo"])] = loja

            # Pré-carrega consultoras
            consultoras = self.db.listar_consultoras()
            for c in consultoras:
                cache_consultoras[c["nome_sistema"]] = c

            # 3. Processar cada linha
            registros_para_enviar = []
            novas_consultoras = []
            erros = []
            lojas_nao_encontradas = set()

            for idx, row in df.iterrows():
                nome = row["nome_sistema"]
                codigo = str(row["codigo_loja"])
                receita = float(row["receita"])
                atendimentos = int(row["atendimentos"])

                # Validação
                valido, erros_val = validar_linha_realizado(row.to_dict())
                if not valido:
                    erros.append(f"Linha {idx + 1}: {', '.join(erros_val)}")
                    continue

                # Buscar loja
                loja = cache_lojas.get(codigo)
                if not loja:
                    if codigo not in lojas_nao_encontradas:
                        lojas_nao_encontradas.add(codigo)
                        self._log(f"Loja não encontrada: PDV {codigo}", "erro")
                    erros.append(f"Loja PDV {codigo} não cadastrada")
                    continue

                # Buscar/criar consultora
                consultora = cache_consultoras.get(nome)
                if not consultora:
                    try:
                        consultora = self.db.criar_consultora(nome)
                        cache_consultoras[nome] = consultora
                        novas_consultoras.append(nome)
                        self._log(f"Nova consultora criada: {nome}", "novo")
                    except Exception as e:
                        erros.append(f"Erro ao criar consultora '{nome}': {str(e)}")
                        continue

                # Monta registro
                registro = {
                    "consultora_id": consultora["id"],
                    "loja_id": loja["id"],
                    "data": data_iso,
                    "receita": receita,
                    "atendimentos": atendimentos,
                    "atualizado_em": datetime.now().isoformat(),
                }
                registros_para_enviar.append(registro)

            # 4. Enviar em batch
            if registros_para_enviar:
                self._log(f"Enviando {len(registros_para_enviar)} registros ao banco...", "info")
                try:
                    resultado = self.db.upsert_realizados_batch(registros_para_enviar)
                    self._log(
                        f"{len(registros_para_enviar)} registros enviados com sucesso!",
                        "ok",
                    )
                except Exception as e:
                    self._log(f"Erro ao enviar registros: {str(e)}", "erro")

            # 5. Resumo
            self._log("─" * 50, "info")
            self._log(f"RESUMO DO PROCESSAMENTO:", "info")
            self._log(f"  Total de linhas: {len(df)}", "info")
            self._log(f"  Registros enviados: {len(registros_para_enviar)}", "ok")

            if novas_consultoras:
                self._log(f"  Consultoras novas: {len(novas_consultoras)}", "novo")
                for nome in novas_consultoras:
                    self._log(f"    → {nome}", "novo")

            if erros:
                self._log(f"  Erros: {len(erros)}", "erro")
                for erro in erros[:10]:  # Limita a 10 erros no log
                    self._log(f"    → {erro}", "erro")
                if len(erros) > 10:
                    self._log(f"    ... e mais {len(erros) - 10} erros", "erro")

            self._log("─" * 50, "info")
            self._log("Processamento concluído!", "ok")

        except Exception as e:
            self._log(f"Erro fatal no processamento: {str(e)}", "erro")

        finally:
            self.btn_processar.configure(state="normal", text="⚡ Processar e Enviar")
