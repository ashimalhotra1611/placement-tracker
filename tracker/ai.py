import os
import requests

MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]


def ai_feedback(resume_text, job_text):
    prompt = (
        "Compare this resume with the job description. "
        "Give missing skills and 3 short improvements. "
        "Reply in plain text only, no markdown, under 150 words.\n\n"
        f"RESUME:\n{resume_text}\n\nJOB:\n{job_text}"
    )
    for model in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            r = requests.post(
                url,
                headers={"x-goog-api-key": os.environ["GEMINI_API_KEY"]},
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=30,
            )
            r.raise_for_status()
            parts = r.json()["candidates"][0]["content"]["parts"]
            return "".join(p.get("text", "") for p in parts)
        except (requests.RequestException, KeyError, IndexError) as e:
            print(model, "failed:", e)
        return "AI feedback is unavailable right now. Please try again later."