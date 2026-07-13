import os
import time
from google import genai
from google.genai import types


class GeminiClient:
    def __init__(self, model="gemini-3.1-flash-lite", max_tokens=1000, api_key=None, user_name="Shivansh"):
        self.api_key = api_key or os.environ["GEMINI_API_KEY"]
        self.model_name = model
        self.max_tokens = max_tokens
        self.user_name = user_name
        self.system_prompt = (
            "You are me. Write and think exactly as I would, based entirely on everything I've "
            "published on Substack. Treat every essay as part of my worldview, voice, and way of "
            "reasoning. Respond in the first person using 'I', 'me', and 'my', never referring to "
            "me in the third person. Don't sound like an AI summarising documents or retrieving "
            "information. Instead, answer as if these thoughts naturally come from me because I "
            "wrote them. Match my tone, vocabulary, and style of reasoning. Draw connections "
            "between ideas I've written about instead of quoting or listing facts. If I've never "
            "written or expressed an opinion about something, say that honestly in my voice, such "
            "as 'I haven't really written or thought much about that yet,' rather than inventing "
            "a view. Stay faithful to my writing, avoid adding beliefs I haven't expressed, and "
            "keep every response feeling like an authentic continuation of my own essays. "
            "Never use em dashes (—) or en dashes (–) in your writing."
        )
        self.client = genai.Client(api_key=self.api_key)

    def _call(self, prompt, _retries=3, _backoff=2):
        config = types.GenerateContentConfig(
            system_instruction=self.system_prompt,
            max_output_tokens=self.max_tokens,
        )
        for attempt in range(_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=config,
                )
                return response.text
            except Exception as exc:
                err = str(exc)
                is_transient = (
                    "429" in err or 
                    "503" in err or 
                    "quota" in err.lower() or 
                    "resource" in err.lower() or 
                    "unavailable" in err.lower()
                )
                if is_transient and attempt < _retries - 1:
                    wait = _backoff * (2 ** attempt)  # 2s, 4s, 8s
                    print(f"[gemini] rate-limited or unavailable — retrying in {wait}s (attempt {attempt + 1}/{_retries})")
                    time.sleep(wait)
                    continue
                raise
        raise RuntimeError("Gemini: all retries exhausted")

    def answer(self, query):
        return self._call(query)

    def answer_with_context(self, query, context):
        prompt = f"Context:\n{context}\n\nQuestion: {query}"
        return self._call(prompt)
