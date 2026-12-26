"""Local, single-process teaching mock. Only synthetic accounts belong here."""

import json, re, secrets
from datetime import date
from pathlib import Path
from threading import RLock
import yaml
from flask import Flask, Response, jsonify, request, send_file
from flask_cors import CORS
from openapi_schema_validator import OAS30Validator
from werkzeug.security import generate_password_hash, check_password_hash

ROOT = Path(__file__).resolve().parents[1]
spec = yaml.safe_load((ROOT / "docs/api/openapi.yaml").read_text())
components = spec["components"]
day = date.fromisoformat


def resolve(value):
    if isinstance(value, list):
        return [resolve(x) for x in value]
    if not isinstance(value, dict):
        return value
    if "$ref" in value:
        _, _, section, key = value["$ref"].split("/")
        return resolve(components[section][key])
    return {k: resolve(v) for k, v in value.items()}


class Failure(Exception):
    def __init__(self, status, reason=None):
        self.status = status
        self.reason = reason


def find(rows, key, value):
    for row in rows:
        if row[key] == value:
            return row
    raise Failure(404)


class Library:
    def __init__(self):
        data = json.loads((ROOT / "fixtures/library.json").read_text())
        self.today = data["today"]
        self.books = data["books"]
        self.students = data["students"]
        self.staff = data["employees"]
        self.pending = data["pending"]
        self.loans = data["loans"]
        self.registrar = data["registeredBy"]
        self.sessions = {}
        self.passwords = {}
        for role, rows in [
            ("student", self.students),
            ("employee", self.staff),
            ("manager", [{"username": data["manager"]}]),
        ]:
            for row in rows:
                self.passwords[role, row["username"]] = generate_password_hash(
                    "demo-only"
                )

    def stats(self, u):
        history = [x for x in self.loans if x["student"] == u]
        return dict(
            username=u,
            totalLoans=len(history),
            activeLoans=sum("returned" not in x for x in history),
            overdue=sum(x.get("overdue", False) for x in history),
            lateReturns=sum(x.get("lateDays", 0) > 0 for x in history),
        )

    def run(self, op, b, p, q, actor):
        u = actor[1]
        if op == "login":
            key = b["role"], b["username"]
            if key not in self.passwords or not check_password_hash(
                self.passwords[key], b["password"]
            ):
                raise Failure(401)
            token = secrets.token_urlsafe()
            self.sessions[token] = key
            return dict(
                accessToken=token, tokenType="Bearer", role=key[0], username=key[1]
            )
        if op.endswith("Password"):
            if not check_password_hash(self.passwords[actor], b["oldPassword"]):
                raise Failure(400, "invalidCurrent")
            self.passwords[actor] = generate_password_hash(b["newPassword"])
            return None
        if op in ("register", "addEmployee"):
            student = op == "register"
            key = ("student" if student else "employee", b["username"])
            if key in self.passwords:
                raise Failure(409, "duplicateUsername")
            self.passwords[key] = generate_password_hash(b.pop("password"))
            b.update(
                dict(active=True)
                if student
                else dict(registered=0, approved=0, received=0)
            )
            (self.students if student else self.staff).append(b)
            return b
        if op == "employees":
            return self.staff
        if op == "studentCount":
            return dict(count=len(self.students))
        active = [x for x in self.loans if "returned" not in x]
        if op == "guestStats":
            return dict(
                students=len(self.students),
                books=len(self.books),
                totalLoans=len(self.loans),
                activeLoans=len(active),
            )
        if op == "activeLoans":
            return active
        if op == "pendingRequests":
            return self.pending
        if op == "myLoans":
            return [x for x in self.loans if x["student"] == u]
        if op == "loanStats":
            days = [
                (day(x["returned"]) - day(x["start"])).days
                for x in self.loans
                if "returned" in x
            ]
            return dict(
                requests=len(self.pending) + len(self.loans),
                totalLoans=len(self.loans),
                meanDays=sum(days) / len(days) if days else 0,
            )
        if op == "studentStats":
            rows = [self.stats(x["username"]) for x in self.students]
            top = sorted(
                (x for x in rows if x["lateReturns"]),
                key=lambda x: (-x["lateReturns"], x["username"]),
            )
            return dict(students=rows, topLate=top[:10])
        if op in ("setActive", "studentReport"):
            student = find(self.students, "username", p["s"])
            if op == "setActive":
                student.update(b)
                return student
            return dict(
                **self.stats(p["s"]),
                history=[x for x in self.loans if x["student"] == p["s"]]
            )
        if op in ("guestBooks", "searchBooks"):
            rows = [
                x
                for x in self.books
                if all(
                    x[k] == v if k == "year" else v.casefold() in x[k].casefold()
                    for k, v in q.items()
                )
            ]
            if op == "guestBooks":
                return [
                    {k: x[k] for k in ("title", "author", "year", "isbn")} for x in rows
                ]
            return rows
        if op == "requestLoan":
            if not find(self.students, "username", u)["active"]:
                raise Failure(403, "inactive")
            if day(b["end"]) < day(b["start"]):
                raise Failure(400, "invalidRange")
            if not find(self.books, "id", b["bookId"])["available"]:
                raise Failure(409, "unavailable")
            ids = [r["id"] for r in self.pending] + [x["requestId"] for x in self.loans]
            row = dict(**b, id=max(ids, default=0) + 1, student=u, status="Pending")
            self.pending.append(row)
            return row
        staff = find(self.staff, "username", u)
        if op == "addBook":
            row = dict(**b, id=max(x["id"] for x in self.books) + 1, available=True)
            self.books.append(row)
            self.registrar[str(row["id"])] = u
            staff["registered"] += 1
            return row
        i = p["id"]
        if op == "editBook":
            book = find(self.books, "id", i)
            book.update(b)
            for x in self.loans:
                if x["bookId"] == i:
                    x["title"] = book["title"]
            return book
        if op == "approveLoan":
            if any(x["requestId"] == i for x in self.loans):
                raise Failure(409, "alreadyApproved")
            r = find(self.pending, "id", i)
            book = find(self.books, "id", r["bookId"])
            if not book["available"]:
                raise Failure(409, "unavailable")
            if (day(self.today) - day(r["start"])).days not in (0, 1):
                raise Failure(409, "outsideWindow")
            loan = {
                **r,
                "id": max(x["id"] for x in self.loans) + 1,
                "requestId": i,
                "title": book["title"],
                "status": "OnLoan",
                "approvedBy": u,
                "overdue": r["end"] < self.today,
            }
            self.pending.remove(r)
            self.loans.append(loan)
            book["available"] = False
            staff["approved"] += 1
            return loan
        if op == "returnLoan":
            x = find(self.loans, "id", i)
            if "returned" in x:
                raise Failure(409, "alreadyReturned")
            find(self.books, "id", x["bookId"])["available"] = True
            x.pop("overdue")
            x.update(
                status="Returned",
                returned=self.today,
                receivedBy=u,
                lateDays=max(0, (day(self.today) - day(x["end"])).days),
            )
            staff["received"] += 1
            return x
        raise Failure(500)


