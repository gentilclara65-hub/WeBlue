"""Configuração dos testes automatizados (RF-FINAL01 e RF-FINAL02).

- Coloca src/backend no caminho de importação, para que `import app...` funcione
  qualquer que seja a pasta de onde o pytest é chamado.
- O backend exige JWT_SECRET_KEY (config.py). Se não houver .env nem variável
  de ambiente, usa uma chave descartável SÓ para os testes. Os testes usam
  SQLite em memória e nunca tocam o banco real.
"""
import os
import sys
from pathlib import Path

BACKEND = Path(__file__).resolve().parents[1]
if str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

os.environ.setdefault("JWT_SECRET_KEY", "chave-descartavel-somente-para-testes")
