"""
🍽️ 올인원 푸드 대시보드 v4
"""
from __future__ import annotations

import random
from datetime import date
from urllib.parse import quote

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="올인원 푸드 대시보드",
    page_icon="🍽️",
    layout="wide",
)

COLOR_SEQ = px.colors.qualitative.Pastel
MEAL_CATEGORIES = ["한식", "양식", "중식", "일식", "분식", "카페/디저트", "패스트푸드", "기타"]
MEAL_TYPES = ["외식", "집밥(자취밥)"]

KOREA_REGIONS = {
    "서울": ["강남구", "강동구", "강북구", "강서구", "관악구", "광진구", "구로구", "금천구", "노원구", "도봉구", "동대문구", "동작구", "마포구", "서대문구", "서초구", "성동구", "성북구", "송파구", "양천구", "영등포구", "용산구", "은평구", "종로구", "중구", "중랑구"],
    "부산": ["강서구", "금정구", "기장군", "남구", "동구", "동래구", "부산진구", "북구", "사상구", "사하구", "서구", "수영구", "연제구", "영도구", "중구", "해운대구"],
    "대구": ["남구", "달서구", "달성군", "동구", "북구", "서구", "수성구", "중구"],
    "인천": ["강화군", "계양구", "남동구", "동구", "미추홀구", "부평구", "서구", "연수구", "옹진군", "중구"],
    "광주": ["광산구", "남구", "동구", "북구", "서구"],
    "대전": ["대덕구", "동구", "서구", "유성구", "중구"],
    "울산": ["남구", "동구", "북구", "울주군", "중구"],
    "세종": ["세종시"],
    "경기": ["고양시", "과천시", "광명시", "광주시", "구리시", "군포시", "김포시", "남양주시", "동두천시", "부천시", "성남시", "수원시", "시흥시", "안산시", "안성시", "안양시", "양주시", "양평군", "여주시", "연천군", "오산시", "용인시", "의왕시", "의정부시", "이천시", "파주시", "평택시", "포천시", "하남시", "화성시"],
    "강원": ["강릉시", "고성군", "동해시", "삼척시", "속초시", "양구군", "양양군", "영월군", "원주시", "인제군", "정선군", "철원군", "춘천시", "태백시", "평창군", "홍천군", "화천군", "횡성군"],
    "충북": ["괴산군", "단양군", "보은군", "영동군", "옥천군", "음성군", "제천시", "진천군", "청주시", "충주시", "증평군"],
    "충남": ["공주시", "금산군", "논산시", "당진시", "보령시", "부여군", "서산시", "서천군", "아산시", "예산군", "천안시", "청양군", "태안군", "홍성군", "계룡시"],
    "전북": ["고창군", "군산시", "김제시", "남원시", "무주군", "부안군", "순창군", "완주군", "익산시", "임실군", "장수군", "전주시", "정읍시", "진안군"],
    "전남": ["강진군", "고흥군", "곡성군", "광양시", "구례군", "나주시", "담양군", "목포시", "무안군", "보성군", "순천시", "신안군", "여수시", "영광군", "영암군", "완도군", "장성군", "장흥군", "진도군", "함평군", "해남군", "화순군"],
    "경북": ["경산시", "경주시", "고령군", "구미시", "군위군", "김천시", "문경시", "봉화군", "상주시", "성주군", "안동시", "영덕군", "영양군", "영주시", "영천시", "예천군", "울릉군", "울진군", "의성군", "청도군", "청송군", "칠곡군", "포항시"],
    "경남": ["거제시", "거창군", "고성군", "김해시", "남해군", "밀양시", "사천시", "산청군", "양산시", "의령군", "진주시", "창녕군", "창원시", "통영시", "하동군", "함안군", "함양군", "합천군"],
    "제주": ["서귀포시", "제주시"],
}

REGION_COORDS = {
    "서울": (37.5665, 126.9780), "부산": (35.1796, 129.0756), "대구": (35.8714, 128.6014),
    "인천": (37.4563, 126.7052), "광주": (35.1595, 126.8526), "대전": (36.3504, 127.3845),
    "울산": (35.5384, 129.3114), "세종": (36.4800, 127.2890), "경기": (37.4138, 127.5183),
    "강원": (37.8228, 128.1555), "충북": (36.8000, 127.7000), "충남": (36.5184, 126.8000),
    "전북": (35.7175, 127.1530), "전남": (34.8679, 126.9910), "경북": (36.4919, 128.8889),
    "경남": (35.4606, 128.2132), "제주": (33.4890, 126.4983),
}

# ── 칼로리 추정 DB ────────────────────────────────
# 출처: 식품의약품안전처 식품영양성분 DB (https://www.foodsafetykorea.go.kr/fcdb/)
# 기준: 1인분 (국·찌개류는 국 1그릇+밥 1공기 세트, 반찬류는 1접시, 면류는 1그릇)
# ※ 조리법·재료·양에 따라 실제와 ±20% 이상 차이날 수 있음
FOOD_CALORIES: dict[str, int] = {
    # 한식 식사 (밥 포함 1인분 세트 기준)
    "김치찌개": 476, "된장찌개": 399, "순두부찌개": 428, "부대찌개": 531,
    "청국장": 412, "미역국": 323, "갈비탕": 499, "설렁탕": 421, "곰탕": 389,
    "삼계탕": 582, "감자탕": 648, "육개장": 378, "해물탕": 402,
    "비빔밥": 560, "돌솥비빔밥": 578, "김밥": 376, "충무김밥": 302,
    "볶음밥": 541, "김치볶음밥": 558, "새우볶음밥": 571,
    "제육볶음": 492, "불고기": 437, "삼겹살": 636, "갈비": 689,
    "닭볶음탕": 463, "닭갈비": 488, "찜닭": 524,
    "라면": 503, "짜파게티": 558, "컵라면": 352,
    "냉면": 487, "막국수": 418, "칼국수": 524, "수제비": 467,
    "떡볶이": 378, "순대": 289, "어묵": 143, "튀김": 394,
    "해물파전": 467, "김치전": 312, "감자전": 274,
    "삼겹살구이": 636, "목살구이": 612,
    "콩나물국밥": 389, "해장국": 428,
    # 양식 (1인분 기준)
    "파스타": 612, "토마토파스타": 597, "크림파스타": 743, "카르보나라": 761,
    "알리오올리오": 574, "봉골레파스타": 548,
    "피자": 266, "마르게리타피자": 248,   # 피자는 1조각(100g) 기준
    "햄버거": 524, "치즈버거": 596, "빅맥": 508,
    "샌드위치": 423, "클럽샌드위치": 498, "BLT샌드위치": 463,
    "스테이크": 679, "등심스테이크": 724,
    "오므라이스": 654, "하이라이스": 612,
    "리조또": 567, "크림리조또": 638,
    "스파게티": 624, "라자냐": 703,
    "핫도그": 289, "콘도그": 312,
    # 일식 (1인분 기준)
    "초밥": 336, "스시": 336, "회": 218,   # 초밥 8피스 기준
    "라멘": 541, "미소라멘": 512, "돈코츠라멘": 612,
    "우동": 438, "볶음우동": 507, "냉우동": 389,
    "소바": 364, "자루소바": 342,
    "돈부리": 638, "규동": 572, "오야코동": 608, "텐동": 692,
    "가라아게": 467, "돈카츠": 608, "에비후라이": 507,
    "나베": 374, "샤부샤부": 412,
    "오코노미야키": 537, "타코야키": 394,
    # 중식 (1인분 기준)
    "짜장면": 679, "짬뽕": 567, "볶음짬뽕": 638,
    "탕수육": 658, "깐풍기": 604, "유린기": 567,
    "마파두부": 402, "마라탕": 638, "마라샹궈": 734,
    "양장피": 467, "팔보채": 507,
    "딤섬": 364, "만두": 287, "군만두": 364,
    # 패스트푸드 (1인분·세트 기준)
    "치킨": 763, "후라이드치킨": 712, "양념치킨": 801,
    "치킨버거": 554, "맥너겟": 287,   # 맥너겟 6개 기준
    "감자튀김": 312, "어니언링": 337,
    # 반찬 (1접시 기준, 약 100g)
    "계란말이": 165, "계란찜": 112, "계란프라이": 143, "삶은계란": 78,
    "두부조림": 154, "두부부침": 193,
    "시금치나물": 76, "콩나물무침": 63, "도라지무침": 87,
    "멸치볶음": 174, "감자조림": 193, "고구마조림": 218,
    "고등어조림": 267, "갈치조림": 248, "조기구이": 212,
    "애호박볶음": 93, "버섯볶음": 84, "오이무침": 54,
    "잡채": 264, "도토리묵": 112,
    # 분식 (1인분 기준)
    "라볶이": 467, "치즈떡볶이": 418, "로제떡볶이": 487,
    "순대볶음": 407, "즉석떡볶이": 437,
    # 카페·디저트 (1잔·1개 기준)
    "아메리카노": 8, "라떼": 143, "카푸치노": 124, "달고나커피": 193,
    "케이크": 337, "조각케이크": 337, "치즈케이크": 364,
    "마카롱": 168, "크루아상": 267, "스콘": 242,
    "빙수": 308, "팥빙수": 364, "망고빙수": 337,
    "아이스크림": 237, "소프트콘": 187,
    "와플": 364, "팬케이크": 403, "프렌치토스트": 364,
    # 아침·간식 (1인분 기준)
    "오트밀": 297, "그래놀라": 367, "씨리얼": 308,
    "토스트": 267, "식빵": 132,   # 식빵 2장 기준
    "베이글": 258,
    "바나나": 87, "사과": 82, "귤": 48,
    "요거트": 143, "그릭요거트": 124,
    "군고구마": 174, "고구마": 154,
    "호떡": 218, "붕어빵": 174, "찹쌀도넛": 242,
    "팝콘": 193, "과자": 242, "초콜릿": 267,
    "미숫가루": 272, "두유": 124, "우유": 132,
}


