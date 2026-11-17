FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY seed_products.py seed_products.json ./
RUN mkdir -p uploads
EXPOSE 8000
CMD ["sh", "-c", "python seed_products.py && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
