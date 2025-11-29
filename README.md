# Case: API de Chat com Agente de IA (Dreamsquad)

Este projeto implementa uma API RESTful utilizando **FastAPI** integrada a um Agente de IA capaz de realizar chamadas de ferramenta (Function Calling) para cálculos matemáticos.

O sistema foi configurado para rodar **100% localmente** utilizando o **Ollama** e o modelo `llama3`.

## 🛠️ Tecnologias Utilizadas
- **Python 3.11+**
- **FastAPI** (API Web)
- **Ollama** (LLM Local)
- **Strands Agents SDK** (Base do Agente)

## 📋 Pré-requisitos
1. **Python Instalado**
2. **Ollama Instalado e Rodando**:
   - Baixe em [ollama.com](https://ollama.com)
   - Execute no terminal: `ollama pull llama3`
   - Mantenha o servidor Ollama rodando (geralmente automático após instalação).

## 🚀 Como Executar

1. **Clone o repositório ou extraia os arquivos.**
2. **Crie e ative um ambiente virtual:**
   ```bash
   python -m venv .venv
   # Windows:
   .\.venv\Scripts\activate
   # Linux/Mac:
   source .venv/bin/activate