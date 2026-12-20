
import os
from groq import AsyncGroq

MODEL = "llama-3.3-70b-versatile"


def get_client():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is missing")

    return AsyncGroq(api_key=api_key)


async def generate_response(service, user_text):
    instructions = {
        "translate": (
            "Translate the user's text accurately. "
            "If the target language is not specified, ask which language."
        ),
        "write": (
            "Write a clear, professional text based on the user's request. "
            "Ask for clarification if necessary."
        ),
        "summarize": (
            "Summarize the user's text clearly while preserving its main ideas."
        ),
    }

    if service not in instructions:
        return "الخدمة المطلوبة غير متاحة."

    client = get_client()

    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are SmartPulse AI, a helpful Arabic and "
                        "English assistant. Respond in the user's language. "
                        + instructions[service]
                    ),
                },
                {
                    "role": "user",
                    "content": user_text,
                },
            ],
            temperature=0.5,
            max_tokens=1500,
        )

        return response.choices[0].message.content.strip()

    finally:
        await client.close()