def dispatch(lib, operation, p):
    actor = (None, None)
    try:
        if "x-roles" in operation:
            scheme, _, token = request.headers.get("Authorization", "").partition(" ")
            if scheme.lower() != "bearer" or token not in lib.sessions:
                raise Failure(401)
            actor = lib.sessions[token]
            if actor[0] not in operation["x-roles"] or p.get("u", actor[1]) != actor[1]:
                raise Failure(403)
        q = request.args.to_dict()
        params = operation.get("parameters", [])
        if set(q) - {x["name"] for x in params if x["in"] == "query"}:
            raise Failure(400)
        for param in params:
            k = param["name"]
            source = p if param["in"] == "path" else q
            if k not in source:
                continue
            schema = param["schema"]
            if schema["type"] == "integer":
                if not re.fullmatch("[0-9]{1,19}", source[k]):
                    raise Failure(400)
                source[k] = int(source[k])
            if not OAS30Validator(schema).is_valid(source[k]):
                raise Failure(400)
        b = request.get_json(silent=True)
        if "requestBody" in operation:
            schema = operation["requestBody"]["content"]["application/json"]["schema"]
            if not OAS30Validator(
                schema, format_checker=OAS30Validator.FORMAT_CHECKER
            ).is_valid(b):
                raise Failure(400)
        result = lib.run(operation["operationId"], b, p, q, actor)
        code = next(int(k) for k in operation["responses"] if k.startswith("2"))
        return ("", 204) if code == 204 else (jsonify(result), code)
    except Failure as err:
        media = operation["responses"][str(err.status)]["content"]["application/json"]
        body = (
            media.get("examples", {})
            .get(err.reason, {})
            .get("value", media.get("example"))
        )
        if not body:
            body = components["responses"]["E" + str(err.status)]["content"][
                "application/json"
            ]["example"]
        return (
            jsonify(body),
            err.status,
            ({"WWW-Authenticate": "Bearer"} if err.status == 401 else {}),
        )


def create_app():
    app = Flask(__name__)
    app.json.ensure_ascii = False
    CORS(app, origins=[r"^http://(localhost|127[.]0[.]0[.]1)(:[0-9]+)?$"])

    @app.get("/openapi.yaml")
    def openapi_document():
        return send_file(
            ROOT / "docs/api/openapi.yaml",
            mimetype="application/yaml",
            conditional=True,
        )

    @app.get("/docs")
    def swagger_ui():
        return Response(
            """<!doctype html>
<html lang="fa" dir="rtl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>مستندات API کتابخانه</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.18.2/swagger-ui.css">
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.18.2/swagger-ui-bundle.js"></script>
  <script>
    window.ui = SwaggerUIBundle({
      url: "/openapi.yaml",
      dom_id: "#swagger-ui",
      deepLinking: true,
      persistAuthorization: false,
      displayRequestDuration: true
    });
  </script>
</body>
</html>""",
            mimetype="text/html",
        )

    lib = Library()
    lock = RLock()
    for path, methods in resolve(spec["paths"]).items():
        for method, operation in methods.items():

            def view(operation=operation, **params):
                with lock:
                    return dispatch(lib, operation, params)

            app.add_url_rule(
                "/api" + path.replace("{", "<").replace("}", ">"),
                operation["operationId"],
                view,
                methods=[method],
            )
    return app


if __name__ == "__main__":
    create_app().run(port=4010)
