import json
from openai import OpenAI
from app.services.llm.base import LLMProvider
from app.schemas import LlmResponse, AdventureData
from app.settings import get_settings

class OpenAIProvider(LLMProvider):
    def __init__(self):
        self.settings = get_settings()
        self.client = OpenAI(
            api_key=self.settings.OPENROUTER_API_KEY,
            base_url=self.settings.OPENROUTER_BASE_URL
        )

    def generate_adventure(self, system: str, prompt: str) -> LlmResponse:
        # Pydantic is great, but we want to force the structure via the prompt primarily
        # created via system prompt. We can also use JSON mode if supported.
        
        try:
            response = self.client.chat.completions.create(
                model=self.settings.STUDIO_MODEL_NAME,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.7,
            )
            
            content = response.choices[0].message.content
            
            # Parse JSON
            try:
                raw_json = json.loads(content)
            except json.JSONDecodeError:
                 # Fallback extraction if model chatted before JSON
                start = content.find('{')
                end = content.rfind('}') + 1
                if start != -1 and end != -1:
                    raw_json = json.loads(content[start:end])
                else:
                    raise ValueError("Could not extract JSON from response")

            # Validate with Pydantic
            # The model returns keys "guide_md" and "data_json"
            guide = raw_json.get("guide_md", "")
            data_dict = raw_json.get("data_json", {})
            
            validated_data = AdventureData(**data_dict)
            
            return LlmResponse(guide_md=guide, data_json=validated_data)
            
        except Exception as e:
            # In a real app we might want to retry or handle this better
            print(f"LLM Error: {e}")
            raise e
