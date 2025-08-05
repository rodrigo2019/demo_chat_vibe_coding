from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
import uvicorn
from typing import List, Dict

app = FastAPI(title="Chat App Demo", description="Um demo de chat usando FastAPI")

# Configuração dos templates
templates = Jinja2Templates(directory="templates")

# "Banco de dados" em memória - dicionário simples
chat_db: Dict[str, List[Dict]] = {
    "messages": []
}

# Modelo para mensagens
class Message(BaseModel):
    user: str
    content: str

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """Rota 1: Renderizar template HTML simples"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/messages")
async def get_messages():
    """Rota 2: Endpoint para receber mensagens"""
    return {"messages": chat_db["messages"]}

@app.post("/messages")
async def send_message(message: Message):
    """Rota 2: Endpoint para enviar mensagens"""
    # Por enquanto, apenas adiciona a mensagem no "banco" em memória
    chat_db["messages"].append({
        "user": message.user,
        "content": message.content
    })
    return {"status": "success", "message": "Mensagem enviada"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
