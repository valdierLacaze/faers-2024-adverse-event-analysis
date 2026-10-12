import os
from dotenv import load_dotenv

load_dotenv()
chave = os.getenv("FDA_API_KEY")

if chave:
    print("Chave encontrada! Tamanho:", len(chave), "caracteres")
else:
        print("Chave NÃO encontrada. Confira o arquivo .env")