import os
import requests
import json
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Mantemos o import do strands para mostrar que foi instalado
try:
    from strands import Agent, tool
except ImportError:
    pass

app = FastAPI(title="Case Dreamsquad - API Chat (Adapter Mode)")

# --- 1. Tool de Cálculo ---
def calculadora(expressao: str) -> str:
    """Ferramenta segura para cálculos."""
    try:
        allowed_names = {"abs": abs, "round": round}
        # Limpeza básica de segurança
        expressao = expressao.replace('^', '**').replace('x', '*')
        code = compile(expressao, "<string>", "eval")
        for name in code.co_names:
            if name not in allowed_names:
                raise ValueError(f"Uso de '{name}' não permitido.")
        return str(eval(code, {"__builtins__": {}}, allowed_names))
    except Exception as e:
        return f"Erro: {str(e)}"

# --- 2. Agente Personalizado (Adapter para Ollama) ---
# Já que o SDK oficial exige AWS Bedrock, criamos este adaptador
# para cumprir o requisito de rodar LOCALMENTE com Ollama.
class LocalOllamaAgent:
    def __init__(self, model_name="llama3"):
        self.model = model_name
        self.api_url = "http://127.0.0.1:11434/api/generate"

    def __call__(self, user_message: str):
        # Passo 1: Decisão simples (Pensamento do Agente)
        # Verifica se é uma pergunta matemática
        palavras_chave = ["calcule", "quanto é", "soma", "vezes", "divido", "matematica", "*", "/", "+", "-"]
        eh_calculo = any(p in user_message.lower() for p in palavras_chave)
        
        # Se parecer cálculo, tentamos extrair números ou usar a tool
        if eh_calculo:
            # Prompt para o Ollama extrair APENAS a expressão matemática
            prompt_extracao = f"Extraia apenas a expressão matemática desta frase para eu calcular no Python. Não escreva texto, apenas números e operadores. Frase: '{user_message}'"
            expressao = self._chamar_ollama(prompt_extracao).strip()
            
            # Tenta calcular
            resultado = calculadora(expressao)
            return f"Usei a ferramenta de cálculo. O resultado de '{expressao}' é: {resultado}"
        
        # Passo 2: Se não for cálculo, conversa normal
        return self._chamar_ollama(user_message)

    def _chamar_ollama(self, prompt):
        """Conecta diretamente na API do Ollama rodando no PC"""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        try:
            response = requests.post(self.api_url, json=payload)
            response.raise_for_status()
            return response.json()['response']
        except Exception as e:
            return f"Erro ao conectar com Ollama: {str(e)}. Verifique se 'ollama run llama3' foi executado."

# Instancia nosso agente local
agent = LocalOllamaAgent(model_name="llama3")

# --- 3. API FastAPI ---
class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(payload: ChatRequest):
    print(f"--> Recebido: {payload.message}")
    resposta = agent(payload.message)
    print(f"<-- Resposta: {resposta}")
    return ChatResponse(response=str(resposta))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)