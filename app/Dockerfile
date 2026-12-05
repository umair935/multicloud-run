FROM python:3.13-alpine
RUN adduser -D -u 10001 app
WORKDIR /app
COPY main.py .
USER 10001
ENV PORT=8080 PYTHONUNBUFFERED=1
EXPOSE 8080
CMD ["python", "main.py"]
