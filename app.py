import streamlit as st
import mysql.connector
from datetime import date
from db import executar_consulta, executar_comando
from streamlit_option_menu import option_menu

# Configuração inicial da página (título na aba)
st.set_page_config(page_title="Gestão de Galões")

def definir_sucesso(mensagem):
    # Guarda a mensagem na sessão antes do st.rerun(), senão ela some na hora
    st.session_state["msg_sucesso"] = mensagem

def exibir_feedback():
    # Exibe e já remove a mensagem da sessão para não aparecer de novo depois
    if "msg_sucesso" in st.session_state:
        st.success(st.session_state.pop("msg_sucesso"))

# ==========================================
# TELA DE LOGIN
# ==========================================
if "usuario" not in st.session_state:
    st.session_state.usuario = None

# Enquanto não houver usuário logado, trava a execução na tela de login
if st.session_state.usuario is None:
    st.title("Sistema de Gestão de Galões")
    st.subheader("Acesso ao Sistema")

    with st.form("form_login", clear_on_submit=True):
        login = st.text_input("Usuário")
        senha = st.text_input("Senha", type="password")
        entrar = st.form_submit_button("Entrar")

        if entrar:
            df_user = executar_consulta(
                "SELECT Id_usuario, Nome, Login, Perfil FROM USUARIO WHERE Login = %s AND Senha = %s",
                (login, senha)
            )
            if not df_user.empty:
                # Salva os dados do usuário na sessão e recarrega para abrir o sistema
                st.session_state.usuario = df_user.iloc[0].to_dict()
                st.rerun()
            else:
                st.error("Usuário ou senha incorretos.")
    st.stop()

# ==========================================
# MENU LATERAL (USUÁRIO LOGADO)
# ==========================================
user = st.session_state.usuario
st.sidebar.title("Gestão de Galões")
st.sidebar.write(f"**Usuário:** {user['Nome']}")
st.sidebar.write(f"**Nível:** `{user['Perfil']}`")

# Controle de acesso: o Painel Admin só entra no menu se o perfil for ADMIN
opcoes_menu = ["Clientes", "Estoque (Lotes)", "Galões", "Transações"]
if user["Perfil"] == "ADMIN":
    opcoes_menu.append("Painel Admin")

with st.sidebar:
    pagina = option_menu(
        menu_title=None,
        options=opcoes_menu,
        icons=[""] * len(opcoes_menu),
        default_index=0,
    )

if st.sidebar.button("Sair"):
    st.session_state.usuario = None
    st.rerun()

exibir_feedback()

# ==========================================
# 1. CRUD DE CLIENTES
# ==========================================
if pagina == "Clientes":
    st.header("Gestão de Clientes")
    tab_listar, tab_criar, tab_editar = st.tabs(["Listar", "Cadastrar", "Editar / Excluir"])

    with tab_listar:
        df = executar_consulta("SELECT * FROM CLIENTE")
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab_criar:
        with st.form("novo_cliente", clear_on_submit=True):
            nome = st.text_input("Nome")
            endereco = st.text_input("Endereço")
            telefone = st.text_input("Telefone")
            if st.form_submit_button("Salvar Cliente"):
                if not nome.strip() or not endereco.strip() or not telefone.strip():
                    st.warning("Preencha todos os campos.")
                else:
                    try:
                        executar_comando(
                            "INSERT INTO CLIENTE (Nome, Endereco, Telefone) VALUES (%s, %s, %s)",
                            (nome.strip(), endereco.strip(), telefone.strip())
                        )
                        definir_sucesso("Cliente cadastrado com sucesso!")
                        st.rerun()
                    except mysql.connector.Error as e:
                        st.error(f"Erro no MySQL: {e.msg}")

    with tab_editar:
        df = executar_consulta("SELECT * FROM CLIENTE")
        if not df.empty:
            id_sel = st.selectbox("Selecione o ID do Cliente", df["Id_cliente"])
            # Pega a linha do cliente selecionado para preencher os campos atuais
            cli = df[df["Id_cliente"] == id_sel].iloc[0]

            with st.form("editar_cliente"):
                novo_nome = st.text_input("Nome", value=cli["Nome"])
                novo_end = st.text_input("Endereço", value=cli["Endereco"])
                novo_tel = st.text_input("Telefone", value=cli["Telefone"])
                col1, col2 = st.columns(2)
                if col1.form_submit_button("Atualizar"):
                    executar_comando(
                        "UPDATE CLIENTE SET Nome=%s, Endereco=%s, Telefone=%s WHERE Id_cliente=%s",
                        (novo_nome.strip(), novo_end.strip(), novo_tel.strip(), int(id_sel))
                    )
                    definir_sucesso("Cliente atualizado com sucesso!")
                    st.rerun()
                if col2.form_submit_button("Excluir"):
                    try:
                        executar_comando("DELETE FROM CLIENTE WHERE Id_cliente=%s", (int(id_sel),))
                        definir_sucesso("Cliente excluído com sucesso!")
                        st.rerun()
                    except mysql.connector.Error as e:
                        # O banco barra a exclusão se o cliente já tiver transações (FK RESTRICT)
                        st.error(f"Não foi possível excluir (verifique transações vinculadas): {e.msg}")

