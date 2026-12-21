FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 HOME=/tmp PYTHONPATH=/project
WORKDIR /project
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && mkdir data artifacts && chown 10001:10001 data artifacts
COPY app app
COPY shop shop
COPY tests tests
COPY eval eval
USER 10001:10001
CMD ["streamlit","run","app/chat.py","--server.address=0.0.0.0","--server.headless=true","--browser.gatherUsageStats=false"]
