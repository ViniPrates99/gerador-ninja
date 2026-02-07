import streamlit as st
import google.generativeai as genai
from PIL import Image

# --- BLOCO DE SEGURANÇA (O PORTEIRO) ---
def check_password():
    """Retorna True se o usuário logar corretamente."""
    if "password_correct" not in st.session_state:
        st.session_state["password_correct"] = False

    if st.session_state["password_correct"]:
        return True

    # Layout da tela de login
    st.title("🔒 Gerador Ninja - Acesso Restrito")
    st.write("Esta ferramenta está em fase Beta Fechado.")
    
    senha_digitada = st.text_input("Digite a senha de acesso:", type="password")
    
    if st.button("Entrar"):
        if senha_digitada == st.secrets["SENHA_DO_APP"]:  # <--- SUA SENHA AQUI
            st.session_state["password_correct"] = True
            st.rerun() # Recarrega a página para entrar
        else:
            st.error("🚫 Senha incorreta. Peça acesso ao Vini.")
            
    return False

# Se a senha não estiver certa, o app para aqui e não mostra o resto
if not check_password():
    st.stop()

# =================================================
# DAQUI PARA BAIXO É O SEU APP ORIGINAL QUE JÁ FUNCIONA
# =================================================

# --- CONFIGURAÇÃO DA IA ---
# Tenta pegar a chave dos segredos (Nuvem) ou usa a local se der erro
try:
    CHAVE_API = st.secrets["GEMINI_CHAVE"]
except:
    # Fallback para rodar local se você não criou o secrets.toml ainda
    # Mas o ideal é usar o secrets.toml como ensinei
    st.warning("Rodando sem secrets configurado. Verifique a chave.")
    st.stop()

genai.configure(api_key=CHAVE_API)
model = genai.GenerativeModel('models/gemini-2.5-flash') 

st.set_page_config(page_title="Gerador Ninja AI", page_icon="🥷")

st.title("Gerador de Descrição com Visão 👁️")
st.write("Suba uma foto e deixe a IA descrever o produto para você.")

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("Configurações")
    plataforma = st.selectbox("Plataforma", ["Mercado Livre", "Shopee", "Instagram"])
    tom_de_voz = st.select_slider("Tom de Voz", options=["Sério/Técnico", "Vendedor/Persuasivo", "Engraçado/Viral"])
    
    if st.button("Sair (Logout)"):
        st.session_state["password_correct"] = False
        st.rerun()

# --- ÁREA DE INPUT ---
col1, col2 = st.columns(2)

with col1:
    nome_produto = st.text_input("Nome do Produto (Opcional se tiver foto)")

with col2:
    imagem_arquivo = st.file_uploader("📸 Foto do Produto", type=["jpg", "png", "jpeg"])

imagem_processada = None
if imagem_arquivo:
    imagem_processada = Image.open(imagem_arquivo)
    st.image(imagem_processada, caption="Imagem carregada", use_container_width=True)

caracteristicas_manual = st.text_area("Características manuais (Opcional)", height=100)

# --- BOTÃO DE AÇÃO ---
if st.button("Gerar Descrição"):
    
    with st.spinner('O robô está analisando...'):
        try:
            inputs_para_ia = []
            
            prompt_texto = f"""
            Aja como um especialista em E-commerce.
            Crie uma descrição vendedora para a plataforma: {plataforma}.
            Tom de voz: {tom_de_voz}.
            
            Nome do produto (se houver): {nome_produto}
            Detalhes extras manuais: {caracteristicas_manual}
            
            Instruções OBRIGATÓRIAS:
            1. Se houver imagem, DESCREVA EXATAMENTE o que vê (modelo, cor, conexões).
            2. Se for Mercado Livre, use formatação Markdown com Títulos e Bullets.
            3. Destaque benefícios reais do produto visualizado.
            """
            
            inputs_para_ia.append(prompt_texto)
            
            if imagem_processada:
                inputs_para_ia.append(imagem_processada)
            
            if not imagem_processada and not caracteristicas_manual and not nome_produto:
                st.warning("Ei, me dê pelo menos uma foto ou o nome do produto!")
                st.stop()

            response = model.generate_content(inputs_para_ia)
            
            st.success("✅ Análise Concluída!")
            st.code(response.text, language="markdown")
            
        except Exception as e:
            st.error(f"Erro: {e}")
