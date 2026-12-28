# EnderZ
It's a personal expense tracker. It follows immutable ledger policy inspired from Indian UPI apps, where deleting what you have sent is not allowed. It's a complete hypermedia-driven application which means that not a single line of js has been written.

**Demo link:** https://ender-z.vercel.app/

![Main Page](static/images/quickshot_261228_013004.png)

## Tech Stack:
1. FastAPI
2. Jinja2
3. HTML5
4. HTMX
5. Tailwind CSS
6. Psycopg3 / Psycopg['Standard'] for `Cloud PostgreSQL`
7. Argon2id from **pwdlib**
8. Pandas
9. Matplotlib
10. StringIO
11. Starlette.sessions.middleware

## Demo Video

https://github.com/user-attachments/assets/0350292f-d30d-4a23-bf2b-b9ac8ad01351


## Features : 
1. FastAPI backend providing insane speed. 
2. HTMX providing js like support directly in html. 
3. Cloud PostgreSQL from `Prisma Superbase` for database security.
4. Immutable ledger for database integrity. 
6. Custom auth support. 
7. HX-Trigger to give you instant update in graph, report and .csv file.
8. Starlette middleware session provides cookie age for 10 hours. 
9. Argon2id brings industry standard password security.

## A look into Analysis tab:
1. Transaction : to add data

![Transaction](static/images/quickshot_261228_013149.png)

2. Analysis : to see chart like `barh` or `pie`.

![Analysis](static/images/quickshot_261228_013208.png)

3. Reports : to see history of expenses.

![Reports](static/images/quickshot_261228_013225.png)

4. Export : to export file in .csv format

![Export](static/images/quickshot_261228_013232.png)

## Limitations:
1. Strict email validation is still required :
- email domain validation
- verification through otp

2. Adding redis
3. Bad UI/UX. 

## If you want to run it offline:
**Required setup:**
1. Have postgresql database url
2. Add your simple long string

(Check `.env.example`)

```bash
git clone https://github.com/govindrkumar/EnderZ
cd EnderZ
uv sync
uv run fastapi dev main.py
```

## Credits
1. For footer : https://daisyui.com/components/footer/?lang=en
2. For svg icons : google ai overview
3. For cloud postgresql : https://console.prisma.io/

## License
*For the first time, I have made modification in `BSD Clause 3.0 New or Revised License` to restrict ai models from getting trained on my coding pattern.*

## Contribution
Feel free to fork, pull request or make a new project. 

## Contact
Mail me if you have advice for me : [Link](mailto:govindkumar123gksingh@gmail.com)
