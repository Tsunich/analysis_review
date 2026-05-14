import pandas as pd
import json
import time
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
my_key = os.getenv("API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=my_key
)

model = "google/gemini-2.5-flash-lite"

def analysis_review(text):
    prompt = """
    Ты AI-аналитик. Проанализируй отзыв.
    Выдай результат строго в формате JSON.
    Структура:
    {
    "sentiment": "positive", "negative" или "neutral"
    - positive: пользователь доволен, рекомендует товар, выделяет много плюсов.
    - negative: есть критические замечания, поломки, недовольство ценой,качеством.
    - neutral: сухая информация, описание характеристик без явных эмоций или когда плюсов и минусов поровну.
    ,
    "topic": "тема одним словом на русском",
    "summary": "краткое описание на русском"
    }"""

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": text}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    
    except Exception as e:
        print(f"Ошибка")
        return {"sentiment": "Ошибка", "topic": "Ошибка", "summary": "Ошибка"}

df = pd.read_csv('reviews.csv')
results = []

for index, row in df.iterrows():
    text = row['Review']
    
    print(f"Отзыв номер {index + 1}")
    analysis = analysis_review(text)
    
    item = {
        "review_id": index,
        "original_text": text,
        "analysis": analysis
    }
    
    results.append(item)

    time.sleep(1)

with open('analyzed_reviews.json', 'w', encoding='utf-8') as f:
    json.dump(results, f, indent=4, ensure_ascii=False)

print("Результаты сохранены в analyzed_reviews.json")