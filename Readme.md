# 🔒 Sistema de Senhas com Hash — Trabalho Acadêmico de Segurança da Informação

Sistema em Python com banco de dados SQLite que demonstra o armazenamento seguro de senhas usando hash criptográfico.

---

## 📋 Requisitos

- Python 3.6 ou superior
- Nenhuma biblioteca externa — tudo já vem no Python padrão

---

## ▶️ Como executar

```bash
python sistema_senhas.py
```

O arquivo `usuarios.db` (banco de dados) é criado automaticamente na mesma pasta.

---

## 📁 Estrutura do projeto

```
projeto/
├── sistema_senhas.py   # Código principal
├── usuarios.db         # Banco de dados (criado automaticamente)
└── README.md
```

---

## 🗄️ Banco de dados

A tabela `usuarios` é criada automaticamente com a seguinte estrutura:

| Coluna       | Tipo | Descrição                          |
|--------------|------|------------------------------------|
| `email`      | TEXT | Chave primária — único por usuário |
| `hash_senha` | TEXT | Hash SHA-256 da senha (64 chars)   |

> A senha em texto puro **nunca é salva** no banco. Apenas o hash.

---

## 🔐 Como o Hash funciona

O hash é uma função matemática **de mão única**: transforma a senha num código fixo de 64 caracteres, e é impossível fazer o caminho inverso.

```
Senha original:  "Abc@1234"
        ↓  SHA-256
Hash gerado:     "b9776d7ddf459c9ad5b0e1d6ac61e27befb5e99fd62446677600d7cacef544d0"
```

A mesma senha **sempre gera o mesmo hash**, o que permite a comparação na validação sem precisar conhecer a senha original.

---

## 📌 Passo a passo do código

### 1. Imports

```python
import hashlib   # Gera o hash SHA-256 da senha
import sqlite3   # Conecta e manipula o banco de dados SQLite
import re        # Valida e-mail e requisitos da senha com regex
```

---

### 2. Conexão com o banco — `conectar_banco()`

```python
def conectar_banco():
    return sqlite3.connect("usuarios.db")
```

Abre (ou cria) o arquivo `usuarios.db`. O SQLite não precisa de servidor — é um banco de dados em arquivo local.

---

### 3. Criação da tabela — `criar_tabela(conexao)`

```python
cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        email      TEXT PRIMARY KEY,
        hash_senha TEXT NOT NULL
    )
""")
```

- `IF NOT EXISTS` → não dá erro se a tabela já existir
- `PRIMARY KEY` → garante que cada e-mail é único no banco
- `NOT NULL` → o hash é obrigatório

---

### 4. Geração do hash — `gerar_hash(senha)`

```python
def gerar_hash(senha):
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()
```

- `.encode("utf-8")` → converte a string para bytes (obrigatório para o hashlib)
- `hashlib.sha256()` → cria o objeto SHA-256
- `.hexdigest()` → retorna o hash como string hexadecimal de 64 caracteres

---

### 5. Validação da senha — `senha_valida(senha)`

Verifica os requisitos usando `re.search()`, que procura um padrão dentro da string:

| Verificação       | Regex          | Significado                         |
|-------------------|----------------|-------------------------------------|
| Letra maiúscula   | `[A-Z]`        | Qualquer letra de A a Z maiúscula   |
| Letra minúscula   | `[a-z]`        | Qualquer letra de a a z minúscula   |
| Número            | `[0-9]`        | Qualquer dígito                     |
| Caractere especial| `[^A-Za-z0-9]` | Qualquer coisa que NÃO seja letra/número |

Retorna uma tupla `(True/False, mensagem_de_erro)`.

---

### 6. Opção 1 — Cadastro (`cadastrar_usuario`)

Fluxo:
1. Lê e valida o e-mail
2. Lê e valida a senha
3. Gera o hash da senha
4. Insere `email` + `hash` no banco com `INSERT INTO`
5. Se o e-mail já existir, o `sqlite3.IntegrityError` é capturado e exibe aviso

```python
cursor.execute(
    "INSERT INTO usuarios (email, hash_senha) VALUES (?, ?)",
    (email, hash_da_senha)
)
```

> Os `?` são **parâmetros preparados** — protegem contra SQL Injection.

---

### 7. Opção 2 — Validação (`validar_senha`)

Fluxo:
1. Lê o e-mail e a senha
2. Busca o hash no banco pelo e-mail (`SELECT hash_senha WHERE email = ?`)
3. Se não encontrar → **E-mail inexistente**
4. Gera o hash da senha digitada agora
5. Compara os dois hashes:
   - Iguais → **Senha correta**
   - Diferentes → **Senha incorreta**

```python
hash_no_banco = resultado[0]       # hash que está salvo
hash_digitado = gerar_hash(senha)  # hash do que foi digitado agora

if hash_digitado == hash_no_banco:
    print("✅ SENHA CORRETA!")
```

> A senha nunca é buscada no banco — apenas o hash é comparado.

---

### 8. Opção 3 — Pesquisa (`pesquisar_hash`)

Busca e exibe o hash salvo no banco a partir do e-mail informado.

```python
cursor.execute("SELECT email, hash_senha FROM usuarios WHERE email = ?", (email,))
```

---

### 9. Menu e loop principal — `main()`

```python
while True:
    exibir_menu()
    opcao = input("Escolha uma opção (1-4): ").strip()

    if opcao == "1":
        cadastrar_usuario(conexao)
    elif opcao == "2":
        validar_senha(conexao)
    elif opcao == "3":
        pesquisar_hash(conexao)
    elif opcao == "4":
        conexao.close()
        break
```

O `while True` mantém o programa rodando até o usuário escolher a opção **4 (Sair)**, onde a conexão com o banco é fechada e o `break` encerra o loop.

---

## ✅ Requisitos do trabalho atendidos

| Requisito                                      | Status |
|------------------------------------------------|--------|
| Menu com 4 opções                              | ✅     |
| Cadastro com e-mail e senha                    | ✅     |
| Senha com maiúscula, minúscula, número e especial | ✅  |
| Hash da senha antes de salvar no banco         | ✅     |
| E-mail como chave primária no banco            | ✅     |
| Banco SQLite                                   | ✅     |
| Validação com 3 resultados possíveis           | ✅     |
| Pesquisa do hash pelo e-mail                   | ✅     |
| Senha nunca salva em texto puro                | ✅     |