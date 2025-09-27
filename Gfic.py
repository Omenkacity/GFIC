from flask import Flask, request, redirect, url_for, render_template_string
import os

app = Flask(__name__)

# ---------------------- CONFIG ----------------------
SKEW_PROTECTION = False
COLD_START_PREVENTION = False

if not SKEW_PROTECTION:
    print("⚠️ Skew Protection is DISABLED")
if not COLD_START_PREVENTION:
    print("⚠️ Cold Start Prevention is DISABLED")

# ---------------------- IN-MEMORY DB ----------------------
students = []
subjects = []
results = {}

# ---------------------- HELPERS ----------------------
def calculate_grade(total):
    if total >= 70: return "A"
    elif total >= 60: return "B"
    elif total >= 50: return "C"
    elif total >= 45: return "D"
    elif total >= 40: return "E"
    else: return "F"

def calculate_remark(grade):
    remarks = {
        "A": "Excellent", "B": "Very Good", "C": "Good",
        "D": "Fair", "E": "Pass", "F": "Fail"
    }
    return remarks.get(grade, "")

# ---------------------- BASE TEMPLATE ----------------------
layout = """
<!DOCTYPE html>
<html>
<head>
  <title>School Result Portal</title>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
  <style>
    body { font-family: Arial, sans-serif; margin: 0; display: flex; }
    .sidebar { width: 250px; background: #2c3e50; color: white; height: 100vh; padding: 20px; }
    .sidebar h2 { text-align: center; }
    .sidebar a { display: block; color: white; padding: 10px; text-decoration: none; margin: 10px 0; }
    .sidebar a:hover { background: #34495e; }
    .content { flex: 1; padding: 20px; }
    table, th, td { border: 1px solid black; border-collapse: collapse; padding: 5px; }
    .btn { padding: 6px 12px; background: green; color: white; border: none; cursor: pointer; }
  </style>
</head>
<body>
  <div class="sidebar">
    <h2><i class="fa fa-school"></i> School Portal</h2>
    <a href="/"><i class="fa fa-home"></i> Dashboard</a>
    <a href="/students"><i class="fa fa-user-graduate"></i> Students</a>
    <a href="/subjects"><i class="fa fa-book"></i> Subjects</a>
    <a href="/results"><i class="fa fa-clipboard"></i> Results</a>
    <a href="/reports"><i class="fa fa-print"></i> Reports</a>
    <a href="/errors"><i class="fa fa-bug"></i> Error Codes</a>
  </div>
  <div class="content">
    {% block content %}{% endblock %}
  </div>
</body>
</html>
"""

# ---------------------- ROUTES ----------------------
@app.route("/")
def index():
    return render_template_string(
        "{% extends layout %}{% block content %}<h1>Dashboard</h1><p>Welcome to the School Result Management System.</p>{% endblock %}",
        layout=layout
    )

@app.route("/students", methods=["GET", "POST"])
def manage_students():
    if request.method == "POST":
        name = request.form["name"]
        class_name = request.form["class"]
        students.append({"name": name, "class": class_name})
        return redirect(url_for("manage_students"))
    return render_template_string(
        """
        {% extends layout %}
        {% block content %}
        <h1>Manage Students</h1>
        <form method="post">
          Name: <input type="text" name="name" required><br>
          Class: 
          <select name="class">
            <option>JS1</option><option>JS2</option><option>JS3</option>
            <option>SS1</option><option>SS2</option><option>SS3</option>
          </select><br>
          <button type="submit" class="btn">Add Student</button>
        </form>
        <hr>
        <h2>Student List</h2>
        <ul>
        {% for s in students %}
          <li>{{s.name}} - {{s.class}}</li>
        {% endfor %}
        </ul>
        {% endblock %}
        """, layout=layout, students=students
    )

@app.route("/subjects", methods=["GET", "POST"])
def manage_subjects():
    if request.method == "POST":
        subject = request.form["subject"]
        if subject not in subjects:
            subjects.append(subject)
        return redirect(url_for("manage_subjects"))
    return render_template_string(
        """
        {% extends layout %}
        {% block content %}
        <h1>Manage Subjects</h1>
        <form method="post">
          Subject: <input type="text" name="subject" required>
          <button type="submit" class="btn">Add Subject</button>
        </form>
        <hr>
        <h2>Subjects List</h2>
        <ul>
        {% for sub in subjects %}
          <li>{{sub}}</li>
        {% endfor %}
        </ul>
        {% endblock %}
        """, layout=layout, subjects=subjects
    )

