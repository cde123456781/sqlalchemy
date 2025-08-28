from sqlalchemy import create_engine, text

from sqlalchemy import MetaData, Table, Column, Integer, String, ForeignKey

from sqlalchemy.orm import DeclarativeBase

engine = create_engine("sqlite:///database.db", echo=True)

# This doesn't commit the result of the query
with engine.connect() as conn:
    result = conn.execute(text('select "hello world"'))
    print(result.all())


# This commits the result of the query
with engine.connect() as conn:
    conn.execute(text('CREATE TABLE IF NOT EXISTS notebooks (id INTEGER PRIMARY KEY, title VARCHAR(100))'))
    conn.execute(text('INSERT INTO notebooks (title) VALUES (:title)'), {"title": "Book Title"})
    conn.commit()

metadata_obj = MetaData()

user_table = Table(
    "user_account",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("name", String(30)),
    Column("fullname", String),
)

address_table = Table(
    "address",
    metadata_obj,
    Column("id", Integer, primary_key=True),
    Column("user_id", ForeignKey("user_account.id"), nullable=False),
    Column("email", String, nullable=False)
)

# Actually creates the tables in the .db file
metadata_obj.create_all(engine)


class Base(DeclarativeBase):
    pass

from typing import List
from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column, relationship

class User(Base):
    __tablename__ = "user_account"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(30))
    fullname: Mapped[Optional[str]]

    addresses: Mapped[List["Address"]] = relationship(back_populates="user")

    def __repr__(self) -> str:
        return f"User(id={self.id!r}, name={self.name!r}, fullname={self.fullname!r})"

class Address(Base):
    __tablename__ = "address"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str]
    user_id = mapped_column(ForeignKey("user_account.id"))
    
    user: Mapped[User] = relationship(back_populates="addresses")

    def __repr__(self) -> str:
        return f"Address(id={self.id!r}, email={self.email!r})"


Base.metadata.create_all(engine)




# Table reflection (Generate table objects from existing db)
#some_table = Table("some_table", metadata_obj, autoload_with=engine)
print("_________________")
from sqlalchemy import insert

statement = insert(user_table).values(name="Spongebob", fullname="Spongebob Squarepants")
print(statement)

compiled = statement.compile()
print(compiled.params)
print(metadata_obj.tables.keys())

print("_________________")
with engine.connect() as conn:
    result = conn.execute(statement)
    conn.commit()

from sqlalchemy import select

from sqlalchemy.orm import Session

# user_table.c <- column of user_table
statement = select(user_table).where(user_table.c.name == "spongebob")
print(statement)

with Session(engine) as session:
    for row in session.execute(statement):
        print(row)
        # will display the instances of the User object

# Prints a select statement with all the columns of the user_table
print(select(user_table))

print(select(User))

statement = select(("Username: " + user_table.c.name).label("username"),).order_by(user_table.c.name)
with engine.connect() as conn:
    for row in conn.execute(statement):
        print(f"{row.username}")


# Relationships

u1 = User(name="Test", fullname="Test Name")
print(u1.addresses)

a1 = Address(email="test@test.com")
u1.addresses.append(a1)

a2 = Address(email="test2@test.com")
u1.addresses.append(a2)

# This result is due to relationship.back_populates
print(u1.addresses)
print(a1.user)


# Showing cascading but they are still pending
with Session(engine) as session:
    session.add(u1)
    print(u1 in session)
    print(a1 in session)
    print(a2 in session)
    session.commit()



