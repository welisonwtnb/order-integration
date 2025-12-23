FROM python:3.11-slim

# Metadados
LABEL maintainer="seu-email@exemplo.com"
LABEL description="Sistema de Integração de Pedidos"

# Variáveis de ambiente
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Diretório de trabalho
WORKDIR /app

# Dependências do sistema (se necessário)
RUN apt-get update && apt-get install -y \
    libpq-dev \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Copia apenas requirements primeiro (cache layer)
COPY requirements.txt .

# Instala dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Copia o resto do código
COPY . .

# Cria diretórios necessários
RUN mkdir -p /app/data /app/reports /app/logs

# Usuário não-root (segurança)
RUN useradd -m -u 1000 appuser && \
    chown -R appuser:appuser /app
USER appuser

# Comando padrão
CMD ["python", "-m", "src.main"]
