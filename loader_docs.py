import os 
from langchain_community.document_loaders import (WebBaseLoader,
                                                       YoutubeLoader, 
                                                       CSVLoader, 
                                                       PyPDFLoader, 
                                                       TextLoader)

from fake_useragent import UserAgent
import streamlit as st
from time import sleep
from langchain_classic.text_splitter import RecursiveCharacterTextSplitter
from langchain_classic.vectorstores import FAISS
from langchain_classic.embeddings import HuggingFaceEmbeddings

# loader_docs.py
import os
from PyPDF2 import PdfReader
from langchain_classic.text_splitter import RecursiveCharacterTextSplitter


# Caminho onde os índices vetoriais serão armazenados
VECTORSTORE_PATH = "vectorstore"

def carregar_pdf(pdf_path: str):
    """Extrai o texto de um PDF."""
    reader = PdfReader(pdf_path)
    texto = ""
    for page in reader.pages:
        texto += page.extract_text() or ""
    return texto

def criar_vectorstore(pdf_path: str):
    """Cria e salva o índice vetorial a partir de um PDF."""
    print(f"🔍 Lendo PDF: {pdf_path}")
    texto = carregar_pdf(pdf_path)

    print("✂️ Dividindo texto em chunks...")
    splitter = RecursiveCharacterTextSplitter(chunk_size=1500, chunk_overlap=200)
    chunks = splitter.split_text(texto)

    print("🧠 Gerando embeddings...")
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

    print("💾 Criando e salvando vectorstore...")
    vectorstore = FAISS.from_texts(chunks, embedding=embeddings)
    os.makedirs(VECTORSTORE_PATH, exist_ok=True)
    vectorstore.save_local(VECTORSTORE_PATH)

    print("✅ Vectorstore criado com sucesso!")

if __name__ == "__main__":
    pdf_path = "documento.pdf"  # exemplo local
    criar_vectorstore(pdf_path)


#path = 'https://asimov.academy/'
def carrega_site(path):
    documento_final = ''
    for i in range(5):
        try:
            os.environ['USER_AGENT'] = UserAgent().random
            loader = WebBaseLoader(path, raise_for_status=True)
            lista_documentos = loader.load()
            documento_final = '\n'.join([doc.page_content for doc in lista_documentos])
            break
        except:
            print(f'Erro ao carregar o site {i+1}')
            sleep(3)
            
    if documento_final == '':
        st.error('Não foi possível carregar o site')
        st.stop()
    return documento_final


#path = 'VWhZjr7-69U'
def carrega_youtube(path):
    loader = YoutubeLoader(path, add_video_info=False, language=['pt'])
    lista_documentos = loader.load()
    documento_final = '\n'.join([doc.page_content for doc in lista_documentos])
    return documento_final


#path = 'files_/dataset_colesterol.csv'
def carrega_CSV(path):
    loader = CSVLoader(path)
    lista_documentos = loader.load()
    documento_final = '\n\n'.join([doc.page_content for doc in lista_documentos])
    return documento_final

#path = 'files_/Comunicado_Anprotec_Associados.pdf'
# def carrega_PDF(path):
#    loader = PyPDFLoader(path)
#    lista_documentos = loader.load()
#    documento_final = '\n\n'.join([doc.page_content for doc in lista_documentos])
#    return documento_final


def carrega_TXT(path):
    loader = TextLoader(path)
    lista_documentos = loader.load()
    documento_final = '\n\n'.join([doc.page_content for doc in lista_documentos])
    return documento_final


#documento_final = carrega_TXT(path)
#print(documento_final)


