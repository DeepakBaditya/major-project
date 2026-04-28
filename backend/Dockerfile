FROM python:3.11-slim

WORKDIR /app

# Install system dependencies (optional, for some packages)
RUN apt-get update && apt-get install -y build-essential && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

EXPOSE 5000

# Use Gunicorn (recommended)
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]