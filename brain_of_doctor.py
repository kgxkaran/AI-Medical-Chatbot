# brain_of_doctor.py (important function)
import os
import base64
from groq import Groq

GROQ_API = os.environ.get("GROQ_API_KEY")

def encode_image(image_path):
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode('utf-8')

def analyze_image_with_query(query, model, image_path=None, encoded_image=None):
    """
    Sends a chat completion to Groq. Either provide image_path OR encoded_image (base64).
    Returns a string result (safe for Gradio).
    """
    if encoded_image is None:
        if image_path is None:
            # no image given — just fallback to text-only request
            encoded_image = None
        else:
            encoded_image = encode_image(image_path)

    client = Groq(api_key=GROQ_API)

    # Build messages — if encoded_image present, include it (some APIs might not accept images)
    if encoded_image:
        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": query},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{encoded_image}"
                        }
                    }
                ]
            }
        ]
    else:
        messages = [
            {
                "role": "user",
                "content": query
            }
        ]

    try:
        completion = client.chat.completions.create(
            model=model,
            messages=messages,
            temperature=1,
            max_completion_tokens=1024,
            top_p=1,
        )
        content = completion.choices[0].message.content
        # Make sure we return a string
        return content if isinstance(content, str) else str(content)
    except Exception as e:
        # If image + chat fails, try text-only fallback (safer)
        try:
            fallback = client.chat.completions.create(
                model=model,
                messages=[{"role":"user","content": query}],
                temperature=1,
                max_completion_tokens=1024,
                top_p=1,
            )
            content = fallback.choices[0].message.content
            return content if isinstance(content, str) else str(content)
        except Exception as e2:
            # return error string to show in UI instead of crashing
            return f"Error analyzing image or calling model: {e}"
