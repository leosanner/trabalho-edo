from pathlib import Path
import json


ROOT = Path(__file__).parent.parent
DATA = ROOT / "data"
JSON_PATH = DATA / "estuarios.json"


def carregar_dados_estuarios() -> dict:
    with open(JSON_PATH, "r", encoding="utf-8") as file:
        data = json.load(file)

        if not data:
            raise ValueError("Erro ao carregar arquivo com estuarios")

        return data


def opcoes_disponiveis():
    estuarios = carregar_dados_estuarios()

    return list(estuarios.keys())


def carregar_estuario_especifico(nome_estuario: str):
    estuarios = carregar_dados_estuarios()

    for k, v in estuarios.items():
        if k == nome_estuario:
            return v

    return None