@app.route("/results", methods=["GET", "POST"])
def manage_results():
    if request.method == "POST":
        class_name = request.form["class"]
        subject = request.form["subject"]
        student_name = request.form["student"]
        ca = int(request.form["ca"])
        exam = int(request.form["exam"])
        total = ca + exam
        grade = calculate_grade(total)
        remark = calculate_remark(grade)

        key = (class_name, subject)
        if key not in results:
            results[key] = []
        results[key].append({
            "student": student_name,
            "ca": ca,
            "exam": exam,
            "total": total,
            "grade": grade,
            "remark": remark
        })
        return redirect(url_for("manage_results"))
    return render_template_string(
        """
        {% extends layout %}
        {% block content %}
        <h1>Enter Results</h1>
        <form method="post">
          Class: 
          <select name="class">
            <option>JS1</option><option>JS2</option><option>JS3</option>
            <option>SS1</option><option>SS2</option><option>SS3</option>
          </select><br>
          Subject: 
          <select name="subject">
            {% for sub in subjects %}
              <option>{{sub}}</option>
            {% endfor %}
          </select><br>
          Student: 
          <select name="student">
            {% for s in students %}
              <option>{{s.name}}</option>
            {% endfor %}
          </select><br>
          CA: <input type="number" name="ca" required><br>
          Exam: <input type="number" name="exam" required><br>
          <button type="submit" class="btn">Save Result</button>
        </form>
        <hr>
        <h2>Saved Results</h2>
        {% for key, res_list in results.items() %}
          <h3>{{key[0]}} - {{key[1]}}</h3>
          <table>
            <tr><th>Student</th><th>CA</th><th>Exam</th><th>Total</th><th>Grade</th><th>Remark</th></tr>
            {% for r in res_list %}
              <tr>
                <td>{{r.student}}</td><td>{{r.ca}}</td><td>{{r.exam}}</td>
                <td>{{r.total}}</td><td>{{r.grade}}</td><td>{{r.remark}}</td>
              </tr>
            {% endfor %}
          </table>
        {% endfor %}
        {% endblock %}
        """, layout=layout, students=students, subjects=subjects, results=results
    )

@app.route("/reports")
def reports():
    return render_template_string(
        """
        {% extends layout %}
        {% block content %}
        <h1>Reports</h1>
        <p>Click "Print" in your browser to generate a PDF copy.</p>
        {% for key, res_list in results.items() %}
          <h3>Class: {{key[0]}}, Subject: {{key[1]}}</h3>
          <table>
            <tr><th>Student</th><th>CA</th><th>Exam</th><th>Total</th><th>Grade</th><th>Remark</th></tr>
            {% for r in res_list %}
              <tr>
                <td>{{r.student}}</td><td>{{r.ca}}</td><td>{{r.exam}}</td>
                <td>{{r.total}}</td><td>{{r.grade}}</td><td>{{r.remark}}</td>
              </tr>
            {% endfor %}
          </table>
          <br>
        {% endfor %}
        {% endblock %}
        """, layout=layout, results=results
    )

@app.route("/errors")
def errors():
    error_codes = [
        "BODY_NOT_A_STRING_FROM_FUNCTION", "DEPLOYMENT_BLOCKED", "DEPLOYMENT_DELETED",
        "DEPLOYMENT_DISABLED", "DEPLOYMENT_NOT_FOUND", "DEPLOYMENT_NOT_READY_REDIRECTING",
        "DEPLOYMENT_PAUSED", "DNS_HOSTNAME_EMPTY", "DNS_HOSTNAME_NOT_FOUND",
        "EDGE_FUNCTION_INVOCATION_FAILED", "EDGE_FUNCTION_INVOCATION_TIMEOUT",
        "FUNCTION_INVOCATION_FAILED", "FUNCTION_INVOCATION_TIMEOUT",
        "FUNCTION_PAYLOAD_TOO_LARGE", "FUNCTION_RESPONSE_PAYLOAD_TOO_LARGE",
        "INFINITE_LOOP_DETECTED", "INVALID_IMAGE_OPTIMIZE_REQUEST", "INVALID_REQUEST_METHOD",
        "MIDDLEWARE_INVOCATION_FAILED", "MIDDLEWARE_INVOCATION_TIMEOUT",
        "NO_RESPONSE_FROM_FUNCTION", "NOT_FOUND", "RESOURCE_NOT_FOUND",
        "ROUTER_CANNOT_MATCH", "SANDBOX_NOT_FOUND", "SANDBOX_STOPPED", "TOO_MANY_FORKS",
        "URL_TOO_LONG", "FUNCTION_THROTTLED", "INTERNAL_CACHE_ERROR",
        "INTERNAL_FUNCTION_NOT_FOUND", "INTERNAL_UNEXPECTED_ERROR"
    ]
    return render_template_string(
        """
        {% extends layout %}
        {% block content %}
        <h1>Error Codes Reference</h1>
        <p>Dropdown of possible deployment & runtime errors.</p>
        {% for e in error_codes %}
          <details>
            <summary>{{e}}</summary>
            <p>Description for {{e}} will be here.</p>
          </details>
        {% endfor %}
        {% endblock %}
        """, layout=layout, error_codes=error_codes
    )

# ---------------------- RUN ----------------------
if __name__ == "__main__":
    app.run(debug=True)