def estimate_calories(food_name: str) -> int | None:
    food_name = food_name.strip()
    if not food_name:
        return None
    if food_name in FOOD_CALORIES:
        return FOOD_CALORIES[food_name]
    for key, cal in FOOD_CALORIES.items():
        if key in food_name or food_name in key:
            return cal
    return None


GENRE_EMOJI = {"한식": "🇰🇷", "양식": "🍝", "일식": "🍣", "중식": "🥢", "기타": "🌏"}
CAT_EMOJI = {"식사류": "🍚", "반찬": "🥬", "디저트": "🍰", "아침대용": "🌅", "간식": "🍿"}

# ── 레시피 DB ─────────────────────────────────────
RECIPES = [
    # ─── 식사류 / 한식 ───
    {"이름": "김치볶음밥", "종류": "식사류", "장르": "한식", "칼로리": 550, "설명": "김치와 밥을 볶고 계란후라이를 올리면 완성!"},
    {"이름": "된장찌개", "종류": "식사류", "장르": "한식", "칼로리": 280, "설명": "물에 된장 풀고 두부·채소를 넣고 끓이세요."},
    {"이름": "순두부찌개", "종류": "식사류", "장르": "한식", "칼로리": 300, "설명": "순두부에 양념장 넣고 팔팔 끓이면 완성."},
    {"이름": "비빔밥", "종류": "식사류", "장르": "한식", "칼로리": 560, "설명": "나물·고추장·밥을 비벼서 완성!"},
    {"이름": "제육볶음", "종류": "식사류", "장르": "한식", "칼로리": 480, "설명": "돼지고기를 고추장·간장 양념에 볶아주세요."},
    {"이름": "불고기", "종류": "식사류", "장르": "한식", "칼로리": 420, "설명": "간장·설탕·참기름 양념에 소고기를 구워주세요."},
    {"이름": "라면", "종류": "식사류", "장르": "한식", "칼로리": 500, "설명": "물 끓이고 면·스프 넣고 계란 추가!"},
    {"이름": "잡채", "종류": "식사류", "장르": "한식", "칼로리": 420, "설명": "당면·채소·고기를 간장으로 볶아 섞어주세요."},
    {"이름": "닭볶음탕", "종류": "식사류", "장르": "한식", "칼로리": 450, "설명": "고추장 양념에 닭과 감자·당근을 조려주세요."},
    {"이름": "육개장", "종류": "식사류", "장르": "한식", "칼로리": 350, "설명": "소고기·고사리·대파를 넣고 얼큰하게 끓이세요."},
    {"이름": "미역국", "종류": "식사류", "장르": "한식", "칼로리": 80, "설명": "참기름에 미역을 볶다가 물 붓고 끓이세요."},
    {"이름": "갈비탕", "종류": "식사류", "장르": "한식", "칼로리": 480, "설명": "소갈비를 맑은 육수에 푹 끓여주세요."},
    {"이름": "냉면", "종류": "식사류", "장르": "한식", "칼로리": 480, "설명": "육수를 차갑게 식혀 메밀면 위에 부어주세요."},
    {"이름": "칼국수", "종류": "식사류", "장르": "한식", "칼로리": 520, "설명": "닭육수에 칼국수 면을 넣고 채소와 끓이세요."},
    {"이름": "콩나물국밥", "종류": "식사류", "장르": "한식", "칼로리": 380, "설명": "콩나물 육수에 밥 넣고 새우젓으로 간하세요."},
    {"이름": "부대찌개", "종류": "식사류", "장르": "한식", "칼로리": 520, "설명": "햄·소시지·두부·김치를 육수에 넣고 끓이세요."},
    {"이름": "삼계탕", "종류": "식사류", "장르": "한식", "칼로리": 560, "설명": "닭에 찹쌀·인삼·대추를 넣고 푹 삶아주세요."},
    {"이름": "닭갈비", "종류": "식사류", "장르": "한식", "칼로리": 480, "설명": "고추장 양념에 닭과 채소를 볶아주세요."},
    # ─── 식사류 / 양식 ───
    {"이름": "토마토 파스타", "종류": "식사류", "장르": "양식", "칼로리": 620, "설명": "마늘 볶고 토마토소스에 삶은 면을 버무리세요."},
    {"이름": "크림 파스타", "종류": "식사류", "장르": "양식", "칼로리": 750, "설명": "생크림·파마산 치즈로 진한 크림소스를 만드세요."},
    {"이름": "카르보나라", "종류": "식사류", "장르": "양식", "칼로리": 780, "설명": "계란노른자·치즈·베이컨으로 소스를 만들어주세요."},
    {"이름": "알리오 올리오", "종류": "식사류", "장르": "양식", "칼로리": 580, "설명": "올리브오일·마늘·페페론치노로 간단하게!"},
    {"이름": "오므라이스", "종류": "식사류", "장르": "양식", "칼로리": 680, "설명": "케찹볶음밥을 얇은 계란으로 감싸주세요."},
    {"이름": "스테이크", "종류": "식사류", "장르": "양식", "칼로리": 700, "설명": "팬을 달궈 겉은 바삭 속은 촉촉하게 구워주세요."},
    {"이름": "리조또", "종류": "식사류", "장르": "양식", "칼로리": 580, "설명": "쌀을 버터에 볶다가 육수를 조금씩 넣어 익히세요."},
    {"이름": "클럽 샌드위치", "종류": "식사류", "장르": "양식", "칼로리": 520, "설명": "식빵·닭가슴살·베이컨·야채를 층층이 쌓아주세요."},
    {"이름": "에그 베네딕트", "종류": "식사류", "장르": "양식", "칼로리": 650, "설명": "잉글리시 머핀 위에 수란과 홀랜데이즈 소스를 올리세요."},
    {"이름": "함박스테이크", "종류": "식사류", "장르": "양식", "칼로리": 620, "설명": "다진 고기를 동그랗게 빚어 소스와 함께 구워주세요."},
    # ─── 식사류 / 일식 ───
    {"이름": "볶음우동", "종류": "식사류", "장르": "일식", "칼로리": 520, "설명": "채소·고기를 간장·굴소스에 볶다가 우동면 추가!"},
    {"이름": "돈부리 (덮밥)", "종류": "식사류", "장르": "일식", "칼로리": 650, "설명": "달걀·닭고기를 간장 육수에 익혀 밥 위에 올리세요."},
    {"이름": "돈카츠", "종류": "식사류", "장르": "일식", "칼로리": 620, "설명": "돼지고기에 빵가루 묻혀 튀긴 뒤 소스 뿌리세요."},
    {"이름": "가라아게", "종류": "식사류", "장르": "일식", "칼로리": 480, "설명": "간장·생강에 재운 닭을 튀겨주세요."},
    {"이름": "오야코동", "종류": "식사류", "장르": "일식", "칼로리": 620, "설명": "닭고기와 계란을 달달한 육수에 익혀 밥 위에!"},
    {"이름": "미소라멘", "종류": "식사류", "장르": "일식", "칼로리": 520, "설명": "된장 베이스 육수에 면과 차슈·계란을 올리세요."},
    {"이름": "자루소바", "종류": "식사류", "장르": "일식", "칼로리": 350, "설명": "삶은 소바를 냉수에 씻어 쯔유에 찍어 드세요."},
    {"이름": "오코노미야키", "종류": "식사류", "장르": "일식", "칼로리": 550, "설명": "양배추·새우·오징어를 반죽에 섞어 부쳐주세요."},
    {"이름": "규동", "종류": "식사류", "장르": "일식", "칼로리": 580, "설명": "소고기와 양파를 달콤짭짤한 육수에 조려 밥에 올리세요."},
    # ─── 식사류 / 중식 ───
    {"이름": "짜장면", "종류": "식사류", "장르": "중식", "칼로리": 700, "설명": "춘장에 양파·돼지고기를 볶아 면에 버무리세요."},
    {"이름": "짬뽕", "종류": "식사류", "장르": "중식", "칼로리": 580, "설명": "해물·채소를 고추기름에 볶아 육수 붓고 끓이세요."},
    {"이름": "마파두부", "종류": "식사류", "장르": "중식", "칼로리": 420, "설명": "두부·다진고기를 두반장 소스에 볶아주세요."},
    {"이름": "마라탕", "종류": "식사류", "장르": "중식", "칼로리": 650, "설명": "마라 육수에 원하는 재료를 넣고 끓이세요."},
    {"이름": "탕수육", "종류": "식사류", "장르": "중식", "칼로리": 680, "설명": "돼지고기 튀김에 달콤한 탕수 소스를 얹으세요."},
    {"이름": "깐풍기", "종류": "식사류", "장르": "중식", "칼로리": 620, "설명": "닭을 바삭하게 튀겨 매콤달콤한 소스와 버무리세요."},
    {"이름": "중식 볶음밥", "종류": "식사류", "장르": "중식", "칼로리": 600, "설명": "계란·채소를 강불에 빠르게 볶아 완성!"},
    # ─── 반찬 ───
    {"이름": "계란말이", "종류": "반찬", "장르": "한식", "칼로리": 180, "설명": "계란을 풀어 약불에서 돌돌 말아주세요."},
    {"이름": "계란찜", "종류": "반찬", "장르": "한식", "칼로리": 120, "설명": "계란에 물 섞어 약불에서 부드럽게 쪄주세요."},
    {"이름": "두부조림", "종류": "반찬", "장르": "한식", "칼로리": 160, "설명": "두부를 굽고 양념간장에 조려주세요."},
    {"이름": "시금치나물", "종류": "반찬", "장르": "한식", "칼로리": 80, "설명": "데친 시금치에 참기름·마늘·간장으로 무쳐주세요."},
    {"이름": "콩나물무침", "종류": "반찬", "장르": "한식", "칼로리": 70, "설명": "삶은 콩나물에 참기름·소금·파로 무쳐주세요."},
    {"이름": "멸치볶음", "종류": "반찬", "장르": "한식", "칼로리": 180, "설명": "마른 멸치를 간장·설탕으로 달달하게 볶아주세요."},
    {"이름": "감자조림", "종류": "반찬", "장르": "한식", "칼로리": 200, "설명": "감자를 간장 양념에 조려주세요."},
    {"이름": "고구마조림", "종류": "반찬", "장르": "한식", "칼로리": 230, "설명": "고구마를 꿀·간장에 졸이면 완성!"},
    {"이름": "고등어조림", "종류": "반찬", "장르": "한식", "칼로리": 280, "설명": "무·고등어를 간장·고추장 양념으로 조려주세요."},
    {"이름": "버섯볶음", "종류": "반찬", "장르": "한식", "칼로리": 90, "설명": "버섯을 간장·마늘로 볶아주세요."},
    {"이름": "오이무침", "종류": "반찬", "장르": "한식", "칼로리": 60, "설명": "채 썬 오이를 고추장·식초로 무쳐주세요."},
    {"이름": "애호박볶음", "종류": "반찬", "장르": "한식", "칼로리": 100, "설명": "애호박을 참기름·마늘로 볶아주세요."},
    {"이름": "도라지무침", "종류": "반찬", "장르": "한식", "칼로리": 90, "설명": "도라지를 소금으로 주물러 쓴맛 빼고 무치세요."},
    {"이름": "김구이", "종류": "반찬", "장르": "한식", "칼로리": 60, "설명": "김에 참기름과 소금을 발라 구워주세요."},
    # ─── 디저트 ───
    {"이름": "바나나 스무디", "종류": "디저트", "장르": "기타", "칼로리": 200, "설명": "바나나·우유·꿀을 블렌더에 갈아주세요."},
    {"이름": "그릭요거트 파르페", "종류": "디저트", "장르": "양식", "칼로리": 250, "설명": "그릭요거트에 과일·그래놀라를 올리면 완성!"},
    {"이름": "찹쌀떡", "종류": "디저트", "장르": "한식", "칼로리": 180, "설명": "찹쌀가루를 반죽해 팥소를 넣고 빚어주세요."},
    {"이름": "팬케이크", "종류": "디저트", "장르": "양식", "칼로리": 420, "설명": "반죽을 약불에서 기포가 올라오면 뒤집어주세요."},
    {"이름": "와플", "종류": "디저트", "장르": "양식", "칼로리": 380, "설명": "와플 기계에 반죽 붓고 노릇하게 구워주세요."},
    {"이름": "티라미수", "종류": "디저트", "장르": "양식", "칼로리": 350, "설명": "마스카포네 크림과 에스프레소 시럽으로 완성!"},
    {"이름": "빙수", "종류": "디저트", "장르": "한식", "칼로리": 320, "설명": "얼음을 곱게 갈아 팥·연유·과일을 올리세요."},
    {"이름": "크레이프", "종류": "디저트", "장르": "양식", "칼로리": 280, "설명": "얇은 크레이프에 딸기·크림을 넣어 말아주세요."},
    {"이름": "초코 퐁듀", "종류": "디저트", "장르": "양식", "칼로리": 400, "설명": "초콜릿 녹여 과일·마시멜로를 찍어 드세요."},
    {"이름": "아이스크림 샌드위치", "종류": "디저트", "장르": "기타", "칼로리": 350, "설명": "쿠키 사이에 아이스크림을 넣어주세요."},
    # ─── 아침대용 ───
    {"이름": "오트밀", "종류": "아침대용", "장르": "양식", "칼로리": 300, "설명": "오트밀에 뜨거운 우유를 붓고 과일을 올리세요."},
    {"이름": "계란 토스트", "종류": "아침대용", "장르": "양식", "칼로리": 380, "설명": "식빵에 계란 프라이와 치즈를 올려 구워주세요."},
    {"이름": "간단 김밥", "종류": "아침대용", "장르": "한식", "칼로리": 350, "설명": "밥·햄·계란·시금치로 간단하게 말아주세요."},
    {"이름": "미숫가루 쉐이크", "종류": "아침대용", "장르": "한식", "칼로리": 280, "설명": "미숫가루·우유·꿀을 섞으면 5분 완성!"},
    {"이름": "씨리얼 + 우유", "종류": "아침대용", "장르": "기타", "칼로리": 320, "설명": "그릇에 씨리얼 붓고 차가운 우유를 부어주세요."},
    {"이름": "프렌치 토스트", "종류": "아침대용", "장르": "양식", "칼로리": 380, "설명": "계란·우유 적신 식빵을 버터에 노릇하게 구워주세요."},
    {"이름": "죽 (야채죽)", "종류": "아침대용", "장르": "한식", "칼로리": 200, "설명": "불린 쌀을 참기름에 볶다가 물 붓고 끓이세요."},
    {"이름": "그릭요거트 + 그래놀라", "종류": "아침대용", "장르": "양식", "칼로리": 350, "설명": "그릭요거트 위에 그래놀라와 꿀을 뿌리세요."},
    {"이름": "아보카도 토스트", "종류": "아침대용", "장르": "양식", "칼로리": 400, "설명": "으깬 아보카도에 레몬즙·소금 뿌려 식빵에 올리세요."},
    {"이름": "바나나 팬케이크", "종류": "아침대용", "장르": "기타", "칼로리": 320, "설명": "바나나·계란 2개만으로 만드는 초간단 팬케이크!"},
    # ─── 간식 ───
    {"이름": "떡볶이", "종류": "간식", "장르": "한식", "칼로리": 380, "설명": "고추장 양념에 떡과 어묵을 넣고 졸이세요."},
    {"이름": "로제 떡볶이", "종류": "간식", "장르": "한식", "칼로리": 500, "설명": "크림소스와 고추장을 섞어 부드럽게 만들어요."},
    {"이름": "감자전", "종류": "간식", "장르": "한식", "칼로리": 220, "설명": "갈은 감자를 팬에 노릇하게 부쳐주세요."},
    {"이름": "호떡", "종류": "간식", "장르": "한식", "칼로리": 230, "설명": "반죽에 흑설탕·계피 소를 넣어 부쳐주세요."},
    {"이름": "군고구마", "종류": "간식", "장르": "한식", "칼로리": 180, "설명": "에어프라이어 180도에서 40분!"},
    {"이름": "나초 + 살사", "종류": "간식", "장르": "양식", "칼로리": 300, "설명": "나초 칩에 살사 소스를 곁들이면 완성!"},
    {"이름": "에다마메", "종류": "간식", "장르": "일식", "칼로리": 120, "설명": "소금물에 삶아 소금을 살짝 뿌려 드세요."},
    {"이름": "팝콘", "종류": "간식", "장르": "기타", "칼로리": 200, "설명": "팝콘 옥수수에 버터·소금으로 간해주세요."},
    {"이름": "에너지볼", "종류": "간식", "장르": "기타", "칼로리": 180, "설명": "오트밀·땅콩버터·꿀을 섞어 동글게 빚어 냉장 보관."},
    {"이름": "타코야키", "종류": "간식", "장르": "일식", "칼로리": 320, "설명": "문어를 넣은 반죽을 구워 소스와 가츠오부시를 올리세요."},
    {"이름": "감자칩 나초", "종류": "간식", "장르": "양식", "칼로리": 350, "설명": "감자칩에 살사·사워크림·치즈를 올려주세요."},
    {"이름": "고구마 라떼", "종류": "간식", "장르": "한식", "칼로리": 250, "설명": "찐 고구마를 우유와 함께 블렌딩하세요."},
]

