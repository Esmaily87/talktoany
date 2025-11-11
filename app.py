import tempfile
import streamlit as st
from langchain_classic.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI
from langchain_groq import ChatGroq
from langchain_classic.prompts import ChatPromptTemplate
from langchain_classic.chains import RetrievalQA

from loader_docs import *

from langchain_community.chat_models import ChatOllama

TIPOS_ARQUIVOS_VALIDOS = [
    'Site', 'Youtube', 'Pdf', 'Csv', 'Txt'
]

CONFIG_MODELOS = {
                'Ollama': {'modelos': ['mistral-br:latest', 'gemma3:1b', 'llama2:latest'],
                        'chat': ChatOllama},
                'Groq': 
                    {'modelos': ['llama-3.3-70b-versatile', 'gemma2-9b-it', 'mixtral-8x7b-32768'],
                        'chat': ChatGroq},
                'OpenAI': 
                    {'modelos': ['gpt-4o-mini', 'gpt-4o', 'o1-preview', 'o1-mini'],
                        'chat': ChatOpenAI},
                }
                    
                  
                

MEMORIA = ConversationBufferMemory()

def carrega_arquivos(tipo_arquivo, arquivo):
    if tipo_arquivo == 'Site':
        documento = carrega_site(arquivo)
    if tipo_arquivo == 'Youtube':
        documento = carrega_youtube(arquivo)
    if tipo_arquivo == 'Pdf':
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp:
            temp.write(arquivo.read())
            nome_temp = temp.name
        documento = carregar_pdf(nome_temp)
    if tipo_arquivo == 'Csv':
        with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as temp:
            temp.write(arquivo.read())
            nome_temp = temp.name
        documento = carrega_CSV(nome_temp)
    if tipo_arquivo == 'Txt':
        with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as temp:
            temp.write(arquivo.read())
            nome_temp = temp.name
        documento = carrega_TXT(nome_temp)
    return documento

def carrega_modelo(provedor, modelo, api_key, tipo_arquivo, arquivo):

    documento = carrega_arquivos(tipo_arquivo, arquivo)

    system_message = '''Você é um assistente amigável chamado Oráculo.
    Você possui acesso às seguintes informações vindas 
    de um documento {}: 

    ####
    {}
    ####

    Utilize as informações fornecidas para basear as suas respostas.

    

    '''.format(tipo_arquivo, documento)

    print(system_message)

    template = ChatPromptTemplate.from_messages([
        ('system', system_message),
        ('placeholder', '{chat_history}'),
        ('user', '{input}')
    ])
    
    if provedor == 'Ollama':
        chat = ChatOllama(model=modelo, api_key=api_key, temperature=0.7)
        #chat = ChatOllama(model=modelo, api_key=api_key, temperature=0.7)
    else:
        chat = CONFIG_MODELOS[provedor]['chat'](
            model=modelo,
             api_key=api_key
         )
    
    chat = CONFIG_MODELOS[provedor]['chat'](model=modelo, api_key=api_key)
    chain = template | chat

    st.session_state['chain'] = chain
    st.success("✅ Chat inicializado com sucesso!")
    
    
    

def pagina_chat():
    #st.header('🤖Bem-vindo ao Oráculo', divider=True)

    chain = st.session_state.get('chain')
    if chain is None:
        st.error('Escolha um modelo e inicie o chat ')
        st.stop()

    memoria = st.session_state.get('memoria', MEMORIA)
    for mensagem in memoria.buffer_as_messages:
        chat = st.chat_message(mensagem.type)
        chat.markdown(mensagem.content)

    input_usuario = st.chat_input('Fale com o oráculo')
    if input_usuario:
        chat = st.chat_message('human')
        chat.markdown(input_usuario)

        chat = st.chat_message('ai')
        resposta = chat.write_stream(chain.stream({
            'input': input_usuario, 
            'chat_history': memoria.buffer_as_messages
            }))
        
        memoria.chat_memory.add_user_message(input_usuario)
        memoria.chat_memory.add_ai_message(resposta)
        st.session_state['memoria'] = memoria

