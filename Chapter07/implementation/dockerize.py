#!/usr/bin/env python3
"""A small Flask application based on the Chapter 07 Flask example."""

from flask import Flask, render_template_string, request

app = Flask(__name__)

PAGE = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Student Marks Calculator</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 18px; color: #222; }
    h1 { margin-bottom: 8px; }
    p { color: #555; }
    form, .result { border: 1px solid #ddd; border-radius: 10px; padding: 20px; margin-top: 22px; }
    label { display: block; margin: 14px 0 6px; font-weight: bold; }
    input { width: 100%; box-sizing: border-box; padding: 10px; border: 1px solid #bbb; border-radius: 6px; }
    button { margin-top: 18px; padding: 11px 18px; border: 0; border-radius: 6px; background: #2457a7; color: white; cursor: pointer; }
    .error { color: #a21d1d; font-weight: bold; }
    .result h2 { margin-top: 0; }
    .grade { font-size: 1.25rem; font-weight: bold; }
  </style>
</head>
<body>
  <h1>Student Marks Calculator</h1>
  <p>Enter a student's name and marks in three subjects (each out of 100).</p>
  <form method="post" action="/calculate">
    <label for="student_name">Student name</label>
    <input id="student_name" name="student_name" value="{{ values.name }}" required maxlength="80">
    {% for number in range(1, 4) %}
      <label for="subject{{ number }}">Subject {{ number }} marks</label>
      <input id="subject{{ number }}" name="subject{{ number }}" type="number" min="0" max="100" step="any" value="{{ values.marks[number-1] }}" required>
    {% endfor %}
    <button type="submit">Calculate result</button>
  </form>
  {% if error %}<p class="error" role="alert">{{ error }}</p>{% endif %}
  {% if result %}
    <section class="result" aria-live="polite">
      <h2>Result for {{ result.name }}</h2>
      <p>Total: <strong>{{ result.total }} / 300</strong></p>
      <p>Percentage: <strong>{{ result.percentage }}%</strong></p>
      <p class="grade">Grade: {{ result.grade }}</p>
    </section>
  {% endif %}
</body>
</html>"""


def calculate_result(student_name, marks):
    """Return total, percentage, and grade for three subject marks."""
    total = sum(marks)
    # Grade the rounded value, so the grade always matches the percentage shown.
    percentage = round(total / 3, 2)

    if percentage >= 80:
        grade = "A"
    elif percentage >= 70:
        grade = "B"
    elif percentage >= 60:
        grade = "C"
    elif percentage >= 50:
        grade = "D"
    else:
        grade = "F"

    return {
        "name": student_name,
        "total": round(total, 2),
        "percentage": percentage,
        "grade": grade,
    }


@app.route("/", methods=["GET"])
def home():
    """Show the marks-entry form (extends Chapter 07's hello route)."""
    return render_template_string(PAGE, values={"name": "", "marks": ["", "", ""]}, result=None, error=None)


@app.route("/calculate", methods=["POST"])
def calculate():
    """Validate submitted marks and display the calculated result."""
    name = request.form.get("student_name", "").strip()
    raw_marks = [request.form.get(f"subject{i}", "").strip() for i in range(1, 4)]
    values = {"name": name, "marks": raw_marks}

    if not name:
        return render_template_string(PAGE, values=values, result=None, error="Please enter the student's name."), 400

    try:
        marks = [float(mark) for mark in raw_marks]
    except ValueError:
        return render_template_string(PAGE, values=values, result=None, error="Enter a valid number for every subject."), 400

    # Written as "not in range" so that NaN, which float() accepts, is rejected too.
    if any(not 0 <= mark <= 100 for mark in marks):
        return render_template_string(PAGE, values=values, result=None, error="Each subject mark must be between 0 and 100."), 400

    result = calculate_result(name, marks)
    return render_template_string(PAGE, values=values, result=result, error=None)


if __name__ == "__main__":
    # 0.0.0.0 makes the app reachable from outside the container.
    app.run(host="0.0.0.0", port=5000, debug=False)
