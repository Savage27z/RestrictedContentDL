FROM python:3.12-slim-bookworm
WORKDIR /app
ENV PYTHONUNBUFFERED=1
RUN useradd --create-home bot
COPY owner_test.py /app/owner_test.py
USER bot
CMD ["python", "-u", "owner_test.py"]
