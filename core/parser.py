"""
parser.py — Leitura e tratamento das planilhas exportadas do sistema.

Responsável por:
- Extrair a data da aba FILTROS
- Ler e limpar os dados da aba CONSULTOR
- Preparar os registros para envio ao banco
"""

import re
from datetime import datetime

import pandas as pd
import openpyxl


def extrair_data_da_planilha(caminho_arquivo: str) -> str:
    """
    Extrai a data de referência da aba FILTROS.

    Lê a célula "PERÍODO ATUAL" e extrai a data final do intervalo.
    Retorna no formato YYYY-MM-DD para inserção no banco.

    Args:
        caminho_arquivo: Caminho completo do arquivo .xlsx

    Returns:
        Data no formato 'YYYY-MM-DD'

    Raises:
        ValueError: Se não conseguir extrair a data
    """
    wb = openpyxl.load_workbook(caminho_arquivo, read_only=True, data_only=True)

    if "FILTROS" not in wb.sheetnames:
        wb.close()
        raise ValueError("Aba 'FILTROS' não encontrada na planilha.")

    ws = wb["FILTROS"]

    periodo_valor = None
    for row in ws.iter_rows(min_row=1, max_row=20, max_col=2, values_only=True):
        if row[0] and str(row[0]).strip().upper() == "PERÍODO ATUAL":
            periodo_valor = str(row[1]).strip()
            break

    wb.close()

    if not periodo_valor:
        raise ValueError(
            "Campo 'PERÍODO ATUAL' não encontrado na aba FILTROS."
        )

    # Formato esperado: "01/05/2026 - 11/05/2026"
    # Usa a data FINAL do intervalo
    partes = periodo_valor.split(" - ")
    if len(partes) == 2:
        data_str = partes[1].strip()
    else:
        data_str = partes[0].strip()

    # Tenta parsear dd/mm/yyyy
    try:
        data_obj = datetime.strptime(data_str, "%d/%m/%Y")
        return data_obj.strftime("%Y-%m-%d")
    except ValueError:
        pass

    # Tenta parsear yyyy-mm-dd (caso já venha formatado)
    try:
        data_obj = datetime.strptime(data_str, "%Y-%m-%d")
        return data_obj.strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError(
            f"Não foi possível interpretar a data: '{data_str}'. "
            "Formato esperado: dd/mm/aaaa"
        )


def extrair_data_formatada_br(caminho_arquivo: str) -> str:
    """
    Retorna a data extraída no formato brasileiro dd/mm/aaaa.
    Útil para exibição na interface.
    """
    data_iso = extrair_data_da_planilha(caminho_arquivo)
    data_obj = datetime.strptime(data_iso, "%Y-%m-%d")
    return data_obj.strftime("%d/%m/%Y")


