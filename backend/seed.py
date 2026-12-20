"""Initial content, inserted only when a table is empty."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import GalleryImage, Teaching, Wisdom

COMMONS = "https://commons.wikimedia.org/wiki/File:"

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


def seed(db: Session) -> None:
    if _is_empty(db, GalleryImage):
        db.add_all(
            GalleryImage(title=t, filename=f, alt=a, author=au, license=lic,
                         source_url=COMMONS + src, sort_order=i)
            for i, (t, f, a, au, lic, src) in enumerate(GALLERY)
        )
    if _is_empty(db, Teaching):
        db.add_all(
            Teaching(title=t, description=d, sort_order=i)
            for i, (t, d) in enumerate(TEACHINGS)
        )
    if _is_empty(db, Wisdom):
        db.add_all(Wisdom(text=t) for t in WISDOM)
    db.commit()
