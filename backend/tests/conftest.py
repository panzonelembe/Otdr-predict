"""Os testes da API partem sempre das regras, mesmo que o backend/.env peça RISK_METHOD=ml_model."""
import os

os.environ["RISK_METHOD"] = "rules"
