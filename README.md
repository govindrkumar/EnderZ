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

## License
*For the first time, I have made modification in `BSD Clause 3.0 New or Revised License to strict ai models from getting trained on my coding pattern.*

## Contribution
Feel free to fork, pull request or make a new project. 

## Contact
Mail me if you have advice for me : [Link](mailto:govindkumar123gksingh@gmail.com)