from fastapi import FastAPI

from app.routers import auth, categories, expenses, reports

app = FastAPI(
    title="Personal Expense Tracker API",
    description="API for managing personal expenses and categories with user authentication",
    version="2.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Personal Expense Tracker API",
        "status": "Running successfully"
    }


app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(expenses.router)
app.include_router(reports.router)
