"""
main.py — Ponto de entrada do app dashboti.

Inicializa a interface gráfica com CustomTkinter, carrega a configuração
do banco e gerencia a navegação entre as telas.
"""

import os
import sys
import json

import customtkinter as ctk

from core.database import SupabaseClient
from ui.tela_principal import TelaPrincipal
from ui.tela_consultoras import TelaConsultoras
from ui.tela_metas import TelaMetas
from ui.tela_lojas import TelaLojas


class App(ctk.CTk):
    """Janela principal do dashboti."""

    # Paleta de cores
    COR_SIDEBAR = ("#0f172a", "#0f172a")
    COR_SIDEBAR_BTN = ("#1e293b", "#1e293b")
    COR_SIDEBAR_BTN_HOVER = ("#334155", "#334155")
    COR_SIDEBAR_BTN_ATIVO = ("#3b82f6", "#2563eb")
    COR_FUNDO = ("#f1f5f9", "#0a0a0f")

    def __init__(self):
        super().__init__()

        # ── Configuração da janela ──
        self.title("dashboti — Dashboard Comercial")
        self.geometry("1100x720")
        self.minsize(900, 600)

        # Aparência
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # ── Carrega config.json ──
        self.db = self._inicializar_banco()

        if self.db is None:
            return

        # ── Layout principal ──
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._criar_sidebar()
        self._criar_area_conteudo()

        # Exibe tela principal por padrão
        self._mostrar_tela("principal")

    def _encontrar_config(self) -> str:
        """Encontra o config.json — busca ao lado do .exe ou do script."""
        # Quando empacotado com PyInstaller
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))

        config_path = os.path.join(base_dir, "config.json")

        if os.path.exists(config_path):
            return config_path

        return None

    def _inicializar_banco(self) -> SupabaseClient | None:
        """Tenta inicializar a conexão com o banco."""
        config_path = self._encontrar_config()

        if not config_path:
            self._mostrar_erro_config()
            return None

        try:
            db = SupabaseClient(config_path)

            # Testa conexão
            if not db.testar_conexao():
                self._mostrar_erro_conexao()
                return None

            return db

        except FileNotFoundError as e:
            self._mostrar_erro_config()
            return None
        except Exception as e:
            self._mostrar_erro_generico(str(e))
            return None

    def _mostrar_erro_config(self):
        """Exibe mensagem de erro quando config.json não é encontrado."""
        frame = ctk.CTkFrame(self, fg_color=("#f1f5f9", "#0a0a0f"))
        frame.pack(fill="both", expand=True)

        icon = ctk.CTkLabel(frame, text="⚠️", font=ctk.CTkFont(size=64))
        icon.pack(pady=(80, 10))

        titulo = ctk.CTkLabel(
            frame,
            text="Arquivo de configuração não encontrado",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#dc2626", "#ef4444"),
        )
        titulo.pack(pady=(0, 10))

        msg = ctk.CTkLabel(
            frame,
            text=(
                "O arquivo config.json não foi encontrado na pasta do app.\n\n"
                "Esse arquivo contém as credenciais do banco de dados e deve\n"
                "estar na mesma pasta do executável.\n\n"
                "Se você acabou de instalar, solicite o config.json ao responsável."
            ),
            font=ctk.CTkFont(size=14),
            text_color=("#6b7280", "#9ca3af"),
            justify="center",
        )
        msg.pack(pady=10)

    def _mostrar_erro_conexao(self):
        """Exibe mensagem de erro de conexão."""
        frame = ctk.CTkFrame(self, fg_color=("#f1f5f9", "#0a0a0f"))
        frame.pack(fill="both", expand=True)

        icon = ctk.CTkLabel(frame, text="🔌", font=ctk.CTkFont(size=64))
        icon.pack(pady=(80, 10))

        titulo = ctk.CTkLabel(
            frame,
            text="Erro de conexão com o banco de dados",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#dc2626", "#ef4444"),
        )
        titulo.pack(pady=(0, 10))

        msg = ctk.CTkLabel(
            frame,
            text=(
                "Não foi possível conectar ao banco de dados Supabase.\n\n"
                "Verifique:\n"
                "• Sua conexão com a internet\n"
                "• Se as credenciais no config.json estão corretas\n"
                "• Se o banco está ativo no Supabase"
            ),
            font=ctk.CTkFont(size=14),
            text_color=("#6b7280", "#9ca3af"),
            justify="center",
        )
        msg.pack(pady=10)

    def _mostrar_erro_generico(self, erro: str):
        """Exibe mensagem de erro genérico."""
        frame = ctk.CTkFrame(self, fg_color=("#f1f5f9", "#0a0a0f"))
        frame.pack(fill="both", expand=True)

        icon = ctk.CTkLabel(frame, text="❌", font=ctk.CTkFont(size=64))
        icon.pack(pady=(80, 10))

        titulo = ctk.CTkLabel(
            frame,
            text="Erro na inicialização",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#dc2626", "#ef4444"),
        )
        titulo.pack(pady=(0, 10))

        msg = ctk.CTkLabel(
            frame,
            text=f"Erro: {erro}",
            font=ctk.CTkFont(size=14),
            text_color=("#6b7280", "#9ca3af"),
            wraplength=500,
        )
        msg.pack(pady=10)

    def _criar_sidebar(self):
        """Cria a barra lateral de navegação."""
        self.sidebar = ctk.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color=self.COR_SIDEBAR,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Logo / Título
        frame_logo = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        frame_logo.pack(fill="x", padx=15, pady=(20, 5))

        logo_label = ctk.CTkLabel(
            frame_logo,
            text="dashboti",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color="#60a5fa",
        )
        logo_label.pack(anchor="w")

        # Nome do cliente
        if self.db:
            cliente_label = ctk.CTkLabel(
                frame_logo,
                text=self.db.cliente,
                font=ctk.CTkFont(size=12),
                text_color="#64748b",
            )
            cliente_label.pack(anchor="w", pady=(0, 0))

        sep = ctk.CTkFrame(self.sidebar, height=1, fg_color="#1e293b")
        sep.pack(fill="x", padx=15, pady=(15, 15))

        # ── Botões de navegação ──
        self.botoes_nav = {}
        itens_menu = [
            ("principal", "📊  Vendas", "Upload de planilha de vendas"),
            ("consultoras", "👥  Consultoras", "Gerenciar consultoras"),
            ("metas", "🎯  Metas", "Upload de metas"),
            ("lojas", "🏪  Lojas", "Visualizar lojas"),
        ]

        for nome, texto, tooltip in itens_menu:
            btn = ctk.CTkButton(
                self.sidebar,
                text=texto,
                font=ctk.CTkFont(size=14),
                height=42,
                anchor="w",
                fg_color="transparent",
                text_color="#cbd5e1",
                hover_color=self.COR_SIDEBAR_BTN_HOVER,
                corner_radius=8,
                command=lambda n=nome: self._mostrar_tela(n),
            )
            btn.pack(fill="x", padx=10, pady=2)
            self.botoes_nav[nome] = btn

        # ── Rodapé da sidebar ──
        frame_rodape = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        frame_rodape.pack(side="bottom", fill="x", padx=15, pady=15)

        versao_label = ctk.CTkLabel(
            frame_rodape,
            text="v1.0.0",
            font=ctk.CTkFont(size=11),
            text_color="#475569",
        )
        versao_label.pack(anchor="w")

        # Switch de tema
        self.switch_tema = ctk.CTkSwitch(
            frame_rodape,
            text="Modo escuro",
            font=ctk.CTkFont(size=11),
            text_color="#64748b",
            command=self._alternar_tema,
            onvalue="dark",
            offvalue="light",
        )
        self.switch_tema.select()  # Começa no dark mode
        self.switch_tema.pack(anchor="w", pady=(10, 0))

    def _criar_area_conteudo(self):
        """Cria a área principal de conteúdo."""
        self.container = ctk.CTkFrame(
            self,
            fg_color=self.COR_FUNDO,
            corner_radius=0,
        )
        self.container.grid(row=0, column=1, sticky="nsew")

        # Cria todas as telas (instanciadas uma vez)
        self.telas = {
            "principal": TelaPrincipal(self.container, db=self.db, fg_color="transparent"),
            "consultoras": TelaConsultoras(self.container, db=self.db, fg_color="transparent"),
            "metas": TelaMetas(self.container, db=self.db, fg_color="transparent"),
            "lojas": TelaLojas(self.container, db=self.db, fg_color="transparent"),
        }

    def _mostrar_tela(self, nome: str):
        """Mostra a tela selecionada e oculta as demais."""
        # Atualiza botões
        for btn_nome, btn in self.botoes_nav.items():
            if btn_nome == nome:
                btn.configure(
                    fg_color=self.COR_SIDEBAR_BTN_ATIVO,
                    text_color="white",
                )
            else:
                btn.configure(
                    fg_color="transparent",
                    text_color="#cbd5e1",
                )

        # Oculta todas as telas e mostra a selecionada
        for tela_nome, tela in self.telas.items():
            if tela_nome == nome:
                tela.pack(fill="both", expand=True)
            else:
                tela.pack_forget()

    def _alternar_tema(self):
        """Alterna entre modo claro e escuro."""
        modo = self.switch_tema.get()
        ctk.set_appearance_mode(modo)

    def on_closing(self):
        """Handler de fechamento da janela."""
        if self.db:
            self.db.fechar()
        self.destroy()


def main():
    """Função principal — ponto de entrada do app."""
    app = App()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()
