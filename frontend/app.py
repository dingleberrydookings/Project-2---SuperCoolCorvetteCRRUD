"""Flask frontend for the Corvette API.

This app never touches the database. Every read and write is an HTTP request
to the FastAPI backend (see API_URL).
"""

import os

import requests
from flask import Flask, flash, redirect, render_template, request, url_for

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-only-change-me")


# ------------------------------------------------------------- API plumbing
class ApiError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def _format_detail(detail) -> str:
    """FastAPI returns a string for most errors and a list of dicts for 422s."""
    if isinstance(detail, list):
        parts = []
        for item in detail:
            field = ".".join(str(p) for p in item.get("loc", []) if p != "body")
            parts.append(f"{field}: {item.get('msg', 'invalid value')}")
        return "; ".join(parts)
    return str(detail)


def api(method: str, path: str, **kwargs):
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=5, **kwargs)
    except requests.RequestException as exc:
        raise ApiError(
            503, f"Can't reach the Corvette API at {API_URL}. Start the backend first."
        ) from exc
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise ApiError(response.status_code, _format_detail(detail))
    return None if response.status_code == 204 else response.json()


@app.errorhandler(ApiError)
def handle_api_error(error: ApiError):
    title = "Not found" if error.status == 404 else "Something went wrong"
    return render_template("error.html", title=title, message=error.message), error.status


@app.template_global()
def years(generation: dict) -> str:
    end = generation["year_end"] or "present"
    return f"{generation['year_start']}\u2013{end}"


# --------------------------------------------------------------- form parsing
def _int_or_none(value: str):
    value = value.strip()
    return int(value) if value else None


def parse_generation(form) -> dict:
    return {
        "code": form["code"].strip().upper(),
        "nickname": form["nickname"].strip(),
        "year_start": _int_or_none(form["year_start"]),
        "year_end": _int_or_none(form.get("year_end", "")),
        "description": form.get("description", "").strip(),
    }


def parse_trim(form) -> dict:
    zero_to_sixty = form.get("zero_to_sixty", "").strip()
    return {
        "generation_id": _int_or_none(form["generation_id"]),
        "name": form["name"].strip(),
        "model_year": _int_or_none(form["model_year"]),
        "engine": form["engine"].strip(),
        "horsepower": _int_or_none(form["horsepower"]),
        "torque_lb_ft": _int_or_none(form["torque_lb_ft"]),
        "zero_to_sixty": float(zero_to_sixty) if zero_to_sixty else None,
        "notes": form.get("notes", "").strip(),
    }


def summarize(trims: list[dict]) -> dict:
    times = [t["zero_to_sixty"] for t in trims if t["zero_to_sixty"] is not None]
    return {
        "count": len(trims),
        "max_hp": max((t["horsepower"] for t in trims), default=1),
        "quickest": min(times, default=None),
    }


# -------------------------------------------------------------- generations
@app.get("/")
def index():
    return render_template("index.html", generations=api("GET", "/generations"))


@app.route("/generations/new", methods=["GET", "POST"])
def generation_new():
    values = {}
    if request.method == "POST":
        try:
            values = parse_generation(request.form)
            created = api("POST", "/generations", json=values)
            flash(f"Added {created['code']}.", "ok")
            return redirect(url_for("generation_detail", generation_id=created["id"]))
        except ValueError:
            flash("Years must be whole numbers.", "error")
            values = request.form
        except ApiError as error:
            if error.status not in (409, 422):
                raise
            flash(error.message, "error")
    return render_template("generation_form.html", g=values, editing=False)


@app.get("/generations/<int:generation_id>")
def generation_detail(generation_id: int):
    generation = api("GET", f"/generations/{generation_id}")
    return render_template(
        "generation_detail.html", g=generation, stats=summarize(generation["trims"])
    )


@app.route("/generations/<int:generation_id>/edit", methods=["GET", "POST"])
def generation_edit(generation_id: int):
    generation = api("GET", f"/generations/{generation_id}")
    if request.method == "POST":
        try:
            values = parse_generation(request.form)
            api("PUT", f"/generations/{generation_id}", json=values)
            flash(f"Saved {values['code']}.", "ok")
            return redirect(url_for("generation_detail", generation_id=generation_id))
        except ValueError:
            flash("Years must be whole numbers.", "error")
            generation = {**generation, **request.form}
        except ApiError as error:
            if error.status not in (409, 422):
                raise
            flash(error.message, "error")
            generation = {**generation, **request.form}
    return render_template("generation_form.html", g=generation, editing=True)


@app.post("/generations/<int:generation_id>/delete")
def generation_delete(generation_id: int):
    generation = api("GET", f"/generations/{generation_id}")
    api("DELETE", f"/generations/{generation_id}")
    flash(f"Deleted {generation['code']} and its {len(generation['trims'])} trims.", "ok")
    return redirect(url_for("index"))


# -------------------------------------------------------------------- trims
@app.get("/trims")
def trim_list():
    generation_id = request.args.get("generation_id", type=int)
    params = {"generation_id": generation_id} if generation_id else {}
    trims = api("GET", "/trims", params=params)
    generations = api("GET", "/generations")
    return render_template(
        "trim_list.html",
        trims=trims,
        gens={g["id"]: g for g in generations},
        generations=generations,
        selected=generation_id,
        stats=summarize(trims),
    )


@app.route("/trims/new", methods=["GET", "POST"])
def trim_new():
    generations = api("GET", "/generations")
    values = {"generation_id": request.args.get("generation_id", type=int)}
    if request.method == "POST":
        try:
            values = parse_trim(request.form)
            created = api("POST", "/trims", json=values)
            flash(f"Added {created['name']}.", "ok")
            return redirect(url_for("trim_detail", trim_id=created["id"]))
        except ValueError:
            flash("Check the numbers: year, horsepower, torque and 0-60 must be numeric.", "error")
            values = request.form
        except ApiError as error:
            if error.status not in (404, 422):
                raise
            flash(error.message, "error")
    return render_template("trim_form.html", t=values, generations=generations, editing=False)


@app.get("/trims/<int:trim_id>")
def trim_detail(trim_id: int):
    trim = api("GET", f"/trims/{trim_id}")
    generation = api("GET", f"/generations/{trim['generation_id']}")
    return render_template("trim_detail.html", t=trim, g=generation)


@app.route("/trims/<int:trim_id>/edit", methods=["GET", "POST"])
def trim_edit(trim_id: int):
    trim = api("GET", f"/trims/{trim_id}")
    generations = api("GET", "/generations")
    if request.method == "POST":
        try:
            values = parse_trim(request.form)
            api("PUT", f"/trims/{trim_id}", json=values)
            flash(f"Saved {values['name']}.", "ok")
            return redirect(url_for("trim_detail", trim_id=trim_id))
        except ValueError:
            flash("Check the numbers: year, horsepower, torque and 0-60 must be numeric.", "error")
            trim = {**trim, **request.form}
        except ApiError as error:
            if error.status not in (404, 422):
                raise
            flash(error.message, "error")
            trim = {**trim, **request.form}
    return render_template("trim_form.html", t=trim, generations=generations, editing=True)


@app.post("/trims/<int:trim_id>/delete")
def trim_delete(trim_id: int):
    trim = api("GET", f"/trims/{trim_id}")
    api("DELETE", f"/trims/{trim_id}")
    flash(f"Deleted {trim['name']}.", "ok")
    return redirect(url_for("generation_detail", generation_id=trim["generation_id"]))


if __name__ == "__main__":
    app.run(port=5000, debug=True)
