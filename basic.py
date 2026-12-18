from fastapi import FastAPI
from enum import StrEnum


class ModelName(StrEnum):
  claude = "claude"
  codex = "codex"
  gemini = "gemini"


app = FastAPI()



@app.get("/")
async def root():
  return {"message": "Hello world"}

@app.get("/item/{id}")
async def get_items(id: int):
  return {"id": id}


@app.get("/models/{model_name}")
async def get_model(model_name: ModelName):
  if model_name is ModelName.claude:
    return {"name":model_name,"message":"Best one"}

  if model_name.value == "gemini":
    return {"name":model_name,"message":"Daily use one"}

  return {"name":model_name,"message":"Codex baby"}



@app.get("/file/{file_path:path}")
async def read_file(file_path: str):
  return {"file_path": file_path}


fake_items_db = [
  {"item_name": "Foo"},
  {"item_name": "Bar"}, 
  {"item_name": "Baz"}
]

@app.get("/items")
async def get_users(skip: int=0 , limit: int=10):
  return fake_items_db[skip : skip+limit]