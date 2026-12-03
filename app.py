
from flask import Flask, render_template, request, redirect
from database import create_connection, create_tables

app = Flask(__name__)

# Create database tables
create_tables()


# Homepage - Display all tickets
@app.route("/")
def home():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM tickets ORDER BY id DESC")

    tickets = cursor.fetchall()

    # Get all test cases
    cursor.execute("SELECT * FROM test_cases ORDER BY id DESC")

    test_cases = cursor.fetchall()

    # Get all bug reports
    cursor.execute("SELECT * FROM bug_reports ORDER BY id DESC")
    bug_reports = cursor.fetchall()

    # Count total tickets
    cursor.execute("SELECT COUNT(*) FROM tickets")
    total_tickets = cursor.fetchone()[0]

    # Count total test cases
    cursor.execute("SELECT COUNT(*) FROM test_cases")
    total_test_cases = cursor.fetchone()[0]

    # Count total bug reports
    cursor.execute("SELECT COUNT(*) FROM bug_reports")
    total_bug_reports = cursor.fetchone()[0]

    # Count tickets by status
    cursor.execute("""
    SELECT status, COUNT(*)
    FROM tickets
    GROUP BY status
    """)

    ticket_status_counts = cursor.fetchall()

    # Count test cases by result
    cursor.execute("""
    SELECT status, COUNT(*)
    FROM test_cases
    GROUP BY status
    """)

    test_case_status_counts = cursor.fetchall()

    # Count bug reports by status
    cursor.execute("""
    SELECT status, COUNT(*)
    FROM bug_reports
    GROUP BY status
    """)

    bug_status_counts = cursor.fetchall()

    connection.close()

    return render_template(
    "index.html",
    tickets=tickets,
    test_cases=test_cases,
    bug_reports=bug_reports,
    total_tickets=total_tickets,
    total_test_cases=total_test_cases,
    total_bug_reports=total_bug_reports,
    ticket_status_counts=ticket_status_counts,
    test_case_status_counts=test_case_status_counts,
    bug_status_counts=bug_status_counts
    )


# IT Support Tickets Page
@app.route("/tickets")
def tickets_page():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM tickets ORDER BY id DESC")

    tickets = cursor.fetchall()

    connection.close()

    return render_template(
        "tickets.html",
        tickets=tickets
    )


# Test Cases Page
@app.route("/test-cases")
def test_cases_page():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM test_cases ORDER BY id DESC")

    test_cases = cursor.fetchall()

    connection.close()

    return render_template(
        "test_cases.html",
        test_cases=test_cases
    )

# Bug Reports Page
@app.route("/bug-reports")
def bug_reports_page():

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM bug_reports ORDER BY id DESC")

    bug_reports = cursor.fetchall()

    connection.close()

    return render_template(
        "bug_reports.html",
        bug_reports=bug_reports
    )

# Add a new ticket
@app.route("/add_ticket", methods=["POST"])
def add_ticket():

    title = request.form["title"]
    description = request.form["description"]
    category = request.form["category"]
    priority = request.form["priority"]

    if not title.strip() or not description.strip():
        return "All fields are required", 400

    allowed_categories = ["Hardware", "Software", "Network", "Other"]

    if category not in allowed_categories:
        return "Invalid ticket category", 400

    allowed_priorities = ["Low", "Medium", "High"]

    if priority not in allowed_priorities:
        return "Invalid ticket priority", 400
    
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO tickets
    (title, description, category, priority, status)
    VALUES (?, ?, ?, ?, ?)
    """, (title, description, category, priority, "Open"))

    connection.commit()
    connection.close()

    return redirect("/tickets")

# Add a new test case
@app.route("/add_test_case", methods=["POST"])
def add_test_case():

    title = request.form["title"]
    description = request.form["description"]
    test_steps = request.form["test_steps"]
    expected_result = request.form["expected_result"]

    if not all([
        title.strip(),
        description.strip(),
        test_steps.strip(),
        expected_result.strip()
    ]):
        return "All fields are required", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO test_cases
    (title, description, test_steps, expected_result, status)
    VALUES (?, ?, ?, ?, ?)
    """, (
        title,
        description,
        test_steps,
        expected_result,
        "Not Run"
    ))

    connection.commit()
    connection.close()

    return redirect("/test-cases")

# Add a new bug report
@app.route("/add_bug", methods=["POST"])
def add_bug():

    title = request.form["title"]
    description = request.form["description"]
    steps_to_reproduce = request.form["steps_to_reproduce"]
    expected_result = request.form["expected_result"]
    actual_result = request.form["actual_result"]
    priority = request.form["priority"]

    if not all([
        title.strip(),
        description.strip(),
        steps_to_reproduce.strip(),
        expected_result.strip(),
        actual_result.strip()
    ]):
        return "All fields are required", 400

    allowed_priorities = ["Low", "Medium", "High", "Critical"]

    if priority not in allowed_priorities:
        return "Invalid bug priority", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    INSERT INTO bug_reports
    (title, description, steps_to_reproduce,
     expected_result, actual_result, priority, status)
    VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        title,
        description,
        steps_to_reproduce,
        expected_result,
        actual_result,
        priority,
        "Open"
    ))

    connection.commit()
    connection.close()

    return redirect("/bug-reports")