def sidebar():
    tabs = st.tabs(['Upload de Arquivos', 'Seleção de Modelos'])
    with tabs[0]:
        tipo_arquivo = st.selectbox('Selecione o tipo de arquivo', TIPOS_ARQUIVOS_VALIDOS)
        if tipo_arquivo == 'Site':
            arquivo = st.text_input('Digite a url do site')
        if tipo_arquivo == 'Youtube':
            arquivo = st.text_input('Digite a url do vídeo')
        if tipo_arquivo == 'Pdf':
            arquivo = st.file_uploader('Faça o upload do arquivo pdf', type=['.pdf'])
        if tipo_arquivo == 'Csv':
            arquivo = st.file_uploader('Faça o upload do arquivo csv', type=['.csv'])
        if tipo_arquivo == 'Txt':
            arquivo = st.file_uploader('Faça o upload do arquivo txt', type=['.txt'])
    with tabs[1]:
        provedor = st.selectbox('Selecione o provedor dos modelo', CONFIG_MODELOS.keys())
        modelo = st.selectbox('Selecione o modelo', CONFIG_MODELOS[provedor]['modelos'])
        api_key = st.text_input(
            f'Adicione a api key para o provedor {provedor}',
            value=st.session_state.get(f'api_key_{provedor}'))
        st.session_state[f'api_key_{provedor}'] = api_key
    
    if st.button('Iniciar', use_container_width=True):
        st.session_state['memoria'] = MEMORIA
        carrega_modelo(provedor, modelo, api_key, tipo_arquivo, arquivo)
    if st.button('Limpar conversa', use_container_width=True):
        st.session_state['memoria'] = MEMORIA

def main():
    with st.sidebar:
        sidebar()
    pagina_chat()


if __name__ == '__main__':
    main()

# CONFIG_MODELOS = {
#     'GROC': {'modelos': ['llama-3.3-70b-versatile', 'gemma2-9b-it', 'mixtral-8x7b-32768'], 
#              'chat': ChatGroq},
#     'Open AI': {'modelos': ['gpt-4o-mini', 'gpt-4o', 'ol-mini'], 
#                 'chat': ChatOpenAI},
#     'Ollama': {'modelos': ['llama3', 'mistral', 'phi3'], 
#                'chat': ChatOllama}
# }





# TIPOS_ARQUIVOS_VALIDOS = [
#     'Site', 'Youtube', 'PDF', 'CSV', 'TXT', 
# ]

# CONFIG_MODELOS = {
#     'GROC': {'modelos': ['llama-3.3-70b-versatile', 'gemma2-9b-it', 'mixtral-8x7b-32768'], 
#             'chat': ChatGroq},
#     'Open AI': {'modelos': ['gpt-4o-mini', 'gpt-4o', 'ol-mini'], 
#             'chat': ChatOpenAI},
#     'Ollama': {'modelos': ['gemma3:1b', 'llama2:latest', 'phi3'], 
#             'chat': ChatOllama}
#     }


# MEMORIA = ConversationBufferMemory()

# def carrega_arquivos(tipo_arquivo, arquivo):
#     if tipo_arquivo == 'Site':
#         documento = carrega_site(arquivo)
        
#     if tipo_arquivo == 'Youtube':
#         documento = carrega_youtube(arquivo)
        
#     if tipo_arquivo == 'PDF':
#         with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp:
#             temp.write(arquivo.read())
#             nome_temp = temp.name
#         documento = carrega_PDF(nome_temp)
        
#     if tipo_arquivo == 'CSV':
#         with tempfile.NamedTemporaryFile(suffix='.csv', delete=False) as temp:
#             temp.write(arquivo.read())
#             nome_temp = temp.name
#         documento = carrega_CSV(nome_temp)
        
#     if tipo_arquivo == 'TXT':
#         with tempfile.NamedTemporaryFile(suffix='.txt', delete=False) as temp:
#             temp.write(arquivo.read())
#             nome_temp = temp.name
#         documento = carrega_TXT(nome_temp)
#     return documento



# def carrega_modelo(provedor, modelo, api_key, tipo_arquivo, arquivo):
    
#     documento = carrega_arquivos(tipo_arquivo, arquivo)
    
