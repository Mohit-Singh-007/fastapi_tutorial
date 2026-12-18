# FastAPI Notes

My personal notes while learning FastAPI. Short, practical, and easy to revise.

## Topics Covered

1. [Setup & First App](#1-setup--first-app)
2. [Path Parameters](#2-path-parameters)
3. [Enum Path Parameters](#3-enum-path-parameters)
4. [Path Converter (file paths)](#4-path-converter-file-paths)
5. [Query Parameters](#5-query-parameters)
6. [Request Body with Pydantic](#6-request-body-with-pydantic)
7. [Body + Path + Query Together](#7-body--path--query-together)
8. [Quick Cheat Sheet](#quick-cheat-sheet)

---

## 1. Setup & First App

```bash
pip install uv
uv install "fastapi[standard]"
uv fastapi dev main.py
```

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "Hello world"}
```

- Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`
- Alternative docs (ReDoc): `http://127.0.0.1:8000/redoc`
- Returning a `dict` is automatically converted to JSON.

---

## 2. Path Parameters

Values taken from the URL itself.

```python
@app.get("/item/{id}")
async def get_items(id: int):
    return {"id": id}
```

- `{id}` in the path maps to the `id` function argument.
- The type hint (`int`) gives you **automatic validation + conversion**.
- `/item/5` works, `/item/abc` returns a `422` error automatically.

---

## 3. Enum Path Parameters

Use an `Enum` when only a fixed set of values is allowed.

```python
from enum import StrEnum

class ModelName(StrEnum):
    claude = "claude"
    codex = "codex"
    gemini = "gemini"

@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
    if model_name is ModelName.claude:
        return {"name": model_name, "message": "Best one"}

    if model_name.value == "gemini":
        return {"name": model_name, "message": "Daily use one"}

    return {"name": model_name, "message": "Codex baby"}
```

- Any value outside the enum gives a `422` error and the docs show a dropdown.
- Two ways to compare:
  - `model_name is ModelName.claude` (compare with the enum member)
  - `model_name.value == "gemini"` (compare with the raw string)
- `StrEnum` (Python 3.11+) makes members behave like strings, so they serialize cleanly to JSON.

---

## 4. Path Converter (file paths)

Normally `{param}` can't contain `/`. Use `:path` to allow it.

```python
@app.get("/file/{file_path:path}")
async def read_file(file_path: str):
    return {"file_path": file_path}
```

- `/file/home/user/notes.txt` gives `file_path = "home/user/notes.txt"`
- Note: if you need a leading slash, the URL becomes `/file//home/user/notes.txt`.

---

## 5. Query Parameters

Anything in the function that is **not** in the path is treated as a query parameter (`?key=value`).

```python
fake_items_db = [
    {"item_name": "Foo"},
    {"item_name": "Bar"},
    {"item_name": "Baz"},
]

@app.get("/items")
async def get_items(skip: int = 0, limit: int = 10):
    return fake_items_db[skip : skip + limit]
```

- `/items?skip=1&limit=2` returns `Bar` and `Baz`.
- Parameters with a default value are **optional**. Without a default, they are **required**.
- This `skip` / `limit` pattern is the standard way to do **pagination**.

---

## 6. Request Body with Pydantic

Define the shape of incoming JSON using a `BaseModel`.

```python
from pydantic import BaseModel

class Item(BaseModel):
    name: str
    description: str | None = None
    price: float
    tax: float | None = None

@app.post("/items")
async def create(item: Item):
    data = item.model_dump()
    if item.tax is not None:
        data.update({"total_with_tax": item.price + item.tax})
    return data
```

Example request body:

```json
{
  "name": "Laptop",
  "price": 50000,
  "tax": 9000
}
```

- No default = **required** field (`name`, `price`).
- `X | None = None` = **optional** field (`description`, `tax`).
- FastAPI validates the body, converts types, and returns a clear `422` error if something is wrong.
- `item.model_dump()` converts the model to a plain `dict` (this replaced `.dict()` from Pydantic v1).

---

## 7. Body + Path + Query Together

FastAPI figures out where each parameter comes from automatically:

| Parameter type                  | Treated as     |
| ------------------------------- | -------------- |
| Declared in the path `{item_id}` | **Path**       |
| A Pydantic model (`Item`)        | **Request body** |
| Simple type not in path (`q: str`) | **Query**    |

```python
@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item, q: str | None = None):
    result = {"item_id": item_id, **item.model_dump()}
    if q:
        result.update({"q": q})
    if item.tax is not None:
        result.update({"total_with_tax": item.price + item.tax})
    return result
```

- `PUT /items/5?q=test` with a JSON body uses all three at once.
- `**item.model_dump()` unpacks the model's fields into the result dict.

---

## Quick Cheat Sheet

| I want to...                    | Do this                                  |
| ------------------------------- | ---------------------------------------- |
| Read a value from the URL path  | `@app.get("/x/{id}")` with `id: int`     |
| Restrict to fixed values        | Use an `Enum` / `StrEnum` as the type    |
| Accept a path containing `/`    | `{name:path}`                            |
| Read `?key=value`               | Function arg that isn't in the path      |
| Make a query param optional     | Give it a default (`= 0` or `= None`)    |
| Accept a JSON body              | Pydantic `BaseModel` as the argument     |
| Make a body field optional      | `field: type \| None = None`             |

## Common Mistakes to Avoid

- **Duplicate function names**: giving two routes the same function name (like two `update_item`) works but the first one gets overwritten in the namespace. Use unique names.
- **Route order matters**: put fixed paths (`/users/me`) **before** dynamic ones (`/users/{id}`), otherwise `me` gets treated as an id.
- **Forgetting type hints**: without them, FastAPI can't validate or convert anything.

---

*More notes coming as I progress.*
