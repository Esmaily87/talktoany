# Use uma imagem base Python oficial. 3.11 é a versão que você usa.
FROM python:3.11-slim

# Define o diretório de trabalho dentro do container
WORKDIR /app

# Copia os arquivos de dependência para o container
# Você precisa criar um arquivo requirements.txt a partir do seu pyproject.toml
COPY requirements.txt .

# Instala as dependências
RUN pip install --no-cache-dir -r requirements.txt

# Copia o restante do código do seu app para o container
COPY . .

# Expõe a porta que o Streamlit usa (padrão é 8501)
EXPOSE 8501

# Comando para rodar o app Streamlit quando o container iniciar
# Substitua 'seu_app.py' pelo nome do seu arquivo principal
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
