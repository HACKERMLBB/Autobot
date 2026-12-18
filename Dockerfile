FROM python:3.11-slim

# ffmpeg install කරනවා - record කරන්න අනිවාර්යයි
RUN apt-get update && apt-get install -y ffmpeg && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Railway එකෙන් PORT එක auto දෙනවා, main.py එක ඒක ගන්නවා
CMD ["python", "main.py"]
