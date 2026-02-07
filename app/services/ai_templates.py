import json
from openai import AsyncOpenAI
from typing import List, Dict
from app.core.config import settings
from app.db.models import Template

class AITemplateService:
    def __init__(self):
        self.client = AsyncOpenAI(
            api_key=settings.OPENAI_API_KEY,
            base_url=settings.OPENAI_BASE_URL
        )
        self.model = settings.OPENAI_MODEL

    async def generate_templates(self, reels_data: List[Dict]) -> List[Dict]:
        """
        Generates 10 reusable templates (hook, title, caption) based on the collected reels.
        Returns a list of dictionaries suitable for Template model creation.
        """
        if not reels_data:
            return []

        # Prepare context from reels
        reels_context = []
        for r in reels_data:
            reels_context.append({
                "caption": r.get('caption', '')[:200], # Trucate to save tokens
                "audio_title": r.get('audio_title', ''),
                "plays": r.get('plays_raw', ''),
                "url": r.get('reel_url', '')
            })
            
        system_prompt = """
        You are an expert social media strategist specializing in Facebook Reels.
        Analyze the provided high-performing reels and extract winning patterns.
        Generate 10 reusable templates based on these patterns.
        
        The output must be a strict JSON list of objects.
        Each object must have:
        - "template_type": "hook", "title", or "caption"
        - "template_text": The reusable template string (use placeholders like [Topic], [Number], etc.)
        - "example_1": A concrete example using the template
        - "example_2": Another concrete example
        
        Provide a mix of hooks (3), titles (3), and captions (4).
        """
        
        user_prompt = f"Here are the top performing reels data: {json.dumps(reels_context)}"

        try:
            response = await self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            result = json.loads(content)
            
            # Handle potential wrapper keys like "templates": [...]
            if isinstance(result, dict):
                for key in result:
                    if isinstance(result[key], list):
                        return result[key]
                # If no list found, try to force it or return empty
                return []
            elif isinstance(result, list):
                return result
            else:
                return []
                
        except Exception as e:
            print(f"Error generating templates: {e}")
            return []

ai_template_service = AITemplateService()
