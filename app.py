import streamlit as st
import google.generativeai as genai
from PIL import Image

# --- CONFIGURAÇÃO DA IA ---
CHAVE_API = st.secrets["GEMINI_CHAVE"] # Sua chave (pode manter essa ou a nova)
genai.configure(api_key=CHAVE_API)
model = genai.GenerativeModel('models/gemini-2.5-flash') # Modelo Flash é ótimo para visão

st.set_page_config(page_title="Gerador Vision AI", page_icon="👁️")

st.title("Gerador de Descrição com Visão 👁️")
st.write("Suba uma foto e deixe a IA descrever o produto para você.")

# --- BARRA LATERAL ---
with st.sidebar:
    st.header("Configurações")
    plataforma = st.selectbox("Plataforma", ["Mercado Livre", "Shopee", "Instagram"])
    tom_de_voz = st.select_slider("Tom de Voz", options=["Sério/Técnico", "Vendedor/Persuasivo", "Engraçado/Viral"])

# --- ÁREA DE INPUT ---
col1, col2 = st.columns(2)

with col1:
    nome_produto = st.text_input("Nome do Produto (Opcional se tiver foto)")

with col2:
    # AQUI ESTÁ A MÁGICA: O UPLOAD DE ARQUIVO
    imagem_arquivo = st.file_uploader("📸 Foto do Produto", type=["jpg", "png", "jpeg"])

# Se o usuário subiu imagem, mostramos ela na tela
imagem_processada = None
if imagem_arquivo:
    imagem_processada = Image.open(imagem_arquivo)
    st.image(imagem_processada, caption="Imagem carregada", use_container_width=True)

# Campo de texto manual (caso não tenha foto ou queira complementar)
caracteristicas_manual = st.text_area("Características manuais (Opcional)", height=100)

# --- BOTÃO DE AÇÃO ---
if st.button("Gerar Descrição"):
    
    with st.spinner('Analisando imagem e criando texto...'):
        try:
            # LÓGICA DO PROMPT: Com ou sem imagem
            inputs_para_ia = []
            
            prompt_texto = f"""
            Aja como um especialista em E-commerce.
            Crie uma descrição vendedora para a plataforma: {plataforma}.
            Tom de voz: {tom_de_voz}.
            
            Nome do produto (se houver): {nome_produto}
            Detalhes extras manuais: {caracteristicas_manual}
            
            Instruções:
            1. Se houver uma imagem, ANALISE ELA DETALHADAMENTE (cor, material, conexões, textos na embalagem).
            2. Extraia especificações técnicas visíveis.
            3. Crie uma lista de benefícios.
            """
            
            inputs_para_ia.append(prompt_texto)
            
            # Se tem imagem, adiciona ela na lista de envio pro Google
            if imagem_processada:
                inputs_para_ia.append(imagem_processada)
            
            # Se não tem imagem e nem texto manual, avisa o usuário
            if not imagem_processada and not caracteristicas_manual and not nome_produto:
                st.warning("Ei, me dê pelo menos uma foto ou o nome do produto!")
                st.stop()

            # Envia tudo junto (Texto + Imagem) pro Gemini
            response = model.generate_content(inputs_para_ia)
            
            st.success("✅ Análise Visual Concluída!")
            st.code(response.text, language="markdown")
            
        except Exception as e:
            st.error(f"Erro: {e}")