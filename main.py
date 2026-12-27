from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates
import os
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
import psycopg
from typing import Annotated
from pydantic import StringConstraints
from pwdlib import PasswordHash
from starlette.middleware.sessions import SessionMiddleware
import pandas as pd

import io, base64

# to save browser from crash...
import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt

load_dotenv()

app = FastAPI(docs_url = None, redoc_url = None, openapi_url = None)
app.add_middleware(SessionMiddleware, secret_key = os.getenv("SECRET_KEY"), max_age = 6000)

app.mount("/static",StaticFiles(directory = "static"), name="static")

templates = Jinja2Templates(directory = "templates")

password_hash = PasswordHash.recommended() #using argon2id

# home page homie...
@app.get("/", response_class = HTMLResponse)
def home(request : Request):
    return templates.TemplateResponse(
        request = request,
        name = "index.html",
    )

# login page homie...
@app.get("/login")
def login(request : Request):
    user_id = request.session.get("user_id")
    if user_id:
        return RedirectResponse(
            url = "/analyse", status_code = 303
        )
    
    else:
        return templates.TemplateResponse(
            request = request, 
            name = "login.html"
        )


# sign up page homie...
@app.get("/signup")
def signup(request : Request):
    user_id = request.session.get("user_id")
    if user_id:
        return RedirectResponse(
            url = "/analyse", status_code = 303
        )
    
    else:
        return templates.TemplateResponse(
            request = request, 
            name = "signup.html"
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

#this part is gonna create table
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


# now, let's save some shit
NonEmptyStr = Annotated[str, StringConstraints(strip_whitespace = True, min_length = 1)]

@app.post("/create_account", response_class = HTMLResponse)
def create_account(name : Annotated[NonEmptyStr, Form()], email : Annotated[NonEmptyStr, Form()], user : Annotated[NonEmptyStr, Form()], password : Annotated[NonEmptyStr, Form()], request : Request):
    hashed_pass = password_hash.hash(password)
    
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO users(name, email, user_id, password) VALUES (%s, %s, %s, %s);", (name, email, user, hashed_pass))
                conn.commit()

        return templates.TemplateResponse(
            request = request, 
            name = "welcome_after_signup.html", 
            context = {
                "name" : name
            }
        )

    except psycopg.errors.UniqueViolation:
        return templates.TemplateResponse(
            request = request, 
            name = "signup.html", 
            context = {
                "error" : "Email/User already in use!"
            }
        )

# thing to login to account
@app.post("/login_account")
def login_account(user : Annotated[NonEmptyStr, Form()], password : Annotated[NonEmptyStr, Form()], request : Request):
    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT user_id, password FROM users WHERE user_id = %s;",(user,))
            result = cur.fetchone()
            
            #check if result is None
            if not result:
                return templates.TemplateResponse(
                    request = request, 
                    name = "login.html",
                    context = {
                        'error' : 'User does not exist.'
                    }
                )
            
            hashed_pass = result[1]
            
    
    verified_pass = password_hash.verify(password, hashed_pass)

    if not verified_pass:
        return templates.TemplateResponse(
            request = request, 
            name = "login.html",
            context = {
                "error_2" : "Password is wrong. Try again!"
            }
        )
    
    else:
        request.session.clear()
        request.session["user_id"] = user
        return RedirectResponse(
            url = f"/analyse", status_code = 303
        )


# analyse page for logged in users
@app.get("/analyse",response_class = HTMLResponse)
def analyse(request : Request):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url = "/login", status_code = 303)
    
    else:
        return templates.TemplateResponse(
            request = request, 
            name = "analyse.html", 
            context = {
                "user" : user_id
            }
        )
    

# log out section of navbar
@app.post("/logout")
def logout(request : Request):
    request.session.clear()
    return Response(
        status_code = 200, 
        headers = {"HX-Redirect" : "/login"}
    )