# ==========================================
# 2. CRUD DE ESTOQUE (LOTES)
# ==========================================
elif pagina == "Estoque (Lotes)":
    st.header("Gestão de Estoque (Lotes)")
    tab_listar, tab_criar = st.tabs(["Listar Lotes", "Novo Lote"])

    with tab_listar:
        df = executar_consulta("""
            SELECT Id_estoque, Litragem,
                DATE_FORMAT(Data_fabricacao, '%d-%m-%Y') AS Data_fabricacao,
                DATE_FORMAT(Data_validade, '%d-%m-%Y') AS Data_validade,
                Quantidade, Ativo
            FROM ESTOQUE
        """)
        st.dataframe(df, use_container_width=True, hide_index=True)

    with tab_criar:
        with st.form("novo_lote", clear_on_submit=True):
            litragem = st.selectbox("Litragem", ["20L", "10L"])
            dt_fab = st.date_input("Data de Fabricação", value=date.today(), format="DD-MM-YYYY")
            dt_val = st.date_input("Data de Validade", value=date.today(), format="DD-MM-YYYY")
            qtd = st.number_input("Quantidade", min_value=0, step=1)
            ativo = st.checkbox("Lote Ativo", value=True)
            if st.form_submit_button("Cadastrar Lote"):
                try:
                    executar_comando(
                        "INSERT INTO ESTOQUE (Litragem, Data_fabricacao, Data_validade, Quantidade, Ativo) VALUES (%s, %s, %s, %s, %s)",
                        (litragem, dt_fab, dt_val, int(qtd), ativo)
                    )
                    definir_sucesso("Lote cadastrado com sucesso!")
                    st.rerun()
                except mysql.connector.Error as e:
                    # Captura erros das constraints CHECK do banco (ex: validade menor que fabricação)
                    st.error(f"Regra de integridade violada no MySQL: {e.msg}")

# ==========================================
# 3. CRUD DE GALÕES (RASTREIO)
# ==========================================
elif pagina == "Galões":
    st.header("Rastreio de Galões")
    # LEFT JOIN com CLIENTE porque o galão pode estar na empresa (Id_cliente NULL)
    query_galoes = """
        SELECT g.Id_galao, e.Litragem,
            DATE_FORMAT(e.Data_validade, '%d-%m-%Y') AS Data_validade,
            COALESCE(c.Nome, 'Na Empresa (Estoque)') AS Detentor_Atual,
            g.Ativo
        FROM GALAO g
        JOIN ESTOQUE e ON g.Id_estoque = e.Id_estoque
        LEFT JOIN CLIENTE c ON g.Id_cliente = c.Id_cliente
    """
    st.dataframe(executar_consulta(query_galoes), use_container_width=True, hide_index=True)

    with st.expander("Cadastrar Novo Galão"):
        lotes = executar_consulta("SELECT Id_estoque, Litragem FROM ESTOQUE WHERE Ativo = TRUE")
        clientes = executar_consulta("SELECT Id_cliente, Nome FROM CLIENTE")

        if lotes.empty:
            st.warning("Cadastre um lote de estoque ativo antes de registrar galões.")
        else:
            with st.form("novo_galao", clear_on_submit=True):
                id_est = st.selectbox("Lote de Estoque", lotes["Id_estoque"])
                # Mapeia 0 para representar NULL (galão fica no estoque da empresa)
                opcoes_cli = {0: "Nenhum (Fica no Estoque)"}
                for _, row in clientes.iterrows():
                    opcoes_cli[row["Id_cliente"]] = row["Nome"]
                cli_sel = st.selectbox(
                    "Detentor Inicial",
                    options=list(opcoes_cli.keys()),
                    format_func=lambda x: opcoes_cli[x]
                )

                if st.form_submit_button("Salvar Galão"):
                    id_cli_db = None if cli_sel == 0 else int(cli_sel)
                    executar_comando(
                        "INSERT INTO GALAO (Ativo, Id_cliente, Id_estoque) VALUES (TRUE, %s, %s)",
                        (id_cli_db, int(id_est))
                    )
                    definir_sucesso("Galão registrado com sucesso!")
                    st.rerun()

