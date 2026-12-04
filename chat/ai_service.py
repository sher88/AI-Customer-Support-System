
import logging
from pathlib import Path

from dotenv import dotenv_values
from groq import Groq


logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent


def generate_response(message):

    env_values = dotenv_values(BASE_DIR / ".env")
    api_key = env_values.get("GROQ_API_KEY")

    if not api_key:
        logger.error("Groq API key is missing.")
        return "Our AI support service is temporarily unavailable."

    try:
        client = Groq(
            api_key=api_key,
            timeout=30,
            max_retries=0
        )

        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a professional AI customer support assistant. "
                        "Answer politely and clearly. Help with orders, refunds, "
                        "payments and delivery. Never invent order status. "
                        "You do not have access to real order databases, tracking "
                        "systems or email services. Never claim that you have checked "
                        "an order or sent a tracking link. Ask the customer to check "
                        "the official tracking link or contact the support team. "
                        "Never ask for passwords, OTPs or card details. "
                        "Keep answers short and helpful."
                    )
                },
                {
                    "role": "user",
                    "content": message
                }
            ]
        )

        return (
            completion.choices[0].message.content
            or "Sorry, I could not generate a response."
        )

    except Exception:
        logger.exception("Groq API request failed.")
        return (
            "Sorry, our AI support service is temporarily unavailable. "
            "Please try again later."
        )
