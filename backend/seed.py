"""Initial content, inserted only when a table is empty."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import GalleryImage, Teaching, Wisdom

COMMONS = "https://commons.wikimedia.org/wiki/File:"

# (title, filename under frontend/images, alt text, author, license, Commons file name, category)
GALLERY = [
    ("Aadiyogi at Isha Yoga Center", "isha-portrait.jpg", "Aadiyogi statue at Isha Yoga Center",
     "Sampreeth S Bhat", "CC BY-SA 4.0", "Adiyogi_Statue_at_Isha_Yoga_center.jpg"),
    ("Under an open sky", "steel.jpg", "Aadiyogi under a wide blue sky",
     "Prabhuthiru57", "CC BY-SA 4.0", "Adiyogi_Shiva_steel_burst_2018.jpg"),
    ("Aadiyogi at night", "night.jpg", "Aadiyogi statue at night",
     "ৰাজদ্বীপ ৰাজবংশী", "CC BY-SA 4.0", "Adiyogi_Shiva_statue_night.jpg"),
    ("Aadiyogi, Chikkaballapur", "chikkaballapur.jpg", "Aadiyogi statue at Chikkaballapur",
     "Pustam.EGR", "CC BY 4.0", "Adiyogi_Shiva_Statue_Chikkaballapur.jpg"),
    ("Devotees at Aadiyogi", "hero.jpg", "Aadiyogi with devotees at its base",
     "Vishyvishal14", "CC BY-SA 4.0", "Adiyogi_at_Isha_Yoga_Centre.jpg"),
    ("The serene face", "isha-wide.jpg", "Close-up of Aadiyogi's face",
     "Yercaud-elango", "CC BY-SA 4.0", "Adiyogi-3-Isha_yoga_centre-coimbatore-India.jpg"),
]

# All taken at the Isha Yoga Centre, Coimbatore
MAHASHIVRATRI = [
    ("Mahashivratri 2017 at Isha", "mahashivratri/isha-mahashivratri-2017.jpg",
     ("Isha Yoga Centre grounds set up with stages and light towers on Mahashivratri day 2017, "
      "the night the Aadiyogi statue was unveiled"),
     "Nandhan k dinesh", "CC BY-SA 4.0", "Aadhiyogi_isha_yoga.jpg"),
    ("Devotees at Aadiyogi", "mahashivratri/isha-adiyogi-devotees.jpg",
     "Devotees walking on the plaza in front of the Aadiyogi statue at the Isha Yoga Centre",
     "Manju Thilagavathi", "CC0", "Isha_temple_view.jpg"),
    ("Entrance to Isha Yoga Centre", "mahashivratri/isha-entrance-gate.jpg",
     "Stone gateway topped with a linga at the entrance of the Isha Yoga Centre",
     "Yercaud-elango", "CC BY-SA 4.0", "Isha_yoga_centre-1-coimbatore-India.jpg"),
    ("Temple at Isha Yoga Centre", "mahashivratri/isha-temple.jpg",
     "Temple at the Isha Yoga Centre with a large guardian figure above its pillared entrance and a linga on the roof",
     "Yercaud-elango", "CC BY-SA 4.0", "Isha_yoga_centre-2-coimbatore-India.jpg"),
    ("Nandi at Isha Yoga Centre", "mahashivratri/isha-nandi.jpg",
     "Large black Nandi bull sculpture at the Isha Yoga Centre",
     "regstuff", "CC BY-SA 3.0", "The_Nandi_sculpture_at_the_Isha_Yoga_Center.jpg"),
    ("Velliangiri foothills", "mahashivratri/velliangiri-foothills.jpg",
     "The forested Velliangiri foothills seen from the Isha Yoga Centre",
     "regstuff", "CC BY-SA 3.0", "Velliangiri_mountains.jpg"),
]

TEACHINGS = [
    ("Inner Engineering", "Yoga as a technology for wellbeing — aligning body, mind, energy and emotion."),
    ("112 Ways", "Methods for every kind of person to move beyond their limitations."),
    ("Self-Transformation", "Liberation is not a gift from above — it is a possibility within every human."),
]

WISDOM = [
    "Aadiyogi offered the possibility of evolving beyond all limitations — not as a teaching, but as a science for every human being.",
    "Yoga is not an exercise; it is a way of aligning yourself with the source of life.",
    "The first yogi did not ask for belief. He offered methods to experience.",
    "Stillness is not the absence of life; it is life at its most intense.",
    "What you seek is not up above — it is within.",
]


def _is_empty(db: Session, model) -> bool:
    return db.scalar(select(func.count()).select_from(model)) == 0


def _seed_gallery(db: Session) -> None:
    """Keep the gallery table in sync with the lists above (matched by filename):
    add photos that are missing, update changed details, remove photos no longer listed.
    This lets photo changes reach databases that were seeded earlier, like production."""
    wanted = {}
    for category, items in (("aadiyogi", GALLERY), ("mahashivratri", MAHASHIVRATRI)):
        for i, (t, f, a, au, lic, src) in enumerate(items):
            wanted[f] = {
                "title": t, "filename": f, "alt": a, "author": au, "license": lic,
                "source_url": COMMONS + src, "sort_order": i, "category": category,
            }

    existing = {img.filename: img for img in db.scalars(select(GalleryImage))}
    for filename, img in existing.items():
        if filename not in wanted:
            db.delete(img)
        else:
            for field, value in wanted[filename].items():
                setattr(img, field, value)
    for filename, fields in wanted.items():
        if filename not in existing:
            db.add(GalleryImage(**fields))


def seed(db: Session) -> None:
    _seed_gallery(db)
    if _is_empty(db, Teaching):
        db.add_all(
            Teaching(title=t, description=d, sort_order=i)
            for i, (t, d) in enumerate(TEACHINGS)
        )
    if _is_empty(db, Wisdom):
        db.add_all(Wisdom(text=t) for t in WISDOM)
    db.commit()
