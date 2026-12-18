from fastapi import FastAPI
from pydantic import BaseModel

class Item(BaseModel):
  name: str
  description:str | None = None
  price: float
  tax: float | None = None

app = FastAPI()

@app.get("/")
async def root():
  return {"message":"Hello world"}


@app.post("/items")
async def create(item: Item):
  data = item.model_dump()

  if item.tax is not None:
    total = item.price + item.tax
    data.update({"total_with_tax": total})
  return data


@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item):
    return {"item_id": item_id, **item.model_dump()}


@app.put("/items/all/{item_id}")
async def update_item(item_id: int, item: Item, q: str | None = None):
    result = {"item_id": item_id, **item.model_dump()}
    if q:
        result.update({"q": q})
    if item.tax is not None:
       result.update({"total_with_tax": item.price + item.tax })
    return result