# ==========================================
# 4. TRANSAÇÕES E ITENS
# ==========================================
elif pagina == "Transações":
    st.header("Transações e Movimentações")
    query_trans = """
        SELECT t.Id_transacao,
            DATE_FORMAT(t.Data_transacao, '%d-%m-%Y %H:%i') AS Data_transacao,
            c.Nome AS Cliente, t.Tipo, t.Valor, t.Forma_pagamento,
            t.Status_pagamento,
            DATE_FORMAT(t.Data_pagamento, '%d-%m-%Y') AS Data_pagamento
        FROM TRANSACAO t
        JOIN CLIENTE c ON t.Id_cliente = c.Id_cliente
        ORDER BY t.Id_transacao DESC
    """
    st.dataframe(executar_consulta(query_trans), use_container_width=True, hide_index=True)

    with st.expander("Registrar Nova Transação"):
        clientes = executar_consulta("SELECT Id_cliente, Nome FROM CLIENTE")
        galoes = executar_consulta("SELECT Id_galao FROM GALAO WHERE Ativo = TRUE")

        if clientes.empty or galoes.empty:
            st.warning("É necessário ter ao menos um cliente e um galão ativo cadastrados.")
        else:
            with st.form("nova_transacao", clear_on_submit=True):
                id_cli = st.selectbox(
                    "Cliente",
                    clientes["Id_cliente"],
                    format_func=lambda x: clientes[clientes["Id_cliente"] == x]["Nome"].values[0]
                )
                tipo = st.selectbox("Tipo", ["venda_completa", "troca", "emprestimo"])
                valor = st.number_input("Valor (R$)", min_value=0.0, step=1.0)
                forma = st.selectbox("Forma de Pagamento", ["pix", "dinheiro", "cartao", "fiado"])
                status = st.selectbox("Status", ["pago", "pendente"])
                dt_pag = st.date_input("Data de Pagamento (ignorada se pendente)", value=date.today(), format="DD-MM-YYYY")
                id_galao = st.selectbox("Galão Movimentado (ID)", galoes["Id_galao"])
                movimento = st.selectbox("Movimento do Galão", ["entrega", "devolucao"])

                if st.form_submit_button("Registrar Transação"):
                    # Se estiver pendente, grava NULL na data de pagamento
                    dt_pag_db = dt_pag if status == "pago" else None
                    try:
                        # 1. Grava a transação principal e recupera o ID gerado
                        id_t = executar_comando(
                            """INSERT INTO TRANSACAO (Tipo, Valor, Forma_pagamento, Status_pagamento, Data_pagamento, Id_cliente)
                               VALUES (%s, %s, %s, %s, %s, %s)""",
                            (tipo, valor, forma, status, dt_pag_db, int(id_cli))
                        )
                        # 2. Vincula o galão à transação na tabela associativa
                        executar_comando(
                            "INSERT INTO ITEM_TRANSACAO (Id_transacao, Id_galao, Movimento) VALUES (%s, %s, %s)",
                            (id_t, int(id_galao), movimento)
                        )
                        # 3. Atualiza quem está com o galão (entrega vai pro cliente, devolução volta pro estoque)
                        novo_detentor = int(id_cli) if movimento == "entrega" else None
                        executar_comando(
                            "UPDATE GALAO SET Id_cliente = %s WHERE Id_galao = %s",
                            (novo_detentor, int(id_galao))
                        )
                        definir_sucesso("Transação registrada e rastreio do galão atualizado!")
                        st.rerun()
                    except mysql.connector.Error as e:
                        st.error(f"Erro no MySQL: {e.msg}")

# ==========================================
# 5. PAINEL EXCLUSIVO DO SUPERUSUÁRIO (ADMIN)
# ==========================================
elif pagina == "Painel Admin":
    st.header("Painel Administrativo (Exclusivo Superusuário)")

    # Indicadores calculados direto no banco com funções de agregação (SUM e COUNT)
    col1, col2, col3 = st.columns(3)
    fat = executar_consulta("SELECT COALESCE(SUM(Valor), 0) AS total FROM TRANSACAO WHERE Status_pagamento = 'pago'").iloc[0]["total"]
    fiado = executar_consulta("SELECT COALESCE(SUM(Valor), 0) AS total FROM TRANSACAO WHERE Status_pagamento = 'pendente'").iloc[0]["total"]
    galoes_fora = executar_consulta("SELECT COUNT(*) AS total FROM GALAO WHERE Id_cliente IS NOT NULL").iloc[0]["total"]

    col1.metric("Total Recebido", f"R$ {fat:.2f}")
    col2.metric("Total Pendente (Fiado)", f"R$ {fiado:.2f}")
    col3.metric("Galões com Clientes", int(galoes_fora))

    st.divider()
    st.subheader("Gestão de Usuários do Sistema")
    # Não seleciona a coluna Senha para não expor as senhas na tela
    st.dataframe(executar_consulta("SELECT Id_usuario, Nome, Login, Perfil FROM USUARIO"), use_container_width=True, hide_index=True)

    with st.form("novo_usuario", clear_on_submit=True):
        u_nome = st.text_input("Nome Completo")
        u_login = st.text_input("Login")
        u_senha = st.text_input("Senha", type="password")
        u_perfil = st.selectbox("Perfil", ["COMUM", "ADMIN"])
        if st.form_submit_button("Criar Usuário"):
            if not u_nome.strip() or not u_login.strip() or not u_senha.strip():
                st.warning("Preencha todos os campos.")
            else:
                try:
                    executar_comando(
                        "INSERT INTO USUARIO (Nome, Login, Senha, Perfil) VALUES (%s, %s, %s, %s)",
                        (u_nome.strip(), u_login.strip(), u_senha, u_perfil)
                    )
                    definir_sucesso("Usuário criado com sucesso!")
                    st.rerun()
                except mysql.connector.Error as e:
                    st.error(f"Erro ao criar usuário: {e.msg}")