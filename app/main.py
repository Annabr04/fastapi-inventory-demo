import os
import secrets
import sys
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
    OAuth2PasswordRequestForm,
)
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlmodel import Field, Session, SQLModel, create_engine, select

load_dotenv()

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
DEFAULT_DATABASE_URL = "sqlite:///./inventory.db"
DATABASE_URL_ENV = "INVENTORY_DATABASE_URL"
SECRET_KEY_ENV = "INVENTORY_SECRET_KEY"
DEMO_USERNAME_ENV = "INVENTORY_DEMO_USERNAME"
DEMO_PASSWORD_ENV = "INVENTORY_DEMO_PASSWORD"
DEFAULT_DEMO_USERNAME = "demo"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


def get_database_url() -> str:
    return os.environ.get(DATABASE_URL_ENV, DEFAULT_DATABASE_URL)


def make_engine(url: str | None = None):
    url = url or get_database_url()
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    return create_engine(url, echo=False, connect_args=connect_args)


engine = make_engine()


def configure_database(url: str) -> None:
    """Rebind the process-wide engine (used by tests)."""
    global engine
    engine.dispose()
    engine = make_engine(url)


def create_db_and_tables() -> None:
    SQLModel.metadata.create_all(engine)


def _load_secret_key() -> str:
    key = os.environ.get(SECRET_KEY_ENV)
    if key:
        return key
    print(
        "WARNING: INVENTORY_SECRET_KEY is not set; using an ephemeral key for "
        "this process. Set INVENTORY_SECRET_KEY for a stable local run.",
        file=sys.stderr,
    )
    return secrets.token_hex(32)


def _load_demo_users() -> dict:
    username = os.environ.get(DEMO_USERNAME_ENV, DEFAULT_DEMO_USERNAME)
    password = os.environ.get(DEMO_PASSWORD_ENV)
    if not password:
        password = secrets.token_urlsafe(16)
        print(
            "WARNING: INVENTORY_DEMO_PASSWORD is not set; generated a one-time "
            f"local password for user {username!r}: {password}",
            file=sys.stderr,
        )
    return {
        username: {
            "username": username,
            "hashed_password": pwd_context.hash(password),
        }
    }


SECRET_KEY = _load_secret_key()
fake_users_db = _load_demo_users()


class Item(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    price: float
    in_stock: bool = True


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.now(UTC) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
):
    token = credentials.credentials
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str | None = payload.get("sub")
        if username is None:
            raise credentials_exception
    except JWTError:
        raise credentials_exception
    if username not in fake_users_db:
        raise credentials_exception
    return username


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Use the current engine so tests can rebind it before startup.
    create_db_and_tables()
    yield


app = FastAPI(title="Inventory Demo API", lifespan=lifespan)


@app.get("/")
def home():
    return {"message": "Inventory Demo API is running"}


@app.post("/token")
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = fake_users_db.get(form_data.username)
    if not user or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(status_code=400, detail="Incorrect username or password")
    access_token = create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}


@app.get("/items", response_model=list[Item])
def list_items():
    with Session(engine) as session:
        items = session.exec(select(Item)).all()
        return items


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int):
    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item


@app.post("/items", response_model=Item, status_code=201)
def create_item(item: Item, current_user: str = Depends(get_current_user)):
    with Session(engine) as session:
        session.add(item)
        session.commit()
        session.refresh(item)
        return item


@app.put("/items/{item_id}", response_model=Item)
def update_item(
    item_id: int,
    updated_item: Item,
    current_user: str = Depends(get_current_user),
):
    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        item.name = updated_item.name
        item.price = updated_item.price
        item.in_stock = updated_item.in_stock
        session.add(item)
        session.commit()
        session.refresh(item)
        return item


@app.delete("/items/{item_id}")
def delete_item(item_id: int, current_user: str = Depends(get_current_user)):
    with Session(engine) as session:
        item = session.get(Item, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        session.delete(item)
        session.commit()
        return {"message": "Item deleted"}
