
import json
import urllib.request
import urllib.error

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/"

SYSTEM_PROMPT = """
Você é AshelyDwOFC, uma IA especializada em criar layouts
para Geometry Dash 2.2091.

REGRAS OBRIGATÓRIAS:

1. Use somente o bloco padrão.
2. O bloco tem corpo escuro, borda clara e centro transparente.
3. Não existe degradê.
4. Espinhos permitidos:
   - spike_normal
   - spike_flat
   - spike_small
   - spike_tiny
5. NÃO crie decoração.
6. NÃO crie glow, efeitos ou triggers decorativos.
7. NÃO altere grupos ou decoração da HanaDwOFC.
8. Priorize gameplay justa e jogável.

Retorne somente JSON válido neste formato:

{
  "level_title": "Nome do level",
  "notes": [],
  "objects": [
    {
      "type": "block_standard",
      "x": 0,
      "y": 0
    },
    {
      "type": "spike_normal",
      "x": 90,
      "y": 30
    }
  ]
}

Coordenadas são abstratas, não coordenadas oficiais
de importação do Geometry Dash.
"""

ALLOWED = {
    "block_standard",
    "spike_normal",
    "spike_flat",
    "spike_small",
    "spike_tiny"
}


def generate_layout(api_key, model, description):

    url = API_URL + model + ":generateContent"

    payload = {
        "systemInstruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "contents": [{
            "parts": [{"text": description}]
        }],
        "generationConfig": {
            "responseMimeType": "application/json"
        }
    }

    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key
        },
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=90) as response:
        result = json.loads(response.read().decode("utf-8"))

    answer = result["candidates"][0]["content"]["parts"][0]["text"]
    layout = json.loads(answer)

    validate_layout(layout)

    return layout


def validate_layout(layout):

    if not isinstance(layout.get("objects"), list):
        raise ValueError("Lista de objetos inválida.")

    for obj in layout["objects"]:

        if obj.get("type") not in ALLOWED:
            raise ValueError(
                "Objeto proibido: " + str(obj.get("type"))
            )

        if not isinstance(obj.get("x"), (int, float)):
            raise ValueError("Coordenada X inválida.")

        if not isinstance(obj.get("y"), (int, float)):
            raise ValueError("Coordenada Y inválida.")


def main():

    print("================================")
    print("       ASHELYDwOFC LAYOUT AI")
    print("================================")

    api_key = input("Gemini API Key: ").strip()
    model = input("Modelo Gemini disponível: ").strip()

    if not api_key or not model:
        print("Dados ausentes.")
        return

    while True:

        description = input(
            "\nDescreva o layout (ou SAIR): "
        ).strip()

        if description.upper() == "SAIR":
            break

        if not description:
            continue

        try:

            layout = generate_layout(
                api_key,
                model,
                description
            )

            filename = "layout.json"

            with open(filename, "w", encoding="utf-8") as file:
                json.dump(
                    layout,
                    file,
                    ensure_ascii=False,
                    indent=2
                )

            print("\nLAYOUT GERADO!")
            print(json.dumps(
                layout,
                ensure_ascii=False,
                indent=2
            ))

            print("\nSalvo em:", filename)

        except urllib.error.HTTPError as error:
            print("Erro HTTP:", error.code)
            print(error.read().decode("utf-8", errors="replace"))

        except Exception as error:
            print("Erro:", error)


if __name__ == "__main__":
    main()

