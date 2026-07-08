from fastapi import FastAPI,HTTPException,Depends,Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
import secrets
from sqlalchemy.orm import Session
import models
from auth import hash_password,verify_password,create_access_token
from database import LocalSession,eng
from typing import Optional
from fastapi.security import OAuth2PasswordRequestForm,OAuth2PasswordBearer
from jose import jwt,JWTError
from auth import SECRET_KEY,ALGORITHM,ACCESS_TOKEN_EXPIRE_MINUTES


models.Base.metadata.create_all(bind=eng)

app = FastAPI()

app.mount('/static',StaticFiles(directory="static"),name="static")
templates = Jinja2Templates(directory="templates")

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="login"
)

class UserCreate(BaseModel):
    username:str
    email:EmailStr
    password:str

class shortURL(BaseModel):
    short_url:str
    alias:Optional[str] = None

class URLSTATS(BaseModel):
    url:str
    code:str
    clicks:int

#Homepage - index contains input fields
@app.get('/home')
def homepage(request : Request):
    return templates.TemplateResponse(request=request,name="index.html")

#Login - Login fields
@app.get('/')
def loginpage(request : Request):
    return templates.TemplateResponse(request=request,name="login.html")

#Function to create the shortened url
def shorturl():
    code = secrets.token_urlsafe(6)
    return code

#start a db session
def getdb():
    db=LocalSession()
    try:
        yield db
    finally:
        db.close()


#if alias is provided - code is alias else the generated code
@app.post("/api/shorten")
def genshorturl(payload:shortURL,db:Session = Depends(getdb)): 
    if payload.alias:
        code = payload.alias
    else:
        code = shorturl()
    newurl = models.URLs(code=code,url=payload.short_url,clicks=0) 
    db.add(newurl)
    db.commit()
    return {'short_url':code}
    


#redirects the user to the site
@app.get("/{code}")
def redirectuser(code: str,db: Session=Depends(getdb)):
    data = db.query(models.URLs).filter(models.URLs.code == code).first()

    if not data:
        raise HTTPException(status_code=404, detail="short url not found")
    data.clicks+=1
    db.commit()
    return RedirectResponse(url=data.url)

#contains url click stats
@app.get("/stats/{code}")
def getstats(code:str,db:Session = Depends(getdb)):
    data = db.query(models.URLs).filter(models.URLs.code == code).first()

    if not data:
        raise HTTPException(
            status_code=404,
            detail="URL not found"
        )
    
    return {
        'url':data.url,
        'code':data.code,
        'clicks': data.clicks
    }

#register endpoint
@app.post("/register")
def register(user:UserCreate,db:Session = Depends(getdb)):
    existing = db.query(models.User).filter(
        models.User.username == user.username
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Username already exists"
        )

    db_user = models.User(
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password)
    )

    db.add(db_user)
    db.commit()

    return {"message": "User created"}

#login endpoint
@app.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(getdb)
):

    user = db.query(models.User).filter(
        models.User.username == form_data.username
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    if not verify_password(
        form_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    token = create_access_token(
        {"sub": user.username}
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }

def get_current_user( token: str = Depends(oauth2_scheme), db: Session = Depends(getdb) ):

    credentials_exception = HTTPException(
        status_code=401,
        detail="Invalid token"
    )

    try:
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    user = db.query(models.User).filter(
        models.User.username == username
    ).first()

    if user is None:
        raise credentials_exception

    return user