FROM python:3.12-slim


WORKDIR /app

COPY requerements.txt . 

RUN pip install -r requerements.txt

COPY . .

EXPOSE 8000

CMD [ "uvicorn","app:app","--host","0.0.0.0","--port","8000" ]



