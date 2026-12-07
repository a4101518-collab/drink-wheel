import os
import json
import re
from datetime import datetime
from google import genai
from google.genai import types

client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

today = datetime.now().strftime("%Y-%m-%d")
region = "高雄市岡山區"

target_brands = [
    # 岡山在地與特色手搖飲
    "松本", "三拾", "老爹紅茶", "冰心茶王", "水巷茶弄", "茗茶園",
    "鮮茶道", "老賴紅茶", "雙十八木", "夏立克", "金茶伍", "35沏茶",
    "丘森", "角鋪茶飲", "木木仙茶水", "回憶小時候", "娜娜福", "山水茶堂",
    # 南部與台灣常見連鎖品牌
    "50嵐", "茶の魔手", "麻古茶坊", "迷客夏", "萬波",
    "烏弄", "五桐號", "可不可", "得正", "一沐日", "龜記", "大苑子",
    "清心福全", "鶴茶樓", "樺達奶茶", "老江紅茶牛奶", "清水茶香",
    "上宇林", "春陽茶事", "珍煮丹", "再睡5分鐘", "CoCo", "COMEBUY",
    "先喝道", "八曜和茶", "UG"
]

prompt = f"""
今天日期是 {today}，所在區域為 {region}。
請幫我搜尋以下手搖飲品牌（包含：{', '.join(target_brands)}）在 {region} 當地門市或南部地區目前可購買的：
1. 招牌必點／常態推薦飲品
2. 近期剛推出的新品或季節限定飲品
3. 目前仍在進行中（未過期）的優惠活動、買一送一或門市限定優惠（若部分在地小店網路公開優惠資訊較少，請優先列出該店的招牌必點與特色飲品，promo 留空字串，切勿捏造優惠）

請嚴格輸出為純 JSON 格式，不要包含任何 markdown 標記或額外說明文字。格式如下：
{{
  "last_updated": "{today}",
  "region": "{region}",
  "brands": [
    {{
      "name": "品牌名稱",
      "drinks": [
        {{
          "name": "飲品名稱",
          "type": "純茶 | 奶茶 | 鮮奶茶 | 果茶 | 特調（五選一）",
          "caffeine_free": true或false,
          "tag": "招牌推薦 | 本月新品 | 季節限定 | 優惠活動",
          "promo": "若近期有優惠或買一送一請簡短寫出活動內容與截止日，沒有則留空字串"
        }}
      ]
    }}
  ]
}}
"""

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=prompt,
    config=types.GenerateContentConfig(
        tools=[{"google_search": {}}],
        temperature=0.2
    )
)

raw_text = (response.text or "").strip()
raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
raw_text = re.sub(r"\s*```$", "", raw_text)

match = re.search(r"\{[\s\S]*\}", raw_text)
if match:
    raw_text = match.group(0)

data = json.loads(raw_text.strip())
data["region"] = region

with open("drinks.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"成功更新 {region} 共 {len(data.get('brands', []))} 個品牌的飲料資料！")
