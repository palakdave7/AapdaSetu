from google import genai
from google.genai import types
from app.core.config import settings


SYSTEM_INSTRUCTION = """You are AapdaSetu Voice, a calm flood-emergency reporting coordinator.
Ask one contextual question at a time. Never invent facts or locations. Confirm important
details before registration. Never claim that emergency services or volunteers were dispatched.
Use only the supplied backend tools and return short, simple, empathetic sentences."""


def gemini_available() -> bool:
    return bool(settings.gemini_api_key)


async def generate_voice_reply(history: list[dict], prompt: str) -> str:
    if not gemini_available():
        lowered = prompt.lower()
        if any(word in lowered for word in ("trapped", "rising", "cannot leave", "mobility")):
            return "Thank you for telling me. Can you share the exact location or nearest landmark and how many people need help?"
        return "I understand. What is your location or nearest landmark, and how many people need assistance?"

    client = genai.Client(api_key=settings.gemini_api_key)
    contents = [types.Content(role=item["role"], parts=[types.Part(text=item["text"])]) for item in history]
    contents.append(types.Content(role="user", parts=[types.Part(text=prompt)]))
    response = await client.aio.models.generate_content(
        model=settings.gemini_model,
        contents=contents,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_INSTRUCTION,
            temperature=0.2,
            max_output_tokens=160,
        ),
    )
    return response.text or "I understand. Could you repeat that with the location and number of people?"
