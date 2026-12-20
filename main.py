from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import os
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.mount("/static",StaticFiles(directory = "static"), name="static")

templates = Jinja2Templates(directory = "templates")

@app.get("/", response_class = HTMLResponse)
def home(request : Request):
    return templates.TemplateResponse(
        request = request,
        name = "index.html",
    )

@app.get("/login", response_class = HTMLResponse)
def login(request : Request):
    return templates.TemplateResponse(
        request = request, 
        name = "login.html",
    )

@app.get("/signup", response_class = HTMLResponse)
def signup(request : Request):
    return templates.TemplateResponse(
        request = request, 
        name = "signup.html",
    )