from django.shortcuts import render
from .forms import IdeaForm
from groq import Groq
import os

def home(request):
    form = IdeaForm()

    if request.method == 'POST':
        form = IdeaForm(request.POST)
        if form.is_valid():
            title = form.cleaned_data['title']
            description = form.cleaned_data['description']
            location = form.cleaned_data['location'] or 'Worldwide'
            audience = form.cleaned_data['audience'] or 'General audience'

            client = Groq(api_key=os.getenv('GROQ_API_KEY'))

            prompt = f"""
You are a startup market research expert. Analyze this business idea and respond in valid JSON only.

Idea Title: {title}
Description: {description}
Target Location: {location}
Target Audience: {audience}

Respond with exactly this JSON structure:
{{
    "validation_score": <number 0-100>,
    "score_reason": "<one sentence explanation>",
    "competitors": [
        {{
            "name": "<competitor name>",
            "url": "<website url>",
            "features": ["<feature1>", "<feature2>"],
            "weaknesses": ["<weakness1>", "<weakness2>"]
        }}
    ],
    "market_gaps": ["<gap1>", "<gap2>", "<gap3>"],
    "recommendations": ["<rec1>", "<rec2>", "<rec3>"],
    "trend": "<growing/stable/declining>"
}}
"""

            response = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )

            import json
            raw = response.choices[0].message.content

            try:
                # JSON backticks hata do agar hon
                clean = raw.strip()
                if clean.startswith('```'):
                    clean = clean.split('```')[1]
                    if clean.startswith('json'):
                        clean = clean[4:]
                analysis = json.loads(clean)
            except:
                analysis = {
                    "validation_score": 0,
                    "score_reason": "Analysis could not be parsed.",
                    "competitors": [],
                    "market_gaps": [],
                    "recommendations": [],
                    "trend": "unknown"
                }

            return render(request, 'results.html', {
                'analysis': analysis,
                'title': title,
                'location': location,
                'audience': audience
            })

    return render(request, 'home.html', {'form': form})