# Update bug status
@app.route("/update_bug_status/<int:bug_id>", methods=["POST"])
def update_bug_status(bug_id):

    new_status = request.form["status"]

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if new_status not in allowed_statuses:
        return "Invalid bug status", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    UPDATE bug_reports
    SET status = ?
    WHERE id = ?
    """, (new_status, bug_id))

    connection.commit()
    connection.close()

    return redirect("/bug-reports")

# Edit bug report page
@app.route("/edit_bug/<int:bug_id>")
def edit_bug(bug_id):

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM bug_reports WHERE id = ?",
        (bug_id,)
    )

    bug = cursor.fetchone()

    connection.close()

    if bug is None:
        return "Bug report not found", 404

    return render_template(
        "edit_bug.html",
        bug=bug
    )

# Save edited bug report
@app.route("/save_bug/<int:bug_id>", methods=["POST"])
def save_bug(bug_id):

    title = request.form["title"]
    description = request.form["description"]
    steps_to_reproduce = request.form["steps_to_reproduce"]
    expected_result = request.form["expected_result"]
    actual_result = request.form["actual_result"]
    priority = request.form["priority"]

    if not all([
        title.strip(),
        description.strip(),
        steps_to_reproduce.strip(),
        expected_result.strip(),
        actual_result.strip()
    ]):
        return "All fields are required", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    UPDATE bug_reports
    SET title = ?,
        description = ?,
        steps_to_reproduce = ?,
        expected_result = ?,
        actual_result = ?,
        priority = ?
    WHERE id = ?
    """, (
        title,
        description,
        steps_to_reproduce,
        expected_result,
        actual_result,
        priority,
        bug_id
    ))

    connection.commit()
    connection.close()

    return redirect("/bug-reports")

# Delete bug report
@app.route("/delete_bug/<int:bug_id>", methods=["POST"])
def delete_bug(bug_id):
    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM bug_reports WHERE id = ?",
        (bug_id,)
    )

    connection.commit()
    connection.close()

    return redirect("/bug-reports")

# Update test case result
@app.route("/update_test_result/<int:test_case_id>", methods=["POST"])
def update_test_result(test_case_id):

    new_status = request.form["status"]

    allowed_statuses = ["Not Run", "Pass", "Fail"]

    if new_status not in allowed_statuses:
        return "Invalid test result", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    UPDATE test_cases
    SET status = ?
    WHERE id = ?
    """, (new_status, test_case_id))

    connection.commit()
    connection.close()

    return redirect("/test-cases")


# Edit test case page
@app.route("/edit_test_case/<int:test_case_id>")
def edit_test_case(test_case_id):

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM test_cases WHERE id = ?",
        (test_case_id,)
    )

    test_case = cursor.fetchone()

    connection.close()

    if test_case is None:
        return "Test case not found", 404

    return render_template(
        "edit_test_case.html",
        test_case=test_case
    )

# Save edited test case
@app.route("/save_test_case/<int:test_case_id>", methods=["POST"])
def save_test_case(test_case_id):

    title = request.form["title"]
    description = request.form["description"]
    test_steps = request.form["test_steps"]
    expected_result = request.form["expected_result"]

    if not all([
        title.strip(),
        description.strip(),
        test_steps.strip(),
        expected_result.strip()
    ]):
        return "All fields are required", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    UPDATE test_cases
    SET title = ?,
        description = ?,
        test_steps = ?,
        expected_result = ?
    WHERE id = ?
    """, (
        title,
        description,
        test_steps,
        expected_result,
        test_case_id
    ))

    connection.commit()
    connection.close()

    return redirect("/test-cases")

# Delete test case
@app.route("/delete_test_case/<int:test_case_id>", methods=["POST"])
def delete_test_case(test_case_id):

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM test_cases WHERE id = ?",
        (test_case_id,)
    )

    connection.commit()
    connection.close()

    return redirect("/test-cases")

# Update ticket status
@app.route("/update_status/<int:ticket_id>", methods=["POST"])
def update_status(ticket_id):

    new_status = request.form["status"]

    allowed_statuses = ["Open", "In Progress", "Resolved"]

    if new_status not in allowed_statuses:
        return "Invalid ticket status", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    UPDATE tickets
    SET status = ?
    WHERE id = ?
    """, (new_status, ticket_id))

    connection.commit()
    connection.close()

    return redirect("/tickets")

# Edit ticket page
@app.route("/edit_ticket/<int:ticket_id>")
def edit_ticket(ticket_id):

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM tickets WHERE id = ?",
        (ticket_id,)
    )

    ticket = cursor.fetchone()

    connection.close()

    if ticket is None:
        return "Ticket not found", 404

    return render_template("edit_ticket.html", ticket=ticket)


# Save edited ticket
@app.route("/save_ticket/<int:ticket_id>", methods=["POST"])
def save_ticket(ticket_id):

    title = request.form["title"]
    description = request.form["description"]
    category = request.form["category"]
    priority = request.form["priority"]

    if not all([title.strip(), description.strip()]):
        return "Title and description are required", 400

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute("""
    UPDATE tickets
    SET title = ?,
        description = ?,
        category = ?,
        priority = ?
    WHERE id = ?
    """, (title, description, category, priority, ticket_id))

    connection.commit()
    connection.close()

    return redirect("/tickets")


# Delete ticket
@app.route("/delete_ticket/<int:ticket_id>", methods=["POST"])
def delete_ticket(ticket_id):

    connection = create_connection()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM tickets WHERE id = ?",
        (ticket_id,)
    )

    connection.commit()
    connection.close()

    return redirect("/tickets")

if __name__ == "__main__":
    app.run(debug=True)