DIET_PLANS = {
    "다이어트 (저칼로리)": {
        "목표칼로리": 1400,
        "설명": "하루 1400kcal 이하로 체중 감량",
        "식단": [
            {"시간": "아침", "메뉴": "오트밀 + 삶은 계란", "칼로리": 300, "팁": "단백질 위주 아침으로 포만감 유지"},
            {"시간": "점심", "메뉴": "닭가슴살 샐러드 + 현미밥 반공기", "칼로리": 450, "팁": "드레싱은 올리브오일+레몬즙 추천"},
            {"시간": "저녁", "메뉴": "된장찌개 + 나물 반찬 + 현미밥 반공기", "칼로리": 420, "팁": "저녁은 탄수화물 줄이기"},
            {"시간": "간식", "메뉴": "방울토마토 + 아몬드 10개", "칼로리": 130, "팁": "야식 충동 올 때 대신 먹기"},
        ],
    },
    "균형 유지": {
        "목표칼로리": 1800,
        "설명": "하루 1800kcal로 체중 유지",
        "식단": [
            {"시간": "아침", "메뉴": "통밀빵 샌드위치 + 우유", "칼로리": 450, "팁": "아침을 든든히 먹어야 점심 과식 방지"},
            {"시간": "점심", "메뉴": "백반 (밥 + 국 + 반찬 3가지)", "칼로리": 700, "팁": "점심이 하루 중 가장 든든하게"},
            {"시간": "저녁", "메뉴": "두부조림 + 나물 + 밥 한공기", "칼로리": 500, "팁": "저녁은 가볍게"},
            {"시간": "간식", "메뉴": "과일 + 견과류", "칼로리": 150, "팁": "오후 3~4시에 혈당 유지용으로"},
        ],
    },
    "벌크업 (고칼로리)": {
        "목표칼로리": 2500,
        "설명": "하루 2500kcal로 근육 증가",
        "식단": [
            {"시간": "아침", "메뉴": "계란 3개 + 밥 + 고구마", "칼로리": 700, "팁": "운동 전 탄수화물+단백질 충분히"},
            {"시간": "점심", "메뉴": "닭가슴살 200g + 밥 2공기 + 채소", "칼로리": 900, "팁": "단백질 30g 이상 섭취 목표"},
            {"시간": "저녁", "메뉴": "삼겹살 + 밥 + 된장찌개", "칼로리": 700, "팁": "운동 후 회복용 단백질"},
            {"시간": "간식", "메뉴": "프로틴 쉐이크 + 바나나 2개", "칼로리": 400, "팁": "운동 직후 30분 내 섭취 효과적"},
        ],
    },
}