#     # --- Caso contrário, comportamento antigo (texto direto) ---
#     system_message = f"""

#     Você possui acesso às seguintes informações vindas 
#     de um documento {tipo_arquivo}: 
    
#     #####
#     {documento}
#     #####
    
#     Utilize as informações fornecidas para basear as suas respostas.
    
#     """

#     template = ChatPromptTemplate.from_messages([
#         ('system', system_message),
#         ('placeholder', '{chat_history}'),
#         ('user', '{input}')
#     ])
    
#     if provedor == 'Ollama':
#         chat = ChatOllama(model=modelo, temperature=0.7)
#     else:
#         chat = CONFIG_MODELOS[provedor]['chat'](
#             model=modelo,
#             api_key=api_key
#         )

#     #chat = CONFIG_MODELOS[provedor]['chat'](model=modelo, api_key=api_key)
#     chain = template | chat

#     st.session_state['chain'] = chain
#     st.success("✅ Chat inicializado com sucesso!")


# def pagina_chat():
#     st.header('🤖 Bem-vindo ao Talk to Sei! 💻', divider=True)

#     chain = st.session_state.get('chain')
#     if chain is None:
#         st.error('Você precisa inicializar o chat primeiro!')
#         st.stop()

#     memoria = st.session_state.get('memoria', MEMORIA)

#     # Renderiza histórico
#     for mensagem in memoria.chat_memory.messages:
#         chat = st.chat_message(mensagem.type)
#         chat.markdown(mensagem.content)

#     input_usuario = st.chat_input('Fale com o Oráculo')
#     if input_usuario:
#         chat = st.chat_message('human')
#         chat.markdown(input_usuario)

#         chat = st.chat_message('ai')

#         # Detecta o tipo de chain
#         if hasattr(chain, "input_keys") and "query" in chain.input_keys:
#             # RetrievalQA (usa 'query')
#             entrada = {"query": input_usuario}
#         else:
#             # Prompt normal (usa 'input')
#             entrada = {"input": input_usuario, "chat_history": memoria.chat_memory.messages}

#         # Escreve streaming da resposta
#         resposta = chat.write_stream(chain.stream(entrada))
        
        
#         # Atualiza memória de chat
#         memoria.chat_memory.add_user_message(input_usuario)
#         memoria.chat_memory.add_ai_message(resposta)
#         st.session_state['memoria'] = memoria
        
# def sidebar():
#     tabs = st.tabs(['Upload de Arquivos', 'Selação de Modelo']) 
#     with tabs[0]:
#         tipo_arquivo = st.selectbox('Selecione o tipo de arquivo', TIPOS_ARQUIVOS_VALIDOS)
#         if tipo_arquivo == "Site":
#             arquivo = st.text_input('Digite a URL do site')
#         if tipo_arquivo == "Youtube":
#             arquivo = st.text_input('Digite a URL do video')
#         if tipo_arquivo == "PDF":
#             arquivo = st.file_uploader('Faça o upload do arquivo PDF', type=['.pdf'])
#         if tipo_arquivo == "CSV":
#             arquivo = st.file_uploader('Faça o upload do arquivo CSV', type=['.csv'])
#         if tipo_arquivo == "TXT":
#             arquivo = st.file_uploader('Faça o upload do arquivo TXT', type=['.txt'])
#     with tabs[1]:
#         provedor = st.selectbox('Selecione o provedor', CONFIG_MODELOS.keys())
#         modelo = st.selectbox('Selecione o modelo', CONFIG_MODELOS[provedor]['modelos'])
#         api_key = st.text_input(
#             f'Adicione a API Key do provedor {provedor} ',
#             value=st.session_state.get(f'api_key_{provedor}'))
        
#         st.session_state[f'api_key_{provedor}'] = api_key
        
#     if st.button('Inicializar o Chat', use_container_width=True):
#         carrega_modelo(provedor, modelo, api_key, tipo_arquivo, arquivo)
    
#     if st.button('Limpar conversa', use_container_width=True):
#         st.session_state['memoria'] = MEMORIA

# def main():
#     with st.sidebar:
#         sidebar()
#     pagina_chat()
    
    
# if __name__ == '__main__':
#     main()