def ler_aba_consultor(caminho_arquivo: str) -> pd.DataFrame:
    """
    Lê a aba CONSULTOR da planilha e retorna um DataFrame limpo.

    As 4 primeiras colunas da planilha são sempre, nesta ordem:
    - PDV (codigo_loja)
    - CONSULTOR (nome_sistema)
    - RECEITA (R$) (receita)
    - QUANTIDADE DE BOLETOS (atendimentos)

    Filtra:
    - Linha de total (onde CONSULTOR == "Todos" ou PDV == "TOTAL")
    - Linhas com dados inválidos
    """
    # Lê a planilha — a primeira linha é o header
    df = pd.read_excel(
        caminho_arquivo,
        sheet_name="CONSULTOR",
        engine="openpyxl",
    )

    # Identifica as colunas relevantes (case-insensitive, com fallback posicional)
    col_map = {}
    for col in df.columns:
        col_lower = str(col).strip().lower()
        if col_lower == "consultor":
            col_map["nome_sistema"] = col
        elif col_lower == "pdv":
            col_map["codigo_loja"] = col
        elif col_lower.startswith("receita") or "receita" in col_lower:
            # Captura "RECEITA (R$)", "Receita", etc.
            if "receita" not in col_map:
                col_map["receita"] = col
        elif "boleto" in col_lower and "quantidade" in col_lower:
            # Captura "QUANTIDADE DE BOLETOS", mas NÃO "QUANTIDADE DE BOLETOS B1"
            if "atendimentos" not in col_map and "b1" not in col_lower:
                col_map["atendimentos"] = col

    # Fallback posicional: usa as 4 primeiras colunas na ordem PDV, CONSULTOR, RECEITA, BOLETOS
    campos_obrigatorios = ["codigo_loja", "nome_sistema", "receita", "atendimentos"]
    faltando = [c for c in campos_obrigatorios if c not in col_map]

    if faltando:
        colunas_df = list(df.columns)
        if len(colunas_df) >= 4:
            col_map_posicional = {
                "codigo_loja": colunas_df[0],
                "nome_sistema": colunas_df[1],
                "receita": colunas_df[2],
                "atendimentos": colunas_df[3],
            }
            col_map = {**col_map_posicional, **col_map}
            faltando = [c for c in campos_obrigatorios if c not in col_map]

    if faltando:
        raise ValueError(
            f"Colunas não encontradas na aba CONSULTOR: {faltando}. "
            f"Colunas disponíveis: {list(df.columns)}"
        )

    # Seleciona e renomeia apenas as colunas relevantes
    df = df[[col_map[k] for k in campos_obrigatorios]].copy()
    df.columns = campos_obrigatorios

    # Remove linhas de total/cabeçalho secundário
    df = df[df["nome_sistema"].notna()]
    df = df[~df["nome_sistema"].astype(str).str.strip().str.upper().isin(
        ["TOTAL", "TODOS", "TIPO DE RECEITA"]
    )]

    # Converte tipos
    df["codigo_loja"] = df["codigo_loja"].astype(str).str.strip()
    # Remove ".0" de códigos numéricos lidos como float (ex: 5514.0 -> 5514)
    df["codigo_loja"] = df["codigo_loja"].str.replace(r'\.0$', '', regex=True)
    df["nome_sistema"] = df["nome_sistema"].astype(str).str.strip()
    df["receita"] = pd.to_numeric(df["receita"], errors="coerce").fillna(0)
    df["atendimentos"] = pd.to_numeric(df["atendimentos"], errors="coerce").fillna(0).astype(int)

    # Remove linhas com código de loja inválido
    df = df[df["codigo_loja"] != ""]
    df = df[df["codigo_loja"].str.upper() != "TOTAL"]

    df = df.reset_index(drop=True)
    return df


def validar_planilha(caminho_arquivo: str) -> dict:
    """
    Valida se a planilha tem a estrutura esperada.

    Returns:
        dict com:
        - valido (bool)
        - mensagem (str)
        - data (str | None): data extraída se válida
        - total_linhas (int): número de linhas de dados
    """
    resultado = {
        "valido": False,
        "mensagem": "",
        "data": None,
        "data_br": None,
        "total_linhas": 0,
    }

    try:
        # Verifica abas
        wb = openpyxl.load_workbook(caminho_arquivo, read_only=True)
        abas = wb.sheetnames
        wb.close()

        if "FILTROS" not in abas:
            resultado["mensagem"] = "Aba 'FILTROS' não encontrada."
            return resultado

        if "CONSULTOR" not in abas:
            resultado["mensagem"] = "Aba 'CONSULTOR' não encontrada."
            return resultado

        # Extrai data
        data_iso = extrair_data_da_planilha(caminho_arquivo)
        data_br = extrair_data_formatada_br(caminho_arquivo)

        # Lê dados
        df = ler_aba_consultor(caminho_arquivo)

        resultado["valido"] = True
        resultado["data"] = data_iso
        resultado["data_br"] = data_br
        resultado["total_linhas"] = len(df)
        resultado["mensagem"] = f"Planilha válida. {len(df)} linhas encontradas."

    except Exception as e:
        resultado["mensagem"] = f"Erro ao validar planilha: {str(e)}"

    return resultado