def init_state():
    if "meals" not in st.session_state:
        st.session_state.meals = [
            {"날짜": "2026-05-03", "음식": "순두부찌개", "식사유형": "외식", "카테고리": "한식", "칼로리": 300, "가격": 8000},
            {"날짜": "2026-05-07", "음식": "계란볶음밥", "식사유형": "집밥(자취밥)", "카테고리": "한식", "칼로리": 550, "가격": 1500},
            {"날짜": "2026-05-10", "음식": "떡볶이", "식사유형": "외식", "카테고리": "분식", "칼로리": 380, "가격": 5000},
            {"날짜": "2026-05-14", "음식": "된장찌개", "식사유형": "집밥(자취밥)", "카테고리": "한식", "칼로리": 280, "가격": 2000},
            {"날짜": "2026-05-18", "음식": "치킨", "식사유형": "외식", "카테고리": "패스트푸드", "칼로리": 800, "가격": 20000},
            {"날짜": "2026-05-21", "음식": "라면", "식사유형": "집밥(자취밥)", "카테고리": "한식", "칼로리": 500, "가격": 1000},
            {"날짜": "2026-05-25", "음식": "초밥", "식사유형": "외식", "카테고리": "일식", "칼로리": 350, "가격": 14000},
            {"날짜": "2026-05-28", "음식": "파스타", "식사유형": "외식", "카테고리": "양식", "칼로리": 650, "가격": 13000},
            {"날짜": "2026-06-01", "음식": "김치찌개", "식사유형": "외식", "카테고리": "한식", "칼로리": 450, "가격": 9000},
            {"날짜": "2026-06-02", "음식": "마르게리타 피자", "식사유형": "외식", "카테고리": "양식", "칼로리": 680, "가격": 18000},
            {"날짜": "2026-06-03", "음식": "짜장면", "식사유형": "집밥(자취밥)", "카테고리": "중식", "칼로리": 700, "가격": 3000},
            {"날짜": "2026-06-04", "음식": "초밥 세트", "식사유형": "외식", "카테고리": "일식", "칼로리": 350, "가격": 15000},
            {"날짜": "2026-06-05", "음식": "떡볶이", "식사유형": "집밥(자취밥)", "카테고리": "분식", "칼로리": 380, "가격": 2000},
            {"날짜": "2026-06-06", "음식": "아메리카노 + 케이크", "식사유형": "외식", "카테고리": "카페/디저트", "칼로리": 360, "가격": 11000},
            {"날짜": "2026-06-07", "음식": "김치볶음밥", "식사유형": "집밥(자취밥)", "카테고리": "한식", "칼로리": 550, "가격": 1500},
            {"날짜": "2026-06-08", "음식": "치즈버거", "식사유형": "외식", "카테고리": "패스트푸드", "칼로리": 620, "가격": 8500},
            {"날짜": "2026-06-09", "음식": "된장찌개", "식사유형": "집밥(자취밥)", "카테고리": "한식", "칼로리": 280, "가격": 2000},
            {"날짜": "2026-06-10", "음식": "파스타", "식사유형": "외식", "카테고리": "양식", "칼로리": 650, "가격": 14000},
        ]

    if "restaurants" not in st.session_state:
        st.session_state.restaurants = [
            {"이름": "을지로 골뱅이", "시도": "서울", "구군": "중구", "카테고리": "한식", "평점": 5, "메모": "골뱅이무침 최고"},
            {"이름": "홍대 파스타집", "시도": "서울", "구군": "마포구", "카테고리": "양식", "평점": 4, "메모": "크림파스타 추천"},
            {"이름": "강남 스시오마카세", "시도": "서울", "구군": "강남구", "카테고리": "일식", "평점": 5, "메모": "가성비 좋음"},
            {"이름": "성수동 카페", "시도": "서울", "구군": "성동구", "카테고리": "카페/디저트", "평점": 4, "메모": "분위기 굿"},
            {"이름": "명동 칼국수", "시도": "서울", "구군": "중구", "카테고리": "한식", "평점": 5, "메모": "always 웨이팅"},
        ]

    if "expenses" not in st.session_state:
        st.session_state.expenses = [
            {"날짜": "2026-05-02", "항목": "외식", "금액": 8000},
            {"날짜": "2026-05-05", "항목": "배달", "금액": 18000},
            {"날짜": "2026-05-09", "항목": "카페", "금액": 7500},
            {"날짜": "2026-05-12", "항목": "장보기", "금액": 42000},
            {"날짜": "2026-05-16", "항목": "외식", "금액": 20000},
            {"날짜": "2026-05-20", "항목": "배달", "금액": 15000},
            {"날짜": "2026-05-24", "항목": "카페", "금액": 9000},
            {"날짜": "2026-05-28", "항목": "장보기", "금액": 31000},
            {"날짜": "2026-05-30", "항목": "외식", "금액": 14000},
            {"날짜": "2026-06-01", "항목": "외식", "금액": 9000},
            {"날짜": "2026-06-02", "항목": "외식", "금액": 18000},
            {"날짜": "2026-06-03", "항목": "배달", "금액": 16000},
            {"날짜": "2026-06-04", "항목": "외식", "금액": 15000},
            {"날짜": "2026-06-05", "항목": "카페", "금액": 5000},
            {"날짜": "2026-06-06", "항목": "카페", "금액": 11000},
            {"날짜": "2026-06-07", "항목": "장보기", "금액": 35000},
            {"날짜": "2026-06-08", "항목": "배달", "금액": 8500},
            {"날짜": "2026-06-09", "항목": "장보기", "금액": 5000},
            {"날짜": "2026-06-10", "항목": "장보기", "금액": 28000},
        ]

    if "roulette_result" not in st.session_state:
        st.session_state.roulette_result = None
    if "budget_goal" not in st.session_state:
        st.session_state.budget_goal = 300000


