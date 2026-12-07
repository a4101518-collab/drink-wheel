import os
import json
from datetime import datetime
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

today = datetime.now().strftime("%Y-%m-%d")

target_brands = [
    "50嵐（高雄區）", "茶の魔手", "麻古茶坊", "迷客夏", "萬波",
    "烏弄", "五桐號", "可不可", "得正", "一沐日", "龜記", "大苑子", "清心福全", "鶴茶樓"
]

prompt = f"""
今天日期是 {today}。請幫我搜尋台灣連鎖手搖飲品牌（包含：{', '.join(target_brands)}）目前的：
1. 官方常態招牌推薦飲品
2. 近期剛推出的新品或季節限定飲品
3. 目前仍在進行中（未過期）的優惠活動或買一送一資訊

請嚴格輸出為純 JSON 格式，不要包含任何 markdown 標記或額外說明文字。格式如下：
{{
  "last_updated": "{today}",
  "brands": [
    {{
      "name": "品牌名稱",
      "drinks": [
        {{
          "name": "飲品名稱",
          "type": "純茶 | 奶茶 | 鮮奶茶 | 果茶 | 特調（五選一）",
          "caffeine_free": true或false,
          "tag": "招牌推薦 | 本月新品 | 季節限定 | 優惠活動",
          "promo": "若近期有買一送一或特價請簡短寫出活動內容與截止日，沒有則留空字串"
        }}
      ]
    }}
  ]
}}
"""

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=prompt,
    config=types.GenerateContentConfig(
        tools=[{"google_search": {}}],
        temperature=0.2
    )
)

raw_text = response.text.strip()
if raw_text.startswith("```json"):
    raw_text = raw_text[7:]
if raw_text.endswith("```"):
    raw_text = raw_text[:-3]

data = json.loads(raw_text.strip())

with open("drinks.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"成功更新 {len(data['brands'])} 個品牌的飲料資料！")
