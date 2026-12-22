from app import create_app


def test_main_flows_and_isolation():
    app = create_app({"TESTING": True, "WTF_CSRF_ENABLED": False, "SECRET_KEY": "t",
                      "SQLALCHEMY_DATABASE_URI": "sqlite://"})
    a, b = app.test_client(), app.test_client()
    assert a.get("/").status_code == 302
    for client, email in ((a, "a@x.com"), (b, "b@x.com")):
        client.post("/register", data={"name": "S", "email": email, "password": "password1"})
    a.post("/tasks", data={"title": "Maths", "priority": "high", "deadline": "2027-01-01"})
    assert b"Maths" in a.get("/tasks?status=pending&priority=high").data
    assert b.get("/tasks/1").status_code == 404
    assert b.post("/tasks/1/delete").status_code == 404
    a.post("/tasks/1", data={"title": "Physics", "priority": "low"})
    a.post("/tasks/1/toggle")
    assert b"Physics" in a.get("/tasks?status=completed").data
    a.post("/study", data={"subject": "DSA"})
    assert b"Stop and save" in a.get("/study").data
    a.post("/study")
    assert b"DSA" in a.get("/study").data
    a.post("/profile", data={"name": "Asha", "goal": "60", "timezone": "Asia/Kolkata"})
    assert b"Asha" in a.get("/").data
    assert a.get("/profile").status_code == 200
    a.post("/logout")
    assert a.get("/").status_code == 302
    a.post("/login", data={"email": "a@x.com", "password": "password1"})
    assert a.get("/").status_code == 200
