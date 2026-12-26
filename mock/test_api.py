import unittest
from concurrent.futures import ThreadPoolExecutor
from server import create_app, spec, resolve, OAS30Validator


class Contract(unittest.TestCase):
    def test_swagger_docs_and_openapi_routes(self):
        app = create_app()
        client = app.test_client()

        docs = client.get("/docs")
        self.assertEqual(docs.status_code, 200)
        self.assertIn(b"SwaggerUIBundle", docs.data)
        self.assertIn(b"/openapi.yaml", docs.data)
        self.assertIn(b"swagger-ui-dist@5.18.2", docs.data)

        contract = client.get("/openapi.yaml")
        self.assertEqual(contract.status_code, 200)
        self.assertIn(b"openapi: 3.0.3", contract.data)
        self.assertEqual(contract.mimetype, "application/yaml")

    def test_workflow(self):
        app = create_app()
        routes = {
            o["operationId"]: (m, p, o)
            for p, methods in resolve(spec["paths"]).items()
            for m, o in methods.items()
        }
        seen = set()
        tokens = {}

        def call(
            name,
            user="",
            body=None,
            code=200,
            i=0,
            target="student01",
            query=None,
            owner=None,
        ):
            m, path, op = routes[name]
            headers = {"Authorization": "Bearer " + tokens[user]} if user else {}
            r = app.test_client().open(
                "/api" + path.format(u=owner or user, s=target, id=i),
                method=m,
                headers=headers,
                json=body,
                query_string=query,
            )
            self.assertEqual(r.status_code, code, (name, r.data))
            if code < 300:
                seen.add(name)
            if code == 204:
                self.assertFalse(r.data)
                return
            schema = op["responses"][str(code)]["content"]["application/json"]["schema"]
            OAS30Validator(
                schema, format_checker=OAS30Validator.FORMAT_CHECKER
            ).validate(r.json)
            return r.json

        s, e, f, m = "student01", "employee01", "employee02", "manager01"

        def login(user, password="demo-only", code=200):
            result = call(
                "login",
                body=dict(role=user[:-2], username=user, password=password),
                code=code,
            )
            if code == 200:
                tokens[user] = result["accessToken"]

        for user in (s, e, f, m, "student03"):
            login(user)
        call("employees", code=401)
        call("employees", s, code=403)
        call("myLoans", s, owner="student02", code=403)
        self.assertEqual(call("studentCount")["count"], 3)
        self.assertEqual(call("guestStats")["activeLoans"], 1)
        self.assertEqual(len(call("guestBooks", query={"title": "soft"})), 3)
        self.assertEqual(
            len(call("searchBooks", s, query=dict(title="soft", year=2016))), 2
        )
        self.assertEqual(call("studentReport", e, target="student02")["lateReturns"], 1)
        self.assertEqual(call("studentStats", m)["topLate"][0]["username"], "student02")
        self.assertEqual(call("loanStats", m)["meanDays"], 5)
        new = dict(username="new", password="demo", name="تست")
        call("addEmployee", m, new, 201)
        call("addEmployee", m, new, 409)
        new["studentNumber"] = "001"
        call("register", "", new, 201)
        call("register", "", new, 409)
        book = call(
            "addBook", e, dict(title="X", year=2000, isbn="001", author="Y"), 201
        )
        call("editBook", e, {}, 400, i=book["id"])
        call("editBook", e, {"title": "Z"}, i=book["id"])
        b = dict(bookId=7, start="2026-12-12", end="2026-12-19")
        call("requestLoan", s, dict(b, end="2026-02-30"), 400)
        call("requestLoan", s, dict(b, end="2026-12-11"), 400)
        call("requestLoan", "student03", b, 403)
        call("setActive", e, dict(active=False))
        call("requestLoan", s, b, 403)
        call("setActive", e, dict(active=True))
        self.assertEqual(call("requestLoan", s, b, 201)["id"], 31)
        self.assertEqual(len(call("pendingRequests", e)), 4)
        call("approveLoan", e, code=409, i=30)
        call("approveLoan", e, code=404, i=99)
        self.assertEqual(call("approveLoan", e, code=201, i=31)["id"], 45)
        call("approveLoan", e, code=409, i=31)
        call("requestLoan", s, b, 409)
        self.assertEqual(len(call("activeLoans", e)), 2)
        call("returnLoan", f, i=45)
        call("returnLoan", f, i=45, code=409)
        self.assertEqual(call("myLoans", s)[0]["receivedBy"], f)
        self.assertEqual(call("returnLoan", f, i=43)["lateDays"], 2)
        self.assertEqual(call("employees", m)[1]["received"], 3)

        def approve(i):
            return (
                app.test_client()
                .post(
                    f"/api/employees/{e}/loan-requests/{i}/approve",
                    headers={"Authorization": "Bearer " + tokens[e]},
                )
                .status_code
            )

        with ThreadPoolExecutor(2) as pool:
            self.assertEqual(sorted(pool.map(approve, [28, 29])), [201, 409])
        self.assertEqual(len(call("activeLoans", e)), 1)
        for user in (s, e, m):
            call(
                user[:-2] + "Password",
                user,
                dict(oldPassword="demo-only", newPassword="changed"),
                204,
            )
            login(user, code=401)
            login(user, "changed")
        self.assertEqual(seen, set(routes))


if __name__ == "__main__":
    unittest.main()
