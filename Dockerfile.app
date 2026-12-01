FROM python:3.12-slim

WORKDIR /app

COPY app/requirements.txt ./app/

RUN pip install -r ./app/requirements.txt

COPY app/ ./app/

EXPOSE 8000

CMD ["fastapi", "run", "app/main.py", "--host", "0.0.0.0", "--port", "8000"]
