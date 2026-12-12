import os
from datetime import datetime
from pathlib import Path
from typing import TypedDict
from flask.typing import ResponseReturnValue
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}


class User(TypedDict):
    age: int
    country: str
    image: str | None


users: dict[str, User] = {
    "Alice": {"age": 25, "country": "USA", "image": None},
    "Bob": {"age": 30, "country": "UK", "image": None},
    "Charlie": {"age": 35, "country": "Australia", "image": None},
}

app = Flask(__name__)


@app.errorhandler(404)
def page_not_found(_error: Exception) -> ResponseReturnValue:
    return render_template("404.html"), 404


@app.errorhandler(500)
def internal_server_error(_error: Exception) -> ResponseReturnValue:
    return render_template("500.html"), 500


@app.route("/")
def index() -> ResponseReturnValue:
    name = request.args.get("name", "Guest")

    if not name:
        name = "Alice"

    current_time = datetime.now().strftime("%H:%M:%S")

    return render_template(
        "index.html",
        title="Home",
        user_name=name,
        current_time=current_time,
        users=users,
    )


@app.route("/form")
def show_form() -> ResponseReturnValue:
    return render_template("form.html")


@app.route("/all-users")
def all_users() -> ResponseReturnValue:
    return render_template("all_users.html", users=users)


@app.route("/greet/<name>")
def greet(name: str) -> ResponseReturnValue:
    current_time = datetime.now().strftime("%H:%M:%S")

    return render_template(
        "index.html",
        title="Greeting",
        user_name=name,
        current_time=current_time,
        users=users,
    )


@app.route("/post/<int:post_id>")
def show_post(post_id: int) -> str:
    return f"Post {post_id}"


@app.route("/update-country", methods=["GET", "POST"])
def update_country() -> ResponseReturnValue:
    if request.method == "POST":
        username = request.form.get("username")
        country = request.form.get("country")

        if not username or username not in users:
            return (
                f"User {username} not found. " '<a href="/update-country">Try again</a>'
            )

        if not country:
            return "Please enter a country."

        users[username]["country"] = country

        return (
            f"Country of {username} updated to {country}. "
            '<a href="/all-users">Show all users</a>'
        )

    return render_template("update_country.html")


@app.route("/upload-image", methods=["GET", "POST"])
def upload_image() -> ResponseReturnValue:
    if request.method == "POST":
        username = request.form.get("username")
        image = request.files.get("image")

        if not username or username not in users:
            return "User not found."

        if image is None or not image.filename:
            return "No image selected."

        filename = secure_filename(image.filename)

        if not filename:
            return "Invalid filename."

        extension = os.path.splitext(filename)[1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            return "Invalid file type."

        upload_folder = Path(__file__).resolve().parent / "static" / "images" / "users"

        upload_folder.mkdir(parents=True, exist_ok=True)

        stored_filename = f"{username.lower()}{extension}"
        image_path = upload_folder / stored_filename

        image.save(str(image_path))

        users[username]["image"] = stored_filename

        return render_template("upload_success.html", username=username)

    return render_template("upload_image.html", users=users)


if __name__ == "__main__":
    app.run(debug=True)
