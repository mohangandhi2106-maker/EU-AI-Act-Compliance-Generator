from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv(override=True)

api_key = os.getenv("OPENROUTER_API_KEY")

client = OpenAI(
    api_key=api_key,
    base_url="https://openrouter.ai/api/v1"
)


def get_compliance_response(question):

    try:

        response = client.chat.completions.create(
            model="openai/gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an AI Compliance Assistant for an "
                        "EU AI Act compliance application. "
                        "Give clear preliminary guidance. "
                        "Do not provide legal advice or definitive "
                        "legal classifications. "
                        "Recommend human or legal review when appropriate."
                    )
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )

        return response.choices[0].message.content

    except Exception as e:
        return f"AI Compliance Agent error: {str(e)}"