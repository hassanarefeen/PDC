# Chapter 07 – Student Marks Calculator

A small practical application that extends the Flask example from Chapter 07, **How to Containerize a Python Application**.

The original example creates a Flask app, defines a route with `@app.route("/")`, returns a response from a Python function, and runs the app on port `5000`. This project keeps that structure and adds a useful marks-calculation feature.

## Features

- Enter a student's name and marks for three subjects.
- Calculate total marks out of 300.
- Calculate percentage.
- Assign a grade using the following scale:

| Percentage | Grade |
|---|---|
| 80–100 | A |
| 70–79.99 | B |
| 60–69.99 | C |
| 50–59.99 | D |
| Below 50 | F |

- Validate that every subject mark is between 0 and 100.
- Run locally with Python or inside Docker.

## Project files

```text
Chapter07_Student_Marks_Calculator/
├── dockerize.py       # Flask routes and marks calculation function
├── requirements.txt   # Python dependency
├── Dockerfile         # Instructions to build the container image
└── README.md          # Project and execution instructions
```

## Run locally

Python 3.9 or newer is recommended.

1. Open a terminal in this project folder.
2. Create and activate a virtual environment (optional but recommended).

   **Windows PowerShell:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   **Linux/macOS:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start the application:
   ```bash
   python dockerize.py
   ```
5. Open <http://127.0.0.1:5000> in your browser.

## Run with Docker

Make sure Docker is installed and the Docker daemon is running.

1. Build the image from this folder:
   ```bash
   docker build -t chapter07-marks-calculator .
   ```
2. Start a container:
   ```bash
   docker run -d --name marks-calculator -p 5000:5000 chapter07-marks-calculator
   ```
3. Open <http://localhost:5000> in your browser.
4. View container logs if needed:
   ```bash
   docker logs marks-calculator
   ```
5. Stop and remove the container when finished:
   ```bash
   docker stop marks-calculator
   docker rm marks-calculator
   ```

If port `5000` is already in use, change the host-side port, for example `-p 5001:5000`, and open <http://localhost:5001>.

## How the Chapter 07 implementation is reused

| Chapter 07 element | How this project uses it |
|---|---|
| `Flask(__name__)` | Creates the Flask application. |
| `@app.route("/")` | The home route displays the marks-entry form. |
| Python route function | `home()` returns the page; `calculate()` handles submitted marks. |
| Flask response | `render_template_string()` returns the HTML page and result. |
| Host and port | The app listens on `0.0.0.0:5000`, so Docker can expose it. |
| `requirements.txt` | Lists Flask as the dependency. |
| `Dockerfile` | Installs dependencies, copies the app, exposes port 5000, and starts it. |

The added `calculate_result()` function performs the total, percentage, and grade calculation. The `/calculate` route receives the form submission and calls that function.

## Example

For marks of `85`, `75`, and `90`:

- Total = 250 / 300
- Percentage = 83.33%
- Grade = A

## Notes

- This is a small demonstration project; it does not save student records to a database.
- The grade thresholds are simple example rules and can be changed in `calculate_result()`.
- The development server is used for this learning project, not production deployment.