init_state()

st.title("🍽️ 올인원 푸드 대시보드")
st.caption("먹은 음식 기록 · 맛집 지도 · 레시피 룰렛 · 식비 분석 · 식단 추천")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🍱 음식 다이어리",
    "🗺️ 맛집 지도",
    "🎰 레시피 룰렛",
    "📊 식비 분석",
    "🥗 식단 추천",
])


# ── 탭 1: 음식 다이어리 ──────────────────────────
with tab1:
    st.subheader("🍱 먹은 음식 기록")

    with st.expander("➕ 새 음식 기록 추가"):
        c1, c2, c3 = st.columns(3)
        with c1:
            m_date = st.date_input("날짜", value=date.today(), key="m_date")
        with c2:
            m_food = st.text_input("음식 이름", key="m_food", placeholder="예: 김치찌개")
        with c3:
            m_type = st.selectbox("식사 유형", MEAL_TYPES, key="m_type")

        # 칼로리 자동 추정
        est = estimate_calories(m_food)
        if m_food and est:
            st.caption(
                f"🔢 **추정 칼로리: {est} kcal** (참고용)  \n"
                "출처: 식품의약품안전처 식품영양성분 DB · "
                "국·찌개는 국+밥 세트, 반찬은 1접시(약 100g) 기준 · "
                "조리법·양에 따라 ±20% 이상 차이날 수 있어요."
            )
        elif m_food:
            st.caption("💡 DB에 없는 음식이에요. 칼로리 없이 기록됩니다.")

        c4, c5 = st.columns(2)
        with c4:
            m_cat = st.selectbox("카테고리", MEAL_CATEGORIES, key="m_cat")
        with c5:
            m_price = st.number_input("가격 (원)", min_value=0, value=8000, step=500, key="m_price")

        if st.button("기록 추가", key="add_meal"):
            if m_food.strip():
                st.session_state.meals.append({
                    "날짜": str(m_date),
                    "음식": m_food,
                    "식사유형": m_type,
                    "카테고리": m_cat,
                    "칼로리": est if est else 0,
                    "가격": m_price,
                })
                st.success(f"'{m_food}' 추가 완료!" + (f" (추정 칼로리: {est} kcal)" if est else ""))
                st.rerun()
            else:
                st.error("음식 이름을 입력해주세요!")

    meals_df = pd.DataFrame(st.session_state.meals)
    if "식사유형" not in meals_df.columns:
        meals_df["식사유형"] = "외식"

    if meals_df.empty:
        st.info("아직 기록이 없어요. 위에서 추가해보세요!")
    else:
        meals_df["날짜_dt"] = pd.to_datetime(meals_df["날짜"])
        meals_df["월"] = meals_df["날짜_dt"].dt.to_period("M").astype(str)

        # ── 오늘의 섭취 현황 ──
        today_str = str(date.today())
        today_meals = [m for m in st.session_state.meals if m["날짜"] == today_str]
        today_cal = sum(m["칼로리"] for m in today_meals if m["칼로리"] > 0)
        today_cost = sum(m["가격"] for m in today_meals)
        with st.container(border=True):
            st.markdown(f"**📅 오늘({today_str}) 섭취 현황**")
            tc1, tc2, tc3 = st.columns(3)
            tc1.metric("🍴 오늘 식사 수", f"{len(today_meals)}끼")
            tc2.metric("🔥 오늘 칼로리 (참고용)", f"{today_cal} kcal" if today_cal else "정보 없음")
            tc3.metric("💸 오늘 지출", f"{today_cost:,}원")
            if today_meals:
                st.caption("  ·  ".join(f"{m['음식']}" for m in today_meals))
            else:
                st.caption("오늘 기록된 식사가 없어요.")

        st.divider()

        all_months = sorted(meals_df["월"].unique(), reverse=True)
        sel_month = st.selectbox("📅 월 선택", all_months, key="meal_month",
                                 format_func=lambda x: x.replace("-", "년 ") + "월")
        mdf = meals_df[meals_df["월"] == sel_month].copy()
        has_cal = mdf["칼로리"].sum() > 0

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("🍴 이달 기록", f"{len(mdf)}개")
        k2.metric("🔥 평균 칼로리", f"{mdf[mdf['칼로리']>0]['칼로리'].mean():.0f} kcal" if has_cal else "정보 없음")
        k3.metric("🏠 집밥 비율", f"{(mdf['식사유형'] == '집밥(자취밥)').mean() * 100:.0f}%" if not mdf.empty else "-")
        k4.metric("🏷️ 최애 카테고리", mdf["카테고리"].mode()[0] if not mdf.empty else "-")

        st.divider()
        outside = mdf[mdf["식사유형"] == "외식"].sort_values("날짜", ascending=False)
        homemade = mdf[mdf["식사유형"] == "집밥(자취밥)"].sort_values("날짜", ascending=False)

        sec1, sec2 = st.columns(2)
        with sec1:
            st.markdown(f"#### 🏪 외식 ({len(outside)}건)")
            if outside.empty:
                st.info("이달 외식 기록 없음")
            else:
                st.dataframe(outside[["날짜", "음식", "카테고리", "칼로리", "가격"]],
                             use_container_width=True, hide_index=True)
        with sec2:
            st.markdown(f"#### 🏠 집밥(자취밥) ({len(homemade)}건)")
            if homemade.empty:
                st.info("이달 집밥 기록 없음")
            else:
                st.dataframe(homemade[["날짜", "음식", "카테고리", "칼로리", "가격"]],
                             use_container_width=True, hide_index=True)

        # ── 삭제 ──
        st.divider()
        with st.expander("🗑️ 기록 삭제"):
            meal_labels = [f"{m['날짜']}  |  {m['음식']}  ({m['식사유형']})"
                           for m in st.session_state.meals]
            to_del = st.multiselect("삭제할 항목 선택 (복수 선택 가능)", meal_labels, key="del_meals")
            if st.button("선택 삭제", key="do_del_meals", type="primary"):
                del_set = set(to_del)
                st.session_state.meals = [
                    m for i, m in enumerate(st.session_state.meals)
                    if meal_labels[i] not in del_set
                ]
                st.success(f"{len(del_set)}개 삭제 완료!")
                st.rerun()

        st.divider()
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**이달 카테고리별 비율**")
            cat_count = mdf["카테고리"].value_counts().reset_index()
            cat_count.columns = ["카테고리", "횟수"]
            fig = px.pie(cat_count, names="카테고리", values="횟수",
                         hole=0.4, color_discrete_sequence=COLOR_SEQ)
            fig.update_traces(textinfo="percent+label")
            fig.update_layout(height=300, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            st.markdown("**월별 평균 칼로리 추이** (참고용)")
            cal_data = meals_df[meals_df["칼로리"] > 0]
            if not cal_data.empty:
                monthly_cal = cal_data.groupby("월")["칼로리"].mean().reset_index()
                monthly_cal.columns = ["월", "평균칼로리"]
                fig2 = px.bar(monthly_cal, x="월", y="평균칼로리",
                              color_discrete_sequence=["#D85A30"], text_auto=".0f")
                fig2.update_traces(textposition="outside", textfont_size=13)
                fig2.update_layout(
                    height=420,
                    bargap=0.35,
                    yaxis=dict(showgrid=True, gridcolor="#f0f0f0", zeroline=False,
                               tickfont=dict(size=12)),
                    xaxis=dict(tickfont=dict(size=13)),
                    margin=dict(t=40, b=20),
                    plot_bgcolor="white",
                )
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("칼로리 데이터가 없어요.")

        st.markdown("**월별 외식 vs 집밥 비율**")
        type_month = meals_df.groupby(["월", "식사유형"]).size().reset_index(name="횟수")
        fig3 = px.bar(type_month, x="월", y="횟수", color="식사유형", barmode="stack",
                      color_discrete_sequence=["#D85A30", "#5A9BD8"], text_auto=True)
        fig3.update_traces(textfont_size=12)
        fig3.update_layout(
            height=400,
            bargap=0.35,
            yaxis=dict(showgrid=True, gridcolor="#f0f0f0", zeroline=False,
                       tickfont=dict(size=12)),
            xaxis=dict(tickfont=dict(size=13)),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(t=50, b=20),
            plot_bgcolor="white",
        )
        st.plotly_chart(fig3, use_container_width=True)


# ── 탭 2: 맛집 지도 ──────────────────────────────
with tab2:
    st.subheader("🗺️ 내가 가본 맛집 리스트")
    st.info(
        "**네이버 지도에서 맛집을 찾은 뒤 아래 양식에 기록하세요.**  \n"
        "아래 버튼으로 네이버 지도를 열어 검색할 수 있습니다."
    )
    st.link_button("🗺️ 네이버 지도 열기", "https://map.naver.com")

    st.divider()
    with st.expander("➕ 새 맛집 추가"):
        c1, c2, c3 = st.columns(3)
        with c1:
            r_name = st.text_input("가게 이름", key="r_name")
        with c2:
            r_sido = st.selectbox("시/도", list(KOREA_REGIONS.keys()), key="r_sido")
        with c3:
            r_gugun = st.selectbox("구/군/시", KOREA_REGIONS[r_sido], key="r_gugun")
        c4, c5 = st.columns(2)
        with c4:
            r_cat = st.selectbox("카테고리", MEAL_CATEGORIES, key="r_cat")
        with c5:
            r_rating = st.slider("평점", 1, 5, 4, key="r_rating")
        r_memo = st.text_input("한줄 메모", key="r_memo")
        if r_name:
            st.link_button(f"🔍 '{r_name}' 네이버 지도에서 확인",
                           f"https://map.naver.com/v5/search/{quote(r_name)}")
        if st.button("맛집 추가", key="add_rest"):
            if r_name.strip():
                st.session_state.restaurants.append({
                    "이름": r_name, "시도": r_sido, "구군": r_gugun,
                    "카테고리": r_cat, "평점": r_rating, "메모": r_memo,
                })
                st.success(f"'{r_name}' 추가 완료!")
                st.rerun()
            else:
                st.error("가게 이름을 입력해주세요!")

    rest_df = pd.DataFrame(st.session_state.restaurants)
    if rest_df.empty:
        st.info("아직 등록된 맛집이 없어요!")
    else:
        col_f1, col_f2 = st.columns(2)
        with col_f1:
            filter_sido = st.selectbox("🔍 지역 필터", ["전체"] + list(KOREA_REGIONS.keys()), key="filter_sido")
        with col_f2:
            filter_cat = st.selectbox("🍽️ 카테고리 필터", ["전체"] + MEAL_CATEGORIES, key="filter_cat")

        sort_col = st.selectbox("정렬 기준", ["평점 높은 순", "평점 낮은 순", "이름 순", "카테고리 순"], key="rest_sort")

        filtered = rest_df.copy()
        if filter_sido != "전체":
            filtered = filtered[filtered["시도"] == filter_sido]
        if filter_cat != "전체":
            filtered = filtered[filtered["카테고리"] == filter_cat]

        sort_map = {
            "평점 높은 순": ("평점", False),
            "평점 낮은 순": ("평점", True),
            "이름 순": ("이름", True),
            "카테고리 순": ("카테고리", True),
        }
        s_col, s_asc = sort_map[sort_col]
        filtered = filtered.sort_values(s_col, ascending=s_asc)

        st.markdown(f"**맛집 {len(filtered)}곳**")
        for _, row in filtered.iterrows():
            with st.container(border=True):
                col_info, col_naver, col_del = st.columns([4, 1, 1])
                with col_info:
                    st.markdown(f"**{row['이름']}** {'⭐' * int(row['평점'])}")
                    st.caption(f"📍 {row.get('시도','')} {row.get('구군','')}  ·  🍴 {row['카테고리']}  ·  {row.get('메모','')}")
                with col_naver:
                    st.link_button("네이버 지도", f"https://map.naver.com/v5/search/{quote(row['이름'])}")
                with col_del:
                    if st.button("🗑️ 삭제", key=f"del_rest_{row['이름']}"):
                        st.session_state.restaurants = [
                            r for r in st.session_state.restaurants if r["이름"] != row["이름"]
                        ]
                        st.rerun()


# ── 탭 3: 레시피 룰렛 ────────────────────────────
with tab3:
    st.subheader("🎰 오늘의 요리 룰렛")

    col_sel, col_spin = st.columns([2, 1])
    with col_sel:
        genre_options = ["전체", "한식", "양식", "일식", "중식"]
        cat_options = ["전체", "식사류", "반찬", "디저트", "아침대용", "간식"]
        sel_genre = st.selectbox("장르 선택",
            genre_options, format_func=lambda x: f"{GENRE_EMOJI.get(x, '🎲')} {x}", key="roulette_genre")
        sel_cat = st.selectbox("종류 선택",
            cat_options, format_func=lambda x: f"{CAT_EMOJI.get(x, '📂')} {x}", key="roulette_cat")

        pool = [r for r in RECIPES
                if (sel_genre == "전체" or r["장르"] == sel_genre)
                and (sel_cat == "전체" or r["종류"] == sel_cat)]
        st.caption(f"해당하는 레시피 **{len(pool)}**개")

    with col_spin:
        st.write("")
        st.write("")
        if st.button("🎰 룰렛 돌리기!", use_container_width=True, key="spin"):
            if pool:
                st.session_state.roulette_result = random.choice(pool)
                st.balloons()
            else:
                st.warning("해당하는 레시피가 없어요!")
                st.session_state.roulette_result = None

    if st.session_state.roulette_result:
        r = st.session_state.roulette_result
        st.divider()
        st.markdown("### 🎉 오늘의 요리!")
        with st.container(border=True):
            h1, h2, h3, h4 = st.columns([3, 1, 1, 1])
            h1.markdown(f"## {r['이름']}")
            h2.metric("장르", f"{GENRE_EMOJI.get(r['장르'], '')} {r['장르']}")
            h3.metric("종류", f"{CAT_EMOJI.get(r['종류'], '')} {r['종류']}")
            h4.metric("칼로리", f"{r['칼로리']} kcal")
            st.write(f"💬 {r['설명']}")
            yt_url = f"https://www.youtube.com/results?search_query={quote(r['이름'] + ' 레시피 만들기')}"
            st.link_button("▶ 유튜브 레시피 영상 보기", yt_url)

    st.divider()
    st.markdown("### 📋 전체 레시피 목록")
    view_genre = st.radio("장르별 보기", ["전체", "한식", "양식", "일식", "중식", "기타"],
                          horizontal=True, key="view_genre")

    for cat in ["식사류", "반찬", "디저트", "아침대용", "간식"]:
        items = [r for r in RECIPES
                 if r["종류"] == cat and (view_genre == "전체" or r["장르"] == view_genre)]
        if not items:
            continue
        with st.expander(f"{CAT_EMOJI[cat]} {cat} ({len(items)}개)"):
            for r in items:
                c1, c2 = st.columns([4, 1])
                with c1:
                    st.markdown(f"**{r['이름']}** &nbsp; {GENRE_EMOJI.get(r['장르'], '')} {r['장르']} · {r['칼로리']} kcal")
                    st.caption(r["설명"])
                with c2:
                    yt_url = f"https://www.youtube.com/results?search_query={quote(r['이름'] + ' 레시피')}"
                    st.link_button("▶ 영상", yt_url, key=f"yt_{r['이름']}")
                st.divider()


# ── 탭 4: 식비 분석 ──────────────────────────────
with tab4:
    st.subheader("📊 한 달 식비 지출 분석")

    with st.expander("➕ 지출 내역 추가"):
        c1, c2, c3 = st.columns(3)
        with c1:
            e_date = st.date_input("날짜", value=date.today(), key="e_date")
        with c2:
            e_item = st.selectbox("항목", ["외식", "배달", "카페", "장보기", "간식", "기타"], key="e_item")
        with c3:
            e_amount = st.number_input("금액 (원)", min_value=0, value=10000, step=1000, key="e_amount")
        if st.button("지출 추가", key="add_exp"):
            st.session_state.expenses.append({"날짜": str(e_date), "항목": e_item, "금액": e_amount})
            st.success("지출 추가 완료!")
            st.rerun()

    exp_df = pd.DataFrame(st.session_state.expenses)
    if exp_df.empty:
        st.info("아직 지출 내역이 없어요!")
    else:
        exp_df["날짜_dt"] = pd.to_datetime(exp_df["날짜"])
        exp_df["월"] = exp_df["날짜_dt"].dt.to_period("M").astype(str)
        all_exp_months = sorted(exp_df["월"].unique(), reverse=True)

        sel_exp_month = st.selectbox("📅 월 선택", all_exp_months, key="exp_month",
                                     format_func=lambda x: x.replace("-", "년 ") + "월")
        edf = exp_df[exp_df["월"] == sel_exp_month].copy()

        prev_idx = all_exp_months.index(sel_exp_month)
        prev_total = None
        if prev_idx + 1 < len(all_exp_months):
            prev_total = exp_df[exp_df["월"] == all_exp_months[prev_idx + 1]]["금액"].sum()

        total = edf["금액"].sum()
        avg = edf["금액"].mean() if not edf.empty else 0
        delta_str = f"{total - prev_total:+,.0f}원 (전월 대비)" if prev_total is not None else None

        # 예산 목표 설정
        with st.expander("🎯 월 예산 목표 설정"):
            new_budget = st.number_input("이달 목표 예산 (원)", min_value=10000,
                                         value=st.session_state.budget_goal, step=10000, key="budget_input")
            if st.button("목표 저장", key="save_budget"):
                st.session_state.budget_goal = new_budget
                st.success(f"목표 예산 {new_budget:,}원으로 설정!")

        budget = st.session_state.budget_goal
        ratio = min(total / budget, 1.0) if budget > 0 else 0
        bar_color = "normal" if ratio < 0.8 else ("off" if ratio < 1.0 else "inverse")
        st.markdown(f"**이달 예산 진행률** — 목표 {budget:,}원 중 **{total:,}원** 사용")
        st.progress(ratio)
        if ratio >= 1.0:
            st.error(f"⚠️ 예산 초과! {total - budget:,}원 초과")
        elif ratio >= 0.8:
            st.warning(f"🔶 예산의 {ratio*100:.0f}% 사용 중 — 남은 예산 {budget - total:,}원")
        else:
            st.success(f"✅ 남은 예산 {budget - total:,}원")

        st.divider()
        k1, k2, k3 = st.columns(3)
        k1.metric("💰 이달 총 식비", f"{total:,}원", delta=delta_str, delta_color="inverse")
        k2.metric("📈 건당 평균", f"{avg:,.0f}원")
        k3.metric("🧾 지출 건수", f"{len(edf)}건")

        st.divider()
        col_a, col_b = st.columns(2)
        with col_a:
            st.markdown("**이달 항목별 지출 비율**")
            item_sum = edf.groupby("항목")["금액"].sum().reset_index()
            fig = px.pie(item_sum, names="항목", values="금액",
                         hole=0.4, color_discrete_sequence=COLOR_SEQ)
            fig.update_traces(textinfo="percent+label")
            fig.update_layout(height=330, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        with col_b:
            st.markdown("**이달 날짜별 지출**")
            day_sum = edf.groupby("날짜")["금액"].sum().reset_index()
            fig2 = px.bar(day_sum, x="날짜", y="금액",
                          color_discrete_sequence=["#1D9E75"], text_auto=",")
            fig2.update_traces(textposition="outside", textfont_size=11)
            fig2.update_layout(
                height=420,
                bargap=0.4,
                yaxis=dict(showgrid=True, gridcolor="#f0f0f0", zeroline=False,
                           tickformat=",", tickfont=dict(size=11)),
                xaxis=dict(tickfont=dict(size=11)),
                margin=dict(t=40, b=20),
                plot_bgcolor="white",
            )
            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("**월별 총 식비 추이**")
        monthly_exp = exp_df.groupby("월")["금액"].sum().reset_index()
        monthly_exp.columns = ["월", "총지출"]
        fig3 = px.bar(monthly_exp, x="월", y="총지출",
                      color_discrete_sequence=["#1D9E75"], text_auto=",")
        fig3.update_traces(textposition="outside", textfont_size=13)
        fig3.update_layout(
            height=420,
            bargap=0.35,
            yaxis=dict(showgrid=True, gridcolor="#f0f0f0", zeroline=False,
                       tickformat=",", tickfont=dict(size=12)),
            xaxis=dict(tickfont=dict(size=13)),
            margin=dict(t=50, b=20),
            plot_bgcolor="white",
        )
        st.plotly_chart(fig3, use_container_width=True)

        st.markdown("**이달 전체 지출 내역**")
        st.dataframe(edf[["날짜", "항목", "금액"]].sort_values("날짜", ascending=False),
                     use_container_width=True, hide_index=True)

        # 삭제
        with st.expander("🗑️ 지출 삭제"):
            exp_labels = [f"{e['날짜']}  |  {e['항목']}  {e['금액']:,}원"
                          for e in st.session_state.expenses]
            to_del_exp = st.multiselect("삭제할 항목 선택", exp_labels, key="del_expenses")
            if st.button("선택 삭제", key="do_del_exp", type="primary"):
                del_set_exp = set(to_del_exp)
                st.session_state.expenses = [
                    e for i, e in enumerate(st.session_state.expenses)
                    if exp_labels[i] not in del_set_exp
                ]
                st.success(f"{len(del_set_exp)}개 삭제 완료!")
                st.rerun()


# ── 탭 5: 식단 추천 ──────────────────────────────
with tab5:
    st.subheader("🥗 맞춤 식단 추천")

    col_goal, col_info = st.columns([1, 2])
    with col_goal:
        goal = st.selectbox("🎯 목표", list(DIET_PLANS.keys()), key="diet_goal")
        weight = st.number_input("체중 (kg)", min_value=30, max_value=200, value=65, step=1)
        height = st.number_input("키 (cm)", min_value=140, max_value=220, value=170, step=1)
        gender = st.radio("성별", ["남성", "여성"], horizontal=True)
        age = st.number_input("나이", min_value=10, max_value=100, value=25, step=1)
        activity = st.selectbox("활동량", ["적음 (주로 앉아서)", "보통 (가벼운 운동)", "많음 (매일 운동)"])

    with col_info:
        bmi = weight / ((height / 100) ** 2)
        bmi_label, bmi_icon = (
            ("저체중", "🔵") if bmi < 18.5 else
            ("정상", "🟢") if bmi < 23 else
            ("과체중", "🟡") if bmi < 25 else
            ("비만", "🔴")
        )
        bmr = (10 * weight + 6.25 * height - 5 * age + 5) if gender == "남성" \
            else (10 * weight + 6.25 * height - 5 * age - 161)
        tdee = bmr * {"적음 (주로 앉아서)": 1.2, "보통 (가벼운 운동)": 1.55, "많음 (매일 운동)": 1.725}[activity]
        plan = DIET_PLANS[goal]
        diff = plan["목표칼로리"] - tdee

        st.metric("BMI", f"{bmi:.1f}  {bmi_icon} {bmi_label}")
        st.metric("하루 권장 칼로리 (TDEE)", f"{tdee:,.0f} kcal")
        if diff < 0:
            st.info(f"🎯 **{goal}** — 목표 {plan['목표칼로리']} kcal (권장 대비 {abs(diff):.0f} kcal 감소)")
        else:
            st.info(f"🎯 **{goal}** — 목표 {plan['목표칼로리']} kcal (권장 대비 {diff:.0f} kcal 증가)")

    st.divider()
    st.markdown(f"### 📋 추천 하루 식단 — {goal}")
    meal_cols = st.columns(len(plan["식단"]))
    for i, meal in enumerate(plan["식단"]):
        with meal_cols[i]:
            with st.container(border=True):
                st.markdown(f"**{meal['시간']}**")
                st.markdown(f"🍽️ {meal['메뉴']}")
                st.metric("칼로리", f"{meal['칼로리']} kcal")
                st.caption(f"💡 {meal['팁']}")

    total_plan_cal = sum(m["칼로리"] for m in plan["식단"])
    st.markdown(f"**총 섭취 칼로리: {total_plan_cal} kcal** (목표: {plan['목표칼로리']} kcal)")

    st.divider()
    st.markdown("### 🍳 목표에 맞는 레시피")
    if goal == "다이어트 (저칼로리)":
        suggested = sorted([r for r in RECIPES if r["칼로리"] <= 300], key=lambda x: x["칼로리"])
    elif goal == "벌크업 (고칼로리)":
        suggested = sorted([r for r in RECIPES if r["칼로리"] >= 500], key=lambda x: x["칼로리"], reverse=True)
    else:
        suggested = sorted([r for r in RECIPES if 280 <= r["칼로리"] <= 600], key=lambda x: x["칼로리"])
    if not suggested:
        suggested = sorted(RECIPES, key=lambda x: x["칼로리"])[:4]

    rec_cols = st.columns(min(len(suggested), 4))
    for i, r in enumerate(suggested[:4]):
        with rec_cols[i]:
            with st.container(border=True):
                st.markdown(f"**{r['이름']}**")
                st.caption(f"{CAT_EMOJI.get(r['종류'],'')} {r['종류']} · {r['칼로리']} kcal")
                st.write(r["설명"])
                yt_url = f"https://www.youtube.com/results?search_query={quote(r['이름'] + ' 레시피')}"
                st.link_button("▶ 영상 보기", yt_url, key=f"diet_yt_{i}")


st.divider()
st.caption("Made with Streamlit · 바이브 코딩 프로젝트 🍽️")
