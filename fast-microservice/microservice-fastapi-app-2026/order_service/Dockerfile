FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt ./
RUN pip install -r requirements.txt

COPY . .

EXPOSE 8003
CMD ["uvicorn", "main:app", "--port", "8003", "--host", "0.0.0.0"]