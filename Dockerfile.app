FROM python:3.12-slim

WORKDIR /app

COPY app/requirements.txt .

# For deployment
#RUN pip install --no-cache-dir -r requirements.txt

RUN pip install -r requirements.txt


COPY app/ .

EXPOSE 8000


CMD ["fastapi", "run", "main.py", "--host", "0.0.0.0", "--port", "8000"]