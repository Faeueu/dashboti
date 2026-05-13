# 📊 dashboti

Dashboard comercial automatizado — leitura de planilhas + envio ao Supabase + consumo via Power BI.

---

## ⬇️ Download do Executável

> **Usuários finais**: baixe o arquivo `dashboti.exe` diretamente na seção
> [**Releases**](https://github.com/Faeueu/dashboti/releases) deste repositório.
>
> Após o download, coloque o `config.json` fornecido pelo administrador
> **na mesma pasta** do executável e execute normalmente.

---

## 🔒 Segurança

- O arquivo `config.json` contém credenciais do banco de dados e **nunca é versionado**.
- Consulte `config.example.json` para ver a estrutura esperada.
- Cada cliente recebe seu próprio `config.json` de forma privada.

---

## Instalação (Desenvolvimento)

```bash
pip install -r requirements.txt
```

## Uso

1. Coloque o `config.json` na raiz do projeto (mesmo diretório do `main.py`)
2. Execute: `python main.py`
3. Selecione a planilha exportada do sistema e clique em "Processar e Enviar"

## Estrutura

```
/dashboti
  ├── main.py                  ← ponto de entrada
  ├── config.json              ← credenciais (NÃO versionado)
  ├── config.example.json      ← modelo de configuração
  ├── requirements.txt
  ├── /ui                      ← interfaces gráficas
  │   ├── tela_principal.py
  │   ├── tela_consultoras.py
  │   ├── tela_metas.py
  │   └── tela_lojas.py
  └── /core                    ← lógica de negócio
      ├── parser.py
      ├── database.py
      └── validador.py
```

## Build (.exe)

```bash
pyinstaller --onefile --windowed --name dashboti main.py
```

O executável será gerado em `dist/dashboti.exe`.
Distribua junto com o `config.json` do cliente.

## Configuração por Cliente

Copie `config.example.json` para `config.json` e preencha com os dados reais:

```json
{
  "cliente": "Nome da Empresa",
  "supabase_url": "https://xxxxx.supabase.co",
  "supabase_key": "eyJ..."
}
```
