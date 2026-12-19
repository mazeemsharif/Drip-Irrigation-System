import os
from groq import Groq

def ask_ai(question: str, context: str, api_key: str | None = None, model: str = "llama-3.3-70b-versatile") -> str:
    key = api_key or os.getenv("GROQ_API_KEY", "")
    if not key:
        return "AI key not found. Add GROQ_API_KEY in Streamlit Secrets or environment variables."
    try:
        client = Groq(api_key=key)
        r = client.chat.completions.create(
            model=model,
            temperature=0.4,
            max_tokens=700,
            messages=[
                {"role": "system", "content": (
                    "You are an expert in smart farming and drip irrigation for rooftop vegetable gardens in rural areas. "
                    "Give short, practical, simple advice a non-technical farmer understands. "
                    "Use litres, minutes and local low-cost tips. Use the live data given. "
                    "Do not claim simulated data is real sensor data."
                )},
                {"role": "user", "content": f"LIVE DATA:\n{context}\n\nQUESTION: {question}"},
            ],
        )
        return r.choices[0].message.content
    except Exception as e:
        return f"AI error: {e}"