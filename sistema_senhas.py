import hashlib
import sqlite3
import re

# ── Banco de dados ──────────────────────────────────────────

def conectar_banco():
    return sqlite3.connect("usuarios.db")


def criar_tabela(conexao):
    cursor = conexao.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            email      TEXT PRIMARY KEY,
            hash_senha TEXT NOT NULL
        )
    """)
    conexao.commit()


# ── Hash ────────────────────────────────────────────────────

def gerar_hash(senha):
    # Converte a senha em bytes e gera o hash SHA-256
    return hashlib.sha256(senha.encode("utf-8")).hexdigest()


# ── Validações ──────────────────────────────────────────────

def senha_valida(senha):
    if len(senha) < 8:
        return False, "A senha deve ter pelo menos 8 caracteres."
    if not re.search(r"[A-Z]", senha):
        return False, "A senha deve ter pelo menos 1 letra MAIÚSCULA."
    if not re.search(r"[a-z]", senha):
        return False, "A senha deve ter pelo menos 1 letra minúscula."
    if not re.search(r"[0-9]", senha):
        return False, "A senha deve ter pelo menos 1 número."
    if not re.search(r"[^A-Za-z0-9]", senha):
        return False, "A senha deve ter pelo menos 1 caractere especial (ex: @, #, !)."
    return True, ""


def email_valido(email):
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email) is not None


# ── Opção 1: Cadastro ───────────────────────────────────────

def cadastrar_usuario(conexao):
    print("\n" + "="*50)
    print("          CADASTRO DE USUÁRIO")
    print("="*50)

    email = input("Digite seu e-mail: ").strip().lower()
    if not email_valido(email):
        print("\n E-mail inválido! Formato esperado: usuario@email.com")
        return

    senha = input("Digite sua senha: ").strip()
    valida, mensagem_erro = senha_valida(senha)
    if not valida:
        print(f"\n Senha inválida! {mensagem_erro}")
        return

    hash_da_senha = gerar_hash(senha)
    print(f"\n Hash gerado (SHA-256): {hash_da_senha}")

    try:
        cursor = conexao.cursor()
        # Os '?' evitam SQL Injection
        cursor.execute(
            "INSERT INTO usuarios (email, hash_senha) VALUES (?, ?)",
            (email, hash_da_senha)
        )
        conexao.commit()
        print(f"\n Usuário '{email}' cadastrado com sucesso!")

    except sqlite3.IntegrityError:
        # Erro disparado quando o e-mail (PRIMARY KEY) já existe no banco
        print(f"\n  O e-mail '{email}' já está cadastrado.")


# ── Opção 2: Validação ──────────────────────────────────────

def validar_senha(conexao):
    print("\n" + "="*50)
    print("          VALIDAÇÃO DE SENHA")
    print("="*50)

    email = input("Digite seu e-mail: ").strip().lower()
    senha = input("Digite sua senha: ").strip()

    cursor = conexao.cursor()
    cursor.execute("SELECT hash_senha FROM usuarios WHERE email = ?", (email,))
    resultado = cursor.fetchone()

    if resultado is None:
        print(f"\  E-mail '{email}' não encontrado.")
        return

    hash_no_banco = resultado[0]
    hash_digitado = gerar_hash(senha)

    print(f"\n🔐 Hash digitado: {hash_digitado}")
    print(f"🗄️  Hash no banco: {hash_no_banco}")

    if hash_digitado == hash_no_banco:
        print("\n SENHA CORRETA!")
    else:
        print("\n SENHA INCORRETA!")


# ── Opção 3: Pesquisa ───────────────────────────────────────

def pesquisar_hash(conexao):
    print("\n" + "="*50)
    print("       PESQUISA DE HASH NO BANCO")
    print("="*50)

    email = input("Digite o e-mail para pesquisar: ").strip().lower()

    cursor = conexao.cursor()
    cursor.execute("SELECT email, hash_senha FROM usuarios WHERE email = ?", (email,))
    resultado = cursor.fetchone()

    if resultado is None:
        print(f"\n  E-mail '{email}' não encontrado.")
    else:
        print(f"\n E-mail:       {resultado[0]}")
        print(f" Hash SHA-256: {resultado[1]}")


# ── Menu ────────────────────────────────────────────────────

def exibir_menu():
    print("\n" + "="*50)
    print("   SISTEMA DE SENHAS COM HASH - SEGURANÇA")
    print("="*50)
    print("  1) CADASTRO DE SENHA")
    print("  2) VALIDAÇÃO DE SENHA")
    print("  3) PESQUISA DO HASH DA SENHA NO BANCO")
    print("  4) SAIR")
    print("="*50)


def main():
    print("\n Bem-vindo ao Sistema de Segurança com Hash!")

    conexao = conectar_banco()
    criar_tabela(conexao)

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
            print("\n👋 Saindo. Até logo!")
            conexao.close()
            break
        else:
            print("\n Opção inválida! Escolha entre 1 e 4.")


if __name__ == "__main__":
    main()