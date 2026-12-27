import os
import re
import mysql.connector
from mysql.connector import Error
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash
)

app = Flask(__name__)

app.secret_key = os.environ.get(
    "FLASK_SECRET_KEY",
    "bloodconnect-development-secret"
)

# ---------------- DATABASE CONNECTION ----------------

def get_db():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        port=int(os.environ.get("DB_PORT", "3306")),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        database=os.environ.get("DB_NAME")
    )


# ---------------- HOME PAGE ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- DONOR REGISTRATION ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "GET":
        return render_template("register.html")

    # Get form information
    name = request.form.get("name", "").strip()
    age_input = request.form.get("age", "").strip()
    blood_group = request.form.get("blood_group", "").strip().upper()
    phone = request.form.get("phone", "").strip()
    email = request.form.get("email", "").strip()
    city = request.form.get("city", "").strip()
    state = request.form.get("state", "").strip()

    available = 1 if request.form.get("available") else 0

    # Check required fields
    if not all([
        name, age_input, blood_group,
        phone, city, state
    ]):
        flash("Please fill in all required fields.")
        return render_template("register.html")

    # Validate age
    try:
        age = int(age_input)
    except ValueError:
        flash("Please enter a valid age.")
        return render_template("register.html")

    if age < 18 or age > 65:
        flash("Donor age must be between 18 and 65.")
        return render_template("register.html")

    # Validate blood group
    valid_groups = [
        "A+", "A-", "B+", "B-",
        "AB+", "AB-", "O+", "O-"
    ]

    if blood_group not in valid_groups:
        flash("Please select a valid blood group.")
        return render_template("register.html")

    # Validate phone
    if not re.fullmatch(r"[0-9+\-\s]{7,20}", phone):
        flash("Please enter a valid phone number.")
        return render_template("register.html")

    # Validate email if provided
    if email and not re.fullmatch(
        r"[^@\s]+@[^@\s]+\.[^@\s]+", email
    ):
        flash("Please enter a valid email address.")
        return render_template("register.html")

    conn = None
    cur = None

    try:
        conn = get_db()
        cur = conn.cursor()

        query = """
            INSERT INTO donors
            (
                name,
                age,
                blood_group,
                phone,
                email,
                city,
                state,
                available
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            name,
            age,
            blood_group,
            phone,
            email,
            city,
            state,
            available
        )

        cur.execute(query, values)

        donor_id = cur.lastrowid

        conn.commit()

        print("DONOR REGISTERED SUCCESSFULLY:", donor_id)

        return redirect(
            url_for("donor_detail", donor_id=donor_id)
        )

    except Error as e:

        if conn and conn.is_connected():
            conn.rollback()

        print("MYSQL DONOR REGISTRATION ERROR:", repr(e))

        flash("Database error. Please check the VS Code terminal.")

    except Exception as e:

        if conn and conn.is_connected():
            conn.rollback()

        print("DONOR REGISTRATION ERROR:", repr(e))

        flash("Something went wrong. Please try again.")

    finally:

        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()

    return render_template("register.html")


# ---------------- SEARCH DONORS ----------------

@app.route("/search")
def search():

    group = request.args.get("blood_group", "").strip().upper()
    city = request.args.get("city", "").strip()
    state = request.args.get("state", "").strip()

    donors = []

    conn = None
    cur = None

    if group:

        try:
            conn = get_db()
            cur = conn.cursor(dictionary=True)

            query = """
                SELECT
                    id,
                    name,
                    blood_group,
                    city,
                    state,
                    phone
                FROM donors
                WHERE blood_group = %s
                AND available = 1
            """

            params = [group]

            if city:
                query += " AND city LIKE %s"
                params.append("%" + city + "%")

            if state:
                query += " AND state LIKE %s"
                params.append("%" + state + "%")

            cur.execute(query, tuple(params))

            donors = cur.fetchall()

        except Error as e:
            print("DONOR SEARCH ERROR:", repr(e))
            flash("Could not search donors. Check database connection.")

        finally:
            if cur:
                cur.close()

            if conn and conn.is_connected():
                conn.close()

    return render_template(
        "search_results.html",
        donors=donors,
        group=group,
        city=city,
        state=state
    )


# ---------------- DONOR DETAILS ----------------

@app.route("/donor/<int:donor_id>")
def donor_detail(donor_id):

    conn = None
    cur = None

    try:
        conn = get_db()
        cur = conn.cursor(dictionary=True)

        cur.execute(
            "SELECT * FROM donors WHERE id = %s",
            (donor_id,)
        )

        donor = cur.fetchone()

        if donor:
            return render_template(
                "donor_detail.html",
                donor=donor
            )

    except Error as e:
        print("DONOR DETAIL ERROR:", repr(e))
        flash("Could not retrieve donor details.")

    finally:
        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()

    return render_template("not_found.html"), 404


# ---------------- EMERGENCY BLOOD REQUEST ----------------

@app.route("/request-blood", methods=["GET", "POST"])
def request_blood():

    if request.method == "GET":
        return render_template("request_blood.html")

    patient_name = request.form.get(
        "patient_name", ""
    ).strip()

    blood_group = request.form.get(
        "blood_group", ""
    ).strip().upper()

    units_input = request.form.get(
        "units", "1"
    ).strip()

    hospital = request.form.get(
        "hospital", ""
    ).strip()

    city = request.form.get(
        "city", ""
    ).strip()

    contact = request.form.get(
        "contact", ""
    ).strip()

    urgency = request.form.get(
        "urgency", "Urgent"
    ).strip()

    valid_groups = [
        "A+", "A-", "B+", "B-",
        "AB+", "AB-", "O+", "O-"
    ]

    if not all([
        patient_name,
        blood_group,
        hospital,
        city,
        contact
    ]):
        flash("Please complete all required fields.")
        return render_template("request_blood.html")

    if blood_group not in valid_groups:
        flash("Please select a valid blood group.")
        return render_template("request_blood.html")

    try:
        units = int(units_input)

        if units < 1:
            raise ValueError

    except ValueError:
        flash("Please enter a valid number of units.")
        return render_template("request_blood.html")

    conn = None
    cur = None

    try:
        conn = get_db()
        cur = conn.cursor()

        query = """
            INSERT INTO blood_requests
            (
                patient_name,
                blood_group,
                units,
                hospital,
                city,
                contact,
                urgency
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """

        values = (
            patient_name,
            blood_group,
            units,
            hospital,
            city,
            contact,
            urgency
        )

        cur.execute(query, values)
        conn.commit()

        print("BLOOD REQUEST SAVED:", cur.lastrowid)

        return render_template("request_success.html")

    except Error as e:
    
                print("BLOOD REQUEST DATABASE ERROR:", e)
                flash("Could not save request. Please check your database connection.")

        
    except Exception as e:

        if conn and conn.is_connected():
            conn.rollback()

        print("REQUEST ERROR:", repr(e))

        flash("Something went wrong. Please try again.")

    finally:

        if cur:
            cur.close()

        if conn and conn.is_connected():
            conn.close()

    return render_template("request_blood.html")


# ---------------- 404 ERROR PAGE ----------------

@app.errorhandler(404)
def page_not_found(error):
    return render_template("not_found.html"), 404


# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    import os
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=False
    )
