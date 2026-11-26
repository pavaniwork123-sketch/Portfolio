from fastapi import FastAPI,Request,Form,Depends,Response
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import Column,Integer,String,create_engine
from sqlalchemy.orm import declarative_base,sessionmaker
from fastapi.staticfiles import StaticFiles
templates=Jinja2Templates(directory="htmlfiles")
url="sqlite:///./messages.db"
engine=create_engine(url=url)
LocalSession=sessionmaker(bind=engine)
def get_db():
    db=LocalSession()
    try:
        yield db
    finally:
        db.close()
Base=declarative_base()
app=FastAPI()
app.mount("/static",StaticFiles(directory="static"),name="static")
class Message(Base):
    __tablename__="Messages"
    id=Column(Integer,primary_key=True,autoincrement=True,index=True)
    name=Column(String(30),nullable=False)
    email=Column(String(50),nullable=False)
    context=Column(String(100),nullable=False)
    message=Column(String(300),nullable=False)
Base.metadata.create_all(bind=engine)
@app.get('/')
def home(request:Request):
    theme_value=request.cookies.get("theme","light")
    return templates.TemplateResponse(
        request=request,
        name="portfolio.html",
        context={
                "theme":theme_value
                }
    )
@app.post("/storemessages")
def send_message(request:Request,
                 name:str=Form(...),
                 email:str=Form(...),
                 Context:str=Form(...),
                 message:str=Form(...),db=Depends(get_db)):
    msg=Message(name=name,email=email,context=Context,message=message)
    db.add(msg)
    db.commit()
    return templates.TemplateResponse(
        name="portfolio.html",
        request=request
    )
@app.get("/change-theme/{theme}")
def changetheme(response:Response,theme:str):
    response=RedirectResponse("/",status_code=303)
    response.set_cookie(
        key="theme",
        value=theme,
        max_age=60*60*24
        )
    return response