# user transaction table....let's go. 
with get_db_connection() as conn:
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS transaction_table(
            id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, 
            user_id VARCHAR(200) NOT NULL REFERENCES users(user_id), 
            title VARCHAR(80) NOT NULL,
            amount NUMERIC(10,2) NOT NULL,
            context VARCHAR(300) DEFAULT 'Expense',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP, 
            expense_date DATE NOT NULL DEFAULT CURRENT_DATE
            );
            """
        )
        conn.commit()


# creating data for insertion
@app.post("/add_expense")
def add_expense(request: Request, title : str = Form(...), amount : float = Form(...), context : str = Form(...), expense_date : str = Form(...)):
    user_id = request.session.get("user_id")
    if not user_id:
        return RedirectResponse(url = "/login", status_code = 303)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO transaction_table(user_id, title, amount, context, expense_date) VALUES(%s, %s, %s, %s, %s);", (user_id, title, amount, context, expense_date))
            conn.commit()
    
    return Response(
        status_code = 200,
    )


# for generating report 
@app.get("/get_expense_table", response_class = HTMLResponse)
def get_expense_table(request : Request):
    user_id = request.session.get("user_id")
    
    # if user_id has expired...
    if not user_id:
        return RedirectResponse(url = "/login", status_code = 303)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT title, amount, context, expense_date FROM transaction_table WHERE user_id = %s ORDER BY expense_date DESC;",(user_id,))
            rows = cur.fetchall()
            cols = [desc.name for desc in cur.description]
    
    df = pd.DataFrame(rows, columns = ["Title", "Amount", "Category", "Date"])
    df['Amount'] = df['Amount'].astype(float)

    if df.empty:
        htmlcontent = '<p class = "text-gray-500 mt-3"> No Records. </p>'
        return HTMLResponse(
            content = htmlcontent, status_code = 200
        )
    
    else:
        table_html = df.to_html(index = False, classes = "table table-zebra w-full mt-4 bg-white", border=0, justify="left")
        return HTMLResponse(
            content = table_html, status_code = 200
        )


# for exporting csv file
@app.get("/export_csv")
def export_csv(request : Request):
    user_id = request.session.get("user_id")

    if not user_id:
        return RedirectResponse(url = "/login", status_code = 303)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT title, amount, context, expense_date FROM transaction_table WHERE user_id = %s ORDER BY expense_date DESC;",(user_id,))
            rows = cur.fetchall()
    
    df = pd.DataFrame(rows, columns = ["Title", "Amount", "Category", "Date"])
    if df.empty:
        htmlcontent = '<p class = "text-red-600 mt-4" hx-swap-oob = "true" id ="error_export_csv">File is Empty! </p>'
        return HTMLResponse(
            content=htmlcontent, status_code = 200
        )
    
    df['Amount'] = df['Amount'].astype(float)

    csv_data = df.to_csv(index = False)


    return Response(
            content = csv_data, 
            media_type = "text/csv",
            headers = {
                "Content-Disposition" : "attachment; filename = expenses.csv"
            }
        )

@app.get("/analysis_chart")
def analysis_chart(request : Request):
    user_id = request.session.get("user_id")

    if not user_id:
        return RedirectResponse(url = "/login", status_code = 303)

    with get_db_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT title, amount, context, expense_date FROM transaction_table WHERE user_id = %s ORDER BY expense_date DESC;",(user_id,))
            rows = cur.fetchall()
    
    df = pd.DataFrame(rows, columns = ["Title", "Amount", "Category", "Date"])
    df["Amount"] = df["Amount"].astype(float)

    if df.empty:
        html_content = f"""
        <div class="mt-5 space-y-6">
            <div>
                <h1 class="font-bold text-amber-600 underline">1. Top 10 Expenses</h1>
                <p class="font-mono text-sm mb-2">These are top 10 expenses with their name of where it was spent.</p>
                <div class="bg-white p-3 rounded shadow overflow-x-auto">Bar Graph will appear here after expense is added..</div>
            </div>
            <div>
                <h1 class="font-bold text-amber-600 underline">2. Category wise-analysis</h1>
                <p class="font-mono text-sm mb-2">Category wise analysis like expense, hobby, food, movies etc.</p>
                <div class="bg-white p-3 rounded shadow overflow-x-auto">Pie chart will appear here.</div>
            </div>
        </div>"""

        return HTMLResponse(
            content = html_content
        )


    # first graph....
    # barh, for showing top 10 expenses....
    barhdf = df.sort_values(by="Amount", ascending = False)

    plt.barh(barhdf["Title"].head(10), barhdf["Amount"].head(10))
    plt.title("Top 10 expenses")
    plt.xlabel("Amount Spent")
    plt.ylabel("Expense Name")
    plt.gca().invert_yaxis()

    buf = io.StringIO()
    plt.savefig(buf, format = "svg", bbox_inches = "tight")
    plt.close()

    img_bh = buf.getvalue()

    # second graph, pie chart ofc
    buf1 = io.StringIO()
    piedf = df.groupby("Category")["Amount"].sum()

    plt.pie(piedf.values, labels = piedf.index, autopct = "%1.1f%%")
    plt.title("Expense Categories")

    plt.savefig(buf1, format = "svg", bbox_inches = "tight")
    plt.close()
    img_pie = buf1.getvalue()

    html_content = f"""
        <div class="mt-5 space-y-6">
            <div>
                <h1 class="font-bold text-amber-600 underline">1. Top 10 Expenses</h1>
                <p class="font-mono text-sm mb-2">These are top 10 expenses with their name of where it was spent.</p>
                <div class="bg-white p-3 rounded shadow overflow-x-auto">{img_bh}</div>
            </div>
            <div>
                <h1 class="font-bold text-amber-600 underline">2. Category wise-analysis</h1>
                <p class="font-mono text-sm mb-2">Category wise analysis like expense, hobby, food, movies etc.</p>
                <div class="bg-white p-3 rounded shadow overflow-x-auto">{img_pie}</div>
            </div>
        </div>
    
    """

    return HTMLResponse(
        content = html_content, status_code = 200
    )
    

# for contact page
@app.get("/contact", response_class = HTMLResponse)
def contact(request : Request):
    return templates.TemplateResponse(
        request = request, 
        name = "contact.html"
    )

@app.get("/guide", response_class = HTMLResponse)
def guide(request : Request):
    return templates.TemplateResponse(
        request = request, 
        name = "guide.html"
    )