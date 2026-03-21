import os
from dotenv import load_dotenv
from fastapi import FastAPI, Form, status, Request
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

from sqlalchemy import create_engine, Integer, String, Text
from sqlalchemy.orm import (DeclarativeBase, 
                            sessionmaker, 
                            Mapped, 
                            mapped_column)

load_dotenv()
DATABASE_URL = os.environ.get('DATABASE_URL')

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


app = FastAPI()

templates = Jinja2Templates(directory='templates')
app.mount('/static', StaticFiles(directory='static'),name='static')


class Animal(Base):
    __tablename__="animals"
    id: Mapped[int] = mapped_column(Integer,primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    habitat: Mapped[str] = mapped_column(String(100), nullable=False)
    diet: Mapped[str] = mapped_column(String(100),nullable=False)
    description: Mapped[str | None] = mapped_column(Text,nullable=True)


Base.metadata.create_all(bind=engine)


@app.get('/',response_class=HTMLResponse)
async def index(request: Request):
    db = SessionLocal()
    animals = db.query(Animal).all()
    db.close()
    return templates.TemplateResponse(
        "index.html",
        {"request":request,'animals':animals}
    )

@app.get('/add',response_class=HTMLResponse)
async def add_animal(request:Request):
    return templates.TemplateResponse(
        "add_animal.html",
        {'request':request}
    )

@app.post('/add')
async def add_animal(
    name:str = Form(...),
    habitat: str = Form(...),
    diet: str = Form(...),
    description: str = Form ("")
    ):
    db = SessionLocal()
    new_animal = Animal(
        name=name,
        habitat=habitat,
        diet=diet,
        description=description
    )
    db.add(new_animal)
    db.commit()
    db.refresh(new_animal)
    db.close()
    return RedirectResponse(url='/',status_code=status.HTTP_303_SEE_OTHER)

@app.get('/animal/{id}', response_class=HTMLResponse)
async def animal_detail(id:int,request:Request):
    db = SessionLocal()
    animal =db.query(Animal).filter(Animal.id == id).first()
    db.close()
    if animal:
        return templates.TemplateResponse(
            'animal_detail.html',
            {'request':request, 'animal':animal}
        )
    return HTMLResponse(content='Animal not found', status_code=404)

@app.post("/delete/{id}")
async def delete_animal(id: int):
    db = SessionLocal()
    animal = db.query(Animal).filter(Animal.id == id).first()
    if animal:
        db.delete(animal)
        db.commit()
    db.close()
    return RedirectResponse(url='/', status_code=status.HTTP_303_SEE_OTHER)
