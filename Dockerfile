FROM python:3.12-slim
RUN useradd -m appuser
WORKDIR /app
COPY app/ app/
USER appuser
CMD ["python", "-m", "app.predict", "--age", "45", "--income-k", "90", "--tenure-yrs", "5"]
