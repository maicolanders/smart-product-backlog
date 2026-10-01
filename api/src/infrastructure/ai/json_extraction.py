import re


def extract_json_object(raw_text: str) -> str:
    """Los LLM a veces envuelven el JSON pedido en una respuesta con texto
    o fences de markdown pese a las instrucciones; esto recupera el objeto
    JSON de cualquiera de esas formas."""
    text = raw_text.strip()
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.DOTALL)
    if fenced:
        return fenced.group(1)

    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return text[start : end + 1]
    return text
