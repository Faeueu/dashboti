"""
database.py — Conexão e operações no Supabase via REST API (PostgREST).

Usa httpx diretamente em vez do supabase-py para evitar dependência
pesada do pyiceberg que exige C++ Build Tools no Windows.
"""

import json
import os
import httpx


class SupabaseClient:
    """Cliente leve para o Supabase via REST API (PostgREST)."""

    def __init__(self, config_path: str = None):
        """
        Inicializa o cliente lendo config.json.

        Args:
            config_path: Caminho para o config.json. Se None, usa o diretório
                         do executável / script.
        """
        if config_path is None:
            # Quando rodando como .exe, sys._MEIPASS aponta para o temp dir,
            # mas o config.json fica ao lado do .exe
            base_dir = os.path.dirname(os.path.abspath(__file__))
            # Sobe um nível (de /core para /)
            base_dir = os.path.dirname(base_dir)
            config_path = os.path.join(base_dir, "config.json")

        if not os.path.exists(config_path):
            raise FileNotFoundError(
                f"Arquivo de configuração não encontrado: {config_path}\n"
                "Certifique-se de que o config.json está na mesma pasta do app."
            )

        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)

        self.url = config["supabase_url"].rstrip("/")
        self.key = config["supabase_key"]
        self.cliente = config.get("cliente", "")
        self.rest_url = f"{self.url}/rest/v1"

        self._headers = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

        self._client = httpx.Client(
            base_url=self.rest_url,
            headers=self._headers,
            timeout=30.0,
        )

    # ──────────────────────────────────────────────
    # Lojas
    # ──────────────────────────────────────────────

    def listar_lojas(self, apenas_ativas: bool = True) -> list[dict]:
        """Retorna todas as lojas cadastradas."""
        params = {"select": "*", "order": "nome.asc"}
        if apenas_ativas:
            params["ativo"] = "eq.true"
        resp = self._client.get("/lojas", params=params)
        resp.raise_for_status()
        return resp.json()

    def buscar_loja_por_codigo(self, codigo: str) -> dict | None:
        """Busca uma loja pelo código do PDV."""
        resp = self._client.get(
            "/lojas",
            params={"select": "*", "codigo": f"eq.{codigo}"},
        )
        resp.raise_for_status()
        data = resp.json()
        return data[0] if data else None

    # ──────────────────────────────────────────────
    # Consultoras
    # ──────────────────────────────────────────────

    def listar_consultoras(self, apenas_ativas: bool = False) -> list[dict]:
        """Retorna todas as consultoras cadastradas."""
        params = {"select": "*", "order": "nome_sistema.asc"}
        if apenas_ativas:
            params["ativo"] = "eq.true"
        resp = self._client.get("/consultoras", params=params)
        resp.raise_for_status()
        return resp.json()

    def buscar_consultora_por_nome(self, nome_sistema: str) -> dict | None:
        """Busca consultora pelo nome exato do sistema."""
        resp = self._client.get(
            "/consultoras",
            params={"select": "*", "nome_sistema": f"eq.{nome_sistema}"},
        )
        resp.raise_for_status()
        data = resp.json()
        return data[0] if data else None

    def criar_consultora(self, nome_sistema: str) -> dict:
        """
        Cria uma nova consultora com tipo 'fisica' e nome_exibicao
        igual ao nome_sistema.
        """
        payload = {
            "nome_sistema": nome_sistema,
            "nome_exibicao": nome_sistema,
            "tipo": "fisica",
            "ativo": True,
        }
        resp = self._client.post("/consultoras", json=payload)
        resp.raise_for_status()
        data = resp.json()
        return data[0] if isinstance(data, list) else data

    def atualizar_consultora(self, consultora_id: str, dados: dict) -> dict:
        """Atualiza campos de uma consultora específica."""
        resp = self._client.patch(
            "/consultoras",
            params={"id": f"eq.{consultora_id}"},
            json=dados,
        )
        resp.raise_for_status()
        data = resp.json()
        return data[0] if isinstance(data, list) and data else data

    # ──────────────────────────────────────────────
    # Realizados
    # ──────────────────────────────────────────────

    def upsert_realizado(self, registro: dict) -> dict:
        """
        Insere ou atualiza um registro de realizado.

        O UPSERT é feito via PostgREST com Prefer: resolution=merge-duplicates.
        A chave única (consultora_id, loja_id, data) é usada para detectar conflito.
        """
        headers = {
            **self._headers,
            "Prefer": "return=representation,resolution=merge-duplicates",
        }
        resp = self._client.post(
            "/realizados",
            json=registro,
            headers=headers,
        )
        resp.raise_for_status()
        data = resp.json()
        return data[0] if isinstance(data, list) and data else data

    def upsert_realizados_batch(self, registros: list[dict]) -> list[dict]:
        """
        Insere ou atualiza múltiplos registros de realizado em batch.
        """
        if not registros:
            return []

        headers = {
            **self._headers,
            "Prefer": "return=representation,resolution=merge-duplicates",
        }
        resp = self._client.post(
            "/realizados",
            json=registros,
            headers=headers,
        )
        resp.raise_for_status()
        return resp.json()

    # ──────────────────────────────────────────────
    # Metas
    # ──────────────────────────────────────────────

    def upsert_metas_batch(self, registros: list[dict]) -> list[dict]:
        """Insere ou atualiza múltiplas metas em batch."""
        if not registros:
            return []

        headers = {
            **self._headers,
            "Prefer": "return=representation,resolution=merge-duplicates",
        }
        resp = self._client.post(
            "/metas",
            json=registros,
            headers=headers,
        )
        resp.raise_for_status()
        return resp.json()

    # ──────────────────────────────────────────────
    # Utilitários
    # ──────────────────────────────────────────────

    def testar_conexao(self) -> bool:
        """Testa se a conexão com o Supabase está funcionando."""
        try:
            resp = self._client.get("/lojas", params={"select": "id", "limit": "1"})
            resp.raise_for_status()
            return True
        except Exception:
            return False

    def fechar(self):
        """Fecha o cliente HTTP."""
        self._client.close()
