import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from supabase import create_client, Client

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# Supabase client
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ---------- ROUTES ----------

@app.route("/")
def home():
    if "user_id" in session:
        # Fetch all clubs from the database
        clubs_result = supabase.table("clubs").select("*").execute()
        clubs = clubs_result.data
        return render_template("dashboard.html", username=session["username"], clubs=clubs)
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        result = supabase.table("users").select("*").eq("username", username).execute()

        if result.data:
            user = result.data[0]
            if check_password_hash(user["password_hash"], password):
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                flash("Login successful!", "success")
                return redirect(url_for("home"))
        
        flash("Invalid username or password", "danger")

    return render_template("login.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        existing = supabase.table("users").select("*").eq("username", username).execute()
        if existing.data:
            flash("User already exists!", "danger")
            return redirect(url_for("register"))

        hashed_pw = generate_password_hash(password)

        supabase.table("users").insert({"username": username, "password_hash": hashed_pw}).execute()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out!", "info")
    return redirect(url_for("login"))

@app.route("/create-club", methods=["GET", "POST"])
def create_club():
    if "user_id" not in session:
        flash("You must be logged in to create a club.", "danger")
        return redirect(url_for("login"))

    if request.method == "POST":
        club_name = request.form.get("club_name")
        description = request.form.get("description")

        try:
            supabase.table("clubs").insert({
                "name": club_name, 
                "description": description,
                "created_by": session["user_id"]
            }).execute()
            flash("Club created successfully!", "success")
            return redirect(url_for("home"))
        except Exception as e:
            flash(f"Error creating club: {e}", "danger")
        
    return render_template("create_club.html")

if __name__ == "__main__":
    app.run(debug=True)