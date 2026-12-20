import pytest
from sqlalchemy import text

from backend.database import engine

# ---------- Health ----------

def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "connected"}


# ---------- Gallery ----------

def test_gallery_returns_seeded_images(client):
    res = client.get("/api/gallery")
    assert res.status_code == 200
    images = res.json()
    assert len(images) == 12
    assert {img["category"] for img in images} == {"aadiyogi", "mahashivratri"}
    for img in images:
        assert img["url"].startswith("/images/")
        assert img["author"]
        assert img["license"].startswith(("CC BY", "CC0"))
        assert img["source_url"].startswith("https://commons.wikimedia.org/")


@pytest.mark.parametrize(("category", "count"), [("aadiyogi", 6), ("mahashivratri", 6), ("unknown", 0)])
def test_gallery_filter_by_category(client, category, count):
    images = client.get("/api/gallery", params={"category": category}).json()
    assert len(images) == count
    assert all(img["category"] == category for img in images)


def test_seed_adds_new_photos_to_existing_database(client):
    """A DB seeded before Mahashivratri photos existed (like production) gets them on next start."""
    from backend.database import SessionLocal
    from backend.seed import seed

    with engine.begin() as conn:
        conn.execute(text("DELETE FROM gallery_images WHERE category = 'mahashivratri'"))
    assert client.get("/api/gallery", params={"category": "mahashivratri"}).json() == []

    with SessionLocal() as db:
        seed(db)
        seed(db)  # running twice must not create duplicates

    assert len(client.get("/api/gallery", params={"category": "mahashivratri"}).json()) == 6
    assert len(client.get("/api/gallery").json()) == 12


def test_seed_removes_photos_no_longer_listed(client):
    """Photos dropped from seed.py (e.g. replaced ones) disappear from an existing DB on next start."""
    from backend.database import SessionLocal
    from backend.seed import seed

    with engine.begin() as conn:
        conn.execute(text(
            "INSERT INTO gallery_images (title, filename, alt, author, license, source_url, sort_order, category) "
            "VALUES ('Old', 'mahashivratri/old-photo.jpg', 'old', 'someone', 'CC BY-SA 4.0', 'x', 99, 'mahashivratri')"
        ))
    with SessionLocal() as db:
        seed(db)

    urls = [img["url"] for img in client.get("/api/gallery").json()]
    assert "/images/mahashivratri/old-photo.jpg" not in urls
    assert len(urls) == 12


def test_mahashivratri_photos_are_from_isha(client):
    images = client.get("/api/gallery", params={"category": "mahashivratri"}).json()
    assert all("/images/mahashivratri/" in img["url"] for img in images)
    assert "/images/mahashivratri/isha-mahashivratri-2017.jpg" in [img["url"] for img in images]


def test_gallery_image_files_exist(client):
    for img in client.get("/api/gallery").json():
        res = client.get(img["url"])
        assert res.status_code == 200, f"missing image file: {img['url']}"
        assert res.headers["content-type"] == "image/jpeg"


# ---------- Teachings ----------

def test_teachings(client):
    res = client.get("/api/teachings")
    assert res.status_code == 200
    teachings = res.json()
    assert [t["title"] for t in teachings] == ["Inner Engineering", "112 Ways", "Self-Transformation"]


# ---------- Wisdom ----------

def test_random_wisdom(client):
    res = client.get("/api/wisdom/random")
    assert res.status_code == 200
    body = res.json()
    assert isinstance(body["id"], int)
    assert body["text"]


# ---------- Reflections ----------

def test_reflections_empty_at_start(client):
    res = client.get("/api/reflections")
    assert res.status_code == 200
    assert res.json() == []


def test_create_reflection(client):
    res = client.post("/api/reflections", json={"name": "  Prashant ", "message": " Om Namah Shivaya "})
    assert res.status_code == 201
    body = res.json()
    assert body["name"] == "Prashant"          # whitespace trimmed
    assert body["message"] == "Om Namah Shivaya"
    assert "created_at" in body

    listed = client.get("/api/reflections").json()
    assert [r["id"] for r in listed] == [body["id"]]


def test_reflections_newest_first_and_limit(client):
    for i in range(3):
        client.post("/api/reflections", json={"name": f"user{i}", "message": f"msg {i}"})

    listed = client.get("/api/reflections").json()
    assert [r["name"] for r in listed] == ["user2", "user1", "user0"]

    limited = client.get("/api/reflections", params={"limit": 2}).json()
    assert len(limited) == 2


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "   ", "message": "hello"},       # blank name
        {"name": "Ravi", "message": "   "},        # blank message
        {"name": "a" * 61, "message": "hello"},    # name too long
        {"name": "Ravi", "message": "x" * 501},    # message too long
        {"message": "hello"},                      # name missing
        {"name": "Ravi"},                          # message missing
    ],
)
def test_create_reflection_rejects_invalid_input(client, payload):
    res = client.post("/api/reflections", json=payload)
    assert res.status_code == 422
    assert client.get("/api/reflections").json() == []   # nothing saved


@pytest.mark.parametrize("limit", [0, 101, "abc"])
def test_reflections_invalid_limit(client, limit):
    res = client.get("/api/reflections", params={"limit": limit})
    assert res.status_code == 422


# ---------- Frontend ----------

@pytest.mark.parametrize("path", ["/", "/css/style.css", "/js/app.js"])
def test_frontend_files_served(client, path):
    res = client.get(path)
    assert res.status_code == 200
