from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Event, User
from schemas import EventCreate, EventResponse, UserCreate, UserResponse


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Event Logger", lifespan=lifespan)


@app.get("/health")
def health():
    """Return a simple OK payload for load balancers and uptime checks."""
    return {"status": "ok"}


@app.post("/users", response_model=UserResponse, status_code=201)
def create_user(body: UserCreate, db: Session = Depends(get_db)):
    """Register a new user. Fails with 400 if the email is already in use."""
    existing = db.query(User).filter(User.email == body.email).first()
    if existing is not None:
        raise HTTPException(status_code=400, detail="Email already registered")
    user = User(name=body.name, email=body.email)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post("/events", response_model=EventResponse, status_code=201)
def create_event(body: EventCreate, db: Session = Depends(get_db)):
    """Append a new event for an existing user. Returns 404 if the user does not exist."""
    user = db.get(User, body.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    event = Event(
        user_id=body.user_id,
        event_type=body.event_type,
        description=body.description,
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


@app.get("/events/{user_id}", response_model=list[EventResponse])
def list_events_for_user(user_id: int, db: Session = Depends(get_db)):
    """List all events for a user, newest first. Returns 404 if the user does not exist."""
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return (
        db.query(Event)
        .filter(Event.user_id == user_id)
        .order_by(Event.created_at.desc())
        .all()
    )
