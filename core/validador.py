"""
validador.py — Validações antes do envio ao banco.

Centraliza as validações de dados para garantir integridade
antes de qualquer operação de escrita no Supabase.
"""


def validar_receita(valor) -> tuple[bool, str]:
    """Valida se o valor de receita é numérico e não negativo."""
    try:
        v = float(valor)
        if v < 0:
            return False, f"Receita negativa: {v}"
        return True, ""
    except (ValueError, TypeError):
        return False, f"Receita inválida (não numérico): {valor}"


def validar_atendimentos(valor) -> tuple[bool, str]:
    """Valida se atendimentos é inteiro e não negativo."""
    try:
        v = int(float(valor))
        if v < 0:
            return False, f"Atendimentos negativo: {v}"
        return True, ""
    except (ValueError, TypeError):
        return False, f"Atendimentos inválido: {valor}"


def validar_nome_sistema(nome: str) -> tuple[bool, str]:
    """Valida se o nome da consultora é válido."""
    if not nome or not nome.strip():
        return False, "Nome da consultora está vazio"
    if len(nome.strip()) < 2:
        return False, f"Nome muito curto: '{nome}'"
    return True, ""


def validar_codigo_loja(codigo: str) -> tuple[bool, str]:
    """Valida se o código da loja é válido."""
    if not codigo or not codigo.strip():
        return False, "Código da loja está vazio"
    return True, ""


def validar_linha_realizado(linha: dict) -> tuple[bool, list[str]]:
    """
    Valida uma linha completa antes do envio.

    Args:
        linha: dict com nome_sistema, codigo_loja, receita, atendimentos

    Returns:
        (valido, lista_de_erros)
    """
    erros = []

    ok, msg = validar_nome_sistema(linha.get("nome_sistema", ""))
    if not ok:
        erros.append(msg)

    ok, msg = validar_codigo_loja(linha.get("codigo_loja", ""))
    if not ok:
        erros.append(msg)

    ok, msg = validar_receita(linha.get("receita", 0))
    if not ok:
        erros.append(msg)

    ok, msg = validar_atendimentos(linha.get("atendimentos", 0))
    if not ok:
        erros.append(msg)

    return len(erros) == 0, erros
