from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
import os
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import psycopg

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


# to check the password 
@app.post("/check-password", response_class = HTMLResponse)
def check_password(password : str = Form(""), confirm_password : str = Form("")):
    if confirm_password == "":
        return HTMLResponse("", status_code = 200)
    
    elif password != confirm_password:
        htmlcontent = """
        <p class="text-red-500 text-sm mb-4">
        Password doesn't match, lil bro!
         </p>
         <button type="submit" class="btn btn-primary px-2" id="submit_button" hx-swap-oob = "true" disabled> Create Account </button>
        """
        return HTMLResponse(content = htmlcontent, status_code = 200)

    else:
        htmlcontent = """
        <p class="text-green-600 text-sm mb-4">
        You did it!
        </p>
        <button type="submit" class="btn btn-primary px-2" id="submit_button" hx-swap-oob = "true"> Create Account </button>
        """
        return HTMLResponse(content = htmlcontent, status_code = 200)



#to establish a databse connecton. 
def get_db_connection():
    return psycopg.connect(
        conninfo = os.getenv("DATABASE_URL")
    )

with get_db_connection() as conn:
    with conn.cursor() as cur:
        cur.execute('''
        CREATE TABLE IF NOT EXISTS users(
        name VARCHAR(100),
        email VARCHAR(250) UNIQUE,
        user_id VARCHAR(200) PRIMARY KEY,
        password VARCHAR(300)
        );
        ''')
        conn.commit()
