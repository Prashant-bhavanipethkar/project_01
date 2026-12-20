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

MAHASHIVRATRI = [
    ("Brihadisvara Temple on Mahashivratri", "mahashivratri/brihadisvara-temple.jpg",
     "Brihadisvara Temple in Thanjavur lit up at dusk during Maha Shivaratri",
     "Rainer Halama", "CC BY-SA 4.0", "Brihadisvara_Temple_during_Maha_Shivaratri-WUS03611_(edit).jpg"),
    ("Decorated Shivalinga", "mahashivratri/decorated-shivalinga.jpg",
     "Shivalinga adorned with marigolds, cloth and bel leaves during Maha Shivaratri rituals",
     "Suvan Singh", "CC BY-SA 4.0", "Decorated_Shivalinga_during_Maha_Shivaratri_Rituals.jpg"),
    ("Devotees at Pashupatinath", "mahashivratri/pashupatinath-shrine.jpg",
     "Devotees gathered around a flower-covered shrine at Pashupatinath Temple, Kathmandu",
     "Bijay Chaurasia", "CC BY-SA 4.0",
     "Maha_Shivaratri_Celebrations_at_Pashupatinath_Temple,_Kathmandu,_Nepal-070A6728.jpg"),
    ("A sadhu's blessing", "mahashivratri/sadhu-blessing.jpg",
     "A sadhu blessing a devotee at Pashupatinath Temple during Maha Shivaratri",
     "Bijay Chaurasia", "CC BY-SA 4.0",
     "Sadhu_Giving_Blessings_to_a_Devotee_During_Maha_Shivaratri_at_Pashupatinath_Temple,_Kathmandu,_Nepal-070A6924.jpg"),
    ("Sacred fire (homa)", "mahashivratri/homa-yagya.jpg",
     "Logs of a sacred homa fire on a colourful rangoli during Maha Shivaratri",
     "Bijay Chaurasia", "CC BY-SA 4.0", "Homa_yagya_during_Maha_Shivaratri_in_Nepal-070A2846.jpg"),
    ("Shiva Panchayan Mandir", "mahashivratri/shiva-panchayan-mandir.jpg",
     "Shiva Panchayan Mandir in Kapan, Kathmandu, decorated with saffron flags for Mahashivaratri",
     "Bijay Chaurasia", "CC BY-SA 4.0",
     "Shiva_Panchayan_Mandir_during_Mahashivaratri_-_Kapan,_Kathmandu_2025-070A2898.jpg"),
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
    """Add any gallery photo not yet in the DB (matched by filename),
    so new photos also reach databases that were seeded earlier."""
    existing = set(db.scalars(select(GalleryImage.filename)))
    for category, items in (("aadiyogi", GALLERY), ("mahashivratri", MAHASHIVRATRI)):
        for i, (t, f, a, au, lic, src) in enumerate(items):
            if f not in existing:
                db.add(GalleryImage(title=t, filename=f, alt=a, author=au, license=lic,
                                    source_url=COMMONS + src, sort_order=i, category=category))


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
