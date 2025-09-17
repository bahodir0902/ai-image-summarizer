import base64
import requests
import json
import re

from drf_spectacular.utils import extend_schema
from rest_framework.views import APIView
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework import status
from decouple import config


class AiResponseViewSet(APIView):
    parser_classes = [MultiPartParser]

    @extend_schema(request={'multipart/form-data': {'type':
                                                        'object', 'properties': {
        'image': {'type': 'string', 'format': 'binary', 'description': 'Upload an image file', }, },
                                                    'required': ['image'], }}, )
    def post(self, request):
        image_file = request.FILES.get("image")
        if not image_file:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)

        image_bytes = image_file.read()
        image_b64 = base64.b64encode(image_bytes).decode("utf-8")

        url = config("GEMINI_URL")
        headers = {
            "Content-Type": "application/json",
            "X-goog-api-key": f"{config('GEMINI_API_KEY')}",
        }

        data = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": (
                                "You are an image summarizer. Analyze the image and return JSON only. "
                                "Do NOT use markdown formatting, code fences, or extra text (Even bold ones)."
                                "WRITE ME ONLY RAW TEXT. Also, if the image dimensions"
                                " clearly seen, include dimensions info. "
                                "Return raw JSON EXACTLY LIKE: {'summary': 'your answer'}"
                            )

                        },
                        {
                            "inline_data": {
                                "mime_type": image_file.content_type,
                                "data": image_b64,
                            }
                        },
                    ]
                }
            ]
        }

        response = requests.post(url, headers=headers, data=json.dumps(data))

        if response.status_code != 200:
            return Response(
                {"error": "Gemini API failed", "details": response.text},
                status=status.HTTP_502_BAD_GATEWAY,
            )

        result = response.json()

        text = ""
        try:
            text = result["candidates"][0]["content"]["parts"][0]["text"].strip()
            text = re.sub(r"```(\w+)?", "", text).strip("` \n")
            if text.startswith("{") and not text.startswith('{"'):
                text = text.replace("'", '"')
            parsed = json.loads(text)
            if not isinstance(parsed, dict) or "summary" not in parsed:
                parsed = {"summary": str(parsed)}
        except Exception:
            parsed = {"summary": text or str(result)}

        print(parsed)
        return Response(parsed)
