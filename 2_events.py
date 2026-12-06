from datetime import datetime
from pathlib import Path
import re
import time
import folium
import pandas as pd
import requests
import streamlit as st

try:
    from deep_translator import MyMemoryTranslator
    HAS_TRANSLATOR = True
except ImportError:
    HAS_TRANSLATOR = False

# 주요 국가 및 도시 사전 (한글이름(영어이름) 형식 통일)
COUNTRY_COORDS = {
    # 한반도
    "south korea": (35.9078, 127.7669, "한국(South Korea)"),
    "republic of korea": (35.9078, 127.7669, "한국(Republic of Korea)"),
    "seoul": (37.5665, 126.9780, "한국(Seoul)"),
    "busan": (35.1796, 129.0756, "한국(Busan)"),
    "incheon": (37.4563, 126.7052, "한국(Incheon)"),
    "north korea": (40.3399, 127.5101, "북한(North Korea)"),
    "pyongyang": (39.0392, 125.7625, "북한(Pyongyang)"),
    "korea": (35.9078, 127.7669, "한국(Korea)"),

    # 북아메리카
    "canada": (56.1304, -106.3468, "캐나다(Canada)"),
    "ottawa": (45.4215, -75.6972, "캐나다(Ottawa)"),
    "parliament hill": (45.4236, -75.7009, "캐나다(Parliament Hill)"),
    "toronto": (43.6532, -79.3832, "캐나다(Toronto)"),
    "vancouver": (49.2827, -123.1207, "캐나다(Vancouver)"),
    "montreal": (45.5017, -73.5673, "캐나다(Montreal)"),
    "quebec": (46.8139, -71.2080, "캐나다(Quebec)"),
    "alberta": (53.9333, -116.5765, "캐나다(Alberta)"),
    "ontario": (51.2538, -85.3232, "캐나다(Ontario)"),
    "british columbia": (53.7267, -127.6476, "캐나다(British Columbia)"),

    "united states": (37.0902, -95.7129, "미국(United States)"),
    "new york": (40.7128, -74.0060, "미국(New York)"),
    "new orleans": (29.9511, -90.0715, "미국(New Orleans)"),
    "louisiana": (30.9843, -91.9623, "미국(Louisiana)"),
    "washington": (38.9072, -77.0369, "미국(Washington)"),
    "los angeles": (34.0522, -118.2437, "미국(Los Angeles)"),
    "chicago": (41.8781, -87.6298, "미국(Chicago)"),
    "san francisco": (37.7749, -122.4194, "미국(San Francisco)"),
    "boston": (42.3601, -71.0589, "미국(Boston)"),
    "texas": (31.9686, -99.9018, "미국(Texas)"),
    "california": (36.7783, -119.4179, "미국(California)"),
    "florida": (27.6648, -81.5158, "미국(Florida)"),
    "america": (37.0902, -95.7129, "미국(America)"),
    "mexico": (23.6345, -102.5528, "멕시코(Mexico)"),
    "mexico city": (19.4326, -99.1332, "멕시코(Mexico City)"),

    # 동아시아·동남아시아
    "japan": (36.2048, 138.2529, "일본(Japan)"),
    "tokyo": (35.6762, 139.6503, "일본(Tokyo)"),
    "osaka": (34.6937, 135.5023, "일본(Osaka)"),
    "kyoto": (35.0116, 135.7681, "일본(Kyoto)"),
    "hiroshima": (34.3853, 132.4553, "일본(Hiroshima)"),
    "nagasaki": (32.7503, 129.8777, "일본(Nagasaki)"),
    "fukushima": (37.7503, 140.4676, "일본(Fukushima)"),
    "china": (35.8617, 104.1954, "중국(China)"),
    "beijing": (39.9042, 116.4074, "중국(Beijing)"),
    "shanghai": (31.2304, 121.4737, "중국(Shanghai)"),
    "hong kong": (22.3193, 114.1694, "홍콩(Hong Kong)"),
    "taiwan": (23.6978, 120.9605, "대만(Taiwan)"),
    "taipei": (25.0330, 121.5654, "대만(Taiwan)"),
    "mongolia": (46.8625, 103.8467, "몽골(Mongolia)"),
    "vietnam": (14.0583, 108.2772, "베트남(Vietnam)"),
    "hanoi": (21.0278, 105.8342, "베트남(Hanoi)"),
    "saigon": (10.8231, 106.6297, "베트남(Saigon)"),
    "ho chi minh": (10.8231, 106.6297, "베트남(Ho Chi Minh City)"),
    "thailand": (15.8700, 100.9925, "태국(Thailand)"),
    "bangkok": (13.7563, 100.5018, "태국(Bangkok)"),
    "indonesia": (-0.7893, 113.9213, "인도네시아(Indonesia)"),
    "jakarta": (-6.2088, 106.8456, "인도네시아(Jakarta)"),
    "philippines": (12.8797, 121.7740, "필리핀(Philippines)"),
    "manila": (14.5995, 120.9842, "필리핀(Manila)"),
    "malaysia": (4.2105, 101.9758, "말레이시아(Malaysia)"),
    "singapore": (1.3521, 103.8198, "싱가포르(Singapore)"),
    "myanmar": (21.9162, 95.9560, "미얀마(Myanmar)"),
    "cambodia": (12.5657, 104.9910, "캄보디아(Cambodia)"),
    "laos": (19.8563, 102.4955, "라오스(Laos)"),

    # 남아시아·중앙아시아
    "india": (20.5937, 78.9629, "인도(India)"),
    "new delhi": (28.6139, 77.2090, "인도(New Delhi)"),
    "mumbai": (19.0760, 72.8777, "인도(Mumbai)"),
    "pakistan": (30.3753, 69.3451, "파키스탄(Pakistan)"),
    "bangladesh": (23.6850, 90.3563, "방글라데시(Bangladesh)"),
    "sri lanka": (7.8731, 80.7718, "스리랑카(Sri Lanka)"),
    "nepal": (28.3949, 84.1240, "네팔(Nepal)"),
    "kazakhstan": (48.0196, 66.9237, "카자흐스탄(Kazakhstan)"),
    "uzbekistan": (41.3775, 64.5853, "우즈베키스탄(Uzbekistan)"),
    "afghanistan": (33.9391, 67.7100, "아프가니스탄(Afghanistan)"),

    # 중동
    "turkey": (38.9637, 35.2433, "튀르키예(Turkey)"),
    "turkiye": (38.9637, 35.2433, "튀르키예(Turkiye)"),
    "istanbul": (41.0082, 28.9784, "튀르키예(Istanbul)"),
    "ankara": (39.9334, 32.8597, "튀르키예(Ankara)"),
    "iran": (32.4279, 53.6880, "이란(Iran)"),
    "tehran": (35.6892, 51.3890, "이란(Tehran)"),
    "iraq": (33.2232, 43.6793, "이라크(Iraq)"),
    "baghdad": (33.3152, 44.3661, "이라크(Baghdad)"),
    "israel": (31.0461, 34.8516, "이스라엘(Israel)"),
    "jerusalem": (31.7683, 35.2137, "이스라엘(Jerusalem)"),
    "palestine": (31.9522, 35.2332, "팔레스타인(Palestine)"),
    "gaza": (31.5017, 34.4668, "팔레스타인(Gaza)"),
    "syria": (34.8021, 38.9968, "시리아(Syria)"),
    "damascus": (33.5138, 36.2765, "시리아(Damascus)"),
    "lebanon": (33.8547, 35.8623, "레바논(Lebanon)"),
    "beirut": (33.8938, 35.5018, "레바논(Beirut)"),
    "saudi arabia": (23.8859, 45.0792, "사우디아라비아(Saudi Arabia)"),
    "riyadh": (24.7136, 46.6753, "사우디아라비아(Riyadh)"),
    "united arab emirates": (23.4241, 53.8478, "아랍에미리트(United Arab Emirates)"),
    "dubai": (25.2048, 55.2708, "아랍에미리트(Dubai)"),
    "jordan": (30.5852, 36.2384, "요르단(Jordan)"),
    "yemen": (15.5527, 48.5164, "예멘(Yemen)"),

    # 중남미·카리브
    "brazil": (-14.2350, -51.9253, "브라질(Brazil)"),
    "brasilia": (-15.8267, -47.9218, "브라질(Brasilia)"),
    "rio de janeiro": (-22.9068, -43.1729, "브라질(Rio de Janeiro)"),
    "sao paulo": (-23.5505, -46.6333, "브라질(Sao Paulo)"),
    "argentina": (-38.4161, -63.6167, "아르헨티나(Argentina)"),
    "buenos aires": (-34.6037, -58.3816, "아르헨티나(Buenos Aires)"),
    "chile": (-35.6751, -71.5430, "칠레(Chile)"),
    "santiago": (-33.4489, -70.6693, "칠레(Santiago)"),
    "peru": (-9.1900, -75.0152, "페루(Peru)"),
    "lima": (-12.0464, -77.0428, "페루(Lima)"),
    "colombia": (4.5709, -74.2973, "콜롬비아(Colombia)"),
    "bogota": (4.7110, -74.0721, "콜롬비아(Bogota)"),
    "venezuela": (6.4238, -66.5897, "베네수엘라(Venezuela)"),
    "caracas": (10.4806, -66.9036, "베네수엘라(Caracas)"),
    "cuba": (21.5218, -77.7812, "쿠바(Cuba)"),
    "havana": (23.1136, -82.3666, "쿠바(Havana)"),
    "haiti": (18.9712, -72.2852, "아이티(Haiti)"),
    "bolivia": (-16.2902, -63.5887, "볼리비아(Bolivia)"),
    "ecuador": (-1.8312, -78.1834, "에콰도르(Ecuador)"),
    "uruguay": (-32.5228, -55.7658, "우루과이(Uruguay)"),
    "paraguay": (-23.4425, -58.4438, "파라과이(Paraguay)"),

    # 유럽
    "united kingdom": (55.3781, -3.4360, "영국(United Kingdom)"),
    "great britain": (55.3781, -3.4360, "영국(Great Britain)"),
    "britain": (55.3781, -3.4360, "영국(Britain)"),
    "england": (52.3555, -1.1743, "영국(England)"),
    "scotland": (56.4907, -4.2026, "영국(Scotland)"),
    "london": (51.5072, -0.1276, "영국(London)"),
    "france": (46.2276, 2.2137, "프랑스(France)"),
    "paris": (48.8566, 2.3522, "프랑스(Paris)"),
    "germany": (51.1657, 10.4515, "독일(Germany)"),
    "berlin": (52.5200, 13.4050, "독일(Berlin)"),
    "munich": (48.1351, 11.5820, "독일(Munich)"),
    "italy": (41.8719, 12.5674, "이탈리아(Italy)"),
    "rome": (41.9028, 12.4964, "이탈리아(Rome)"),
    "milan": (45.4642, 9.1900, "이탈리아(Milan)"),
    "spain": (40.4637, -3.7492, "스페인(Spain)"),
    "madrid": (40.4168, -3.7038, "스페인(Madrid)"),
    "barcelona": (41.3874, 2.1686, "스페인(Barcelona)"),
    "portugal": (39.3999, -8.2245, "포르투갈(Portugal)"),
    "lisbon": (38.7223, -9.1393, "포르투갈(Lisbon)"),
    "russia": (61.5240, 105.3188, "러시아(Russia)"),
    "moscow": (55.7558, 37.6173, "러시아(Moscow)"),
    "st. petersburg": (59.9311, 30.3609, "러시아(Saint Petersburg)"),
    "soviet union": (61.5240, 105.3188, "러시아(Soviet Union)"),
    "ukraine": (48.3794, 31.1656, "우크라이나(Ukraine)"),
    "kyiv": (50.4501, 30.5234, "우크라이나(Kyiv)"),
    "poland": (51.9194, 19.1451, "폴란드(Poland)"),
    "warsaw": (52.2297, 21.0122, "폴란드(Warsaw)"),
    "netherlands": (52.1326, 5.2913, "네덜란드(Netherlands)"),
    "amsterdam": (52.3676, 4.9041, "네덜란드(Amsterdam)"),
    "belgium": (50.5039, 4.4699, "벨기에(Belgium)"),
    "brussels": (50.8503, 4.3517, "벨기에(Brussels)"),
    "switzerland": (46.8182, 8.2275, "스위스(Switzerland)"),
    "geneva": (46.2044, 6.1432, "스위스(Geneva)"),
    "austria": (47.5162, 14.5501, "오스트리아(Austria)"),
    "vienna": (48.2082, 16.3738, "오스트리아(Vienna)"),
    "sweden": (60.1282, 18.6435, "스웨덴(Sweden)"),
    "stockholm": (59.3293, 18.0686, "스웨덴(Stockholm)"),
    "norway": (60.4720, 8.4689, "노르웨이(Norway)"),
    "oslo": (59.9139, 10.7522, "노르웨이(Oslo)"),
    "finland": (61.9241, 25.7482, "핀란드(Finland)"),
    "helsinki": (60.1699, 24.9384, "핀란드(Helsinki)"),
    "denmark": (56.2639, 9.5018, "덴마크(Denmark)"),
    "copenhagen": (55.6761, 12.5683, "덴마크(Copenhagen)"),
    "ireland": (53.4129, -8.2439, "아일랜드(Ireland)"),
    "dublin": (53.3498, -6.2603, "아일랜드(Dublin)"),
    "greece": (39.0742, 21.8243, "그리스(Greece)"),
    "athens": (37.9838, 23.7275, "그리스(Athens)"),
    "czech": (49.8175, 15.4730, "체코(Czechia)"),
    "prague": (50.0755, 14.4378, "체코(Prague)"),
    "hungary": (47.1625, 19.5033, "헝가리(Hungary)"),
    "budapest": (47.4979, 19.0402, "헝가리(Budapest)"),
    "romania": (45.9432, 24.9668, "루마니아(Romania)"),
    "bulgaria": (42.7339, 25.4858, "불가리아(Bulgaria)"),
    "serbia": (44.0165, 21.0059, "세르비아(Serbia)"),
    "croatia": (45.1000, 15.2000, "크로아티아(Croatia)"),

    # 아프리카
    "south sudan": (6.8770, 31.3070, "남수단(South Sudan)"),
    "sudan": (12.8628, 30.2176, "수단(Sudan)"),
    "south africa": (-30.5595, 22.9375, "남아프리카공화국(South Africa)"),
    "egypt": (26.8206, 30.8025, "이집트(Egypt)"),
    "cairo": (30.0444, 31.2357, "이집트(Cairo)"),
    "nigeria": (9.0820, 8.6753, "나이지리아(Nigeria)"),
    "kenya": (-0.0236, 37.9062, "케냐(Kenya)"),
    "ethiopia": (9.1450, 40.4897, "에티오피아(Ethiopia)"),
    "somalia": (5.1521, 46.1996, "소말리아(Somalia)"),
    "democratic republic of the congo": (-4.0383, 21.7587, "콩고민주공화국(DR Congo)"),
    "congo": (-0.2280, 15.8277, "콩고(Congo)"),
    "morocco": (31.7917, -7.0926, "모로코(Morocco)"),
    "algeria": (28.0339, 1.6596, "알제리(Algeria)"),
    "tunisia": (33.8869, 9.5375, "튀니지(Tunisia)"),
    "libya": (26.3351, 17.2283, "리비아(Libya)"),
    "ghana": (7.9465, -1.0232, "가나(Ghana)"),
    "uganda": (1.3733, 32.2903, "우간다(Uganda)"),
    "tanzania": (-6.3690, 34.8888, "탄자니아(Tanzania)"),
    "zimbabwe": (-19.0154, 29.1549, "짐바브웨(Zimbabwe)"),

    # 오세아니아
    "australia": (-25.2744, 133.7751, "호주(Australia)"),
    "sydney": (-33.8688, 151.2093, "호주(Sydney)"),
    "melbourne": (-37.8136, 144.9631, "호주(Melbourne)"),
    "new zealand": (-40.9006, 174.8860, "뉴질랜드(New Zealand)"),
}

# 확장 맥락 사전 (한글이름(영어이름) 형식 통일)
EXTRA_CONTEXT_COORDS = {
    # 우주·과학 기관/현장/미션
    "nasa": (28.5729, -80.6490, "미국(NASA)"),
    "kennedy space center": (28.5729, -80.6490, "미국(Kennedy Space Center)"),
    "houston": (29.7604, -95.3698, "미국(Houston)"),
    "space shuttle": (28.5729, -80.6490, "미국(United States)"),
    "columbia": (28.5729, -80.6490, "미국(United States)"),
    "challenger": (28.5729, -80.6490, "미국(United States)"),
    "discovery": (28.5729, -80.6490, "미국(United States)"),
    "atlantis": (28.5729, -80.6490, "미국(United States)"),
    "endeavour": (28.5729, -80.6490, "미국(United States)"),
    "apollo": (28.5729, -80.6490, "미국(United States)"),
    "chandra": (28.5729, -80.6490, "미국(United States)"),
    "hubble": (28.5729, -80.6490, "미국(United States)"),
    "eileen collins": (28.5729, -80.6490, "미국(United States)"),
    "cern": (46.2330, 6.0557, "스위스(CERN)"),
    "greenwich": (51.4769, -0.0005, "영국(Greenwich)"),

    # 문화·예술·문학·건축·학술
    "j.r.r. tolkien": (51.7520, -1.2577, "영국(United Kingdom)"),
    "tolkien": (51.7520, -1.2577, "영국(United Kingdom)"),
    "the hobbit": (51.7520, -1.2577, "영국(United Kingdom)"),
    "lord of the rings": (51.7520, -1.2577, "영국(United Kingdom)"),
    "louvre": (48.8606, 2.3376, "프랑스(Louvre)"),
    "broadway": (40.7590, -73.9845, "미국(Broadway)"),
    "hollywood": (34.0928, -118.3287, "미국(Hollywood)"),
    "cannes": (43.5513, 7.0128, "프랑스(Cannes)"),
    "venice": (45.4408, 12.3155, "이탈리아(Venice)"),
    "florence": (43.7696, 11.2558, "이탈리아(Florence)"),
    "oxford": (51.7520, -1.2577, "영국(Oxford)"),
    "cambridge": (52.2053, 0.1218, "영국(Cambridge)"),
    "harvard": (42.3770, -71.1167, "미국(Harvard)"),
    "mit": (42.3601, -71.0942, "미국(MIT)"),
    "albert einstein": (46.9480, 7.4474, "스위스(Switzerland)"),
    "einstein": (46.9480, 7.4474, "스위스(Switzerland)"),
    "annus mirabilis": (46.9480, 7.4474, "스위스(Switzerland)"),

    # 국적·형용사 표현 매핑
    "american": (37.0902, -95.7129, "미국(United States)"),
    "canadian": (56.1304, -106.3468, "캐나다(Canada)"),
    "british": (55.3781, -3.4360, "영국(United Kingdom)"),
    "english": (52.3555, -1.1743, "영국(England)"),
    "scottish": (56.4907, -4.2026, "영국(Scotland)"),
    "french": (46.2276, 2.2137, "프랑스(France)"),
    "german": (51.1657, 10.4515, "독일(Germany)"),
    "italian": (41.8719, 12.5674, "이탈리아(Italy)"),
    "spanish": (40.4637, -3.7492, "스페인(Spain)"),
    "portuguese": (39.3999, -8.2245, "포르투갈(Portugal)"),
    "russian": (61.5240, 105.3188, "러시아(Russia)"),
    "soviet": (61.5240, 105.3188, "러시아(Soviet Union)"),
    "ukrainian": (48.3794, 31.1656, "우크라이나(Ukraine)"),
    "polish": (51.9194, 19.1451, "폴란드(Poland)"),
    "dutch": (52.1326, 5.2913, "네덜란드(Netherlands)"),
    "belgian": (50.5039, 4.4699, "벨기에(Belgium)"),
    "swiss": (46.8182, 8.2275, "스위스(Switzerland)"),
    "austrian": (47.5162, 14.5501, "오스트리아(Austria)"),
    "swedish": (60.1282, 18.6435, "스웨덴(Sweden)"),
    "norwegian": (60.4720, 8.4689, "노르웨이(Norway)"),
    "finnish": (61.9241, 25.7482, "핀란드(Finland)"),
    "danish": (56.2639, 9.5018, "덴마크(Denmark)"),
    "irish": (53.4129, -8.2439, "아일랜드(Ireland)"),
    "greek": (39.0742, 21.8243, "그리스(Greece)"),
    "czech": (49.8175, 15.4730, "체코(Czechia)"),
    "hungarian": (47.1625, 19.5033, "헝가리(Hungary)"),
    "romanian": (45.9432, 24.9668, "루마니아(Romania)"),
    "turkish": (38.9637, 35.2433, "튀르키예(Turkey)"),

    "korean": (35.9078, 127.7669, "한국(Korea)"),
    "japanese": (36.2048, 138.2529, "일본(Japan)"),
    "chinese": (35.8617, 104.1954, "중국(China)"),
    "taiwanese": (23.6978, 120.9605, "대만(Taiwan)"),
    "vietnamese": (14.0583, 108.2772, "베트남(Vietnam)"),
    "thai": (15.8700, 100.9925, "태국(Thailand)"),
    "indonesian": (-0.7893, 113.9213, "인도네시아(Indonesia)"),
    "filipino": (12.8797, 121.7740, "필리핀(Philippines)"),
    "malaysian": (4.2105, 101.9758, "말레이시아(Malaysia)"),
    "singaporean": (1.3521, 103.8198, "싱가포르(Singapore)"),
    "indian": (20.5937, 78.9629, "인도(India)"),
    "pakistani": (30.3753, 69.3451, "파키스탄(Pakistan)"),
    "iranian": (32.4279, 53.6880, "이란(Iran)"),
    "iraqi": (33.2232, 43.6793, "이라크(Iraq)"),
    "israeli": (31.0461, 34.8516, "이스라엘(Israel)"),
    "saudi": (23.8859, 45.0792, "사우디아라비아(Saudi Arabia)"),

    "mexican": (23.6345, -102.5528, "멕시코(Mexico)"),
    "brazilian": (-14.2350, -51.9253, "브라질(Brazil)"),
    "argentine": (-38.4161, -63.6167, "아르헨티나(Argentina)"),
    "chilean": (-35.6751, -71.5430, "칠레(Chile)"),
    "peruvian": (-9.1900, -75.0152, "페루(Peru)"),
    "colombian": (4.5709, -74.2973, "콜롬비아(Colombia)"),
    "cuban": (21.5218, -77.7812, "쿠바(Cuba)"),

    "egyptian": (26.8206, 30.8025, "이집트(Egypt)"),
    "nigerian": (9.0820, 8.6753, "나이지리아(Nigeria)"),
    "kenyan": (-0.0236, 37.9062, "케냐(Kenya)"),
    "ethiopian": (9.1450, 40.4897, "에티오피아(Ethiopia)"),
    "moroccan": (31.7917, -7.0926, "모로코(Morocco)"),
    "south african": (-30.5595, 22.9375, "남아프리카공화국(South Africa)"),

    "australian": (-25.2744, 133.7751, "호주(Australia)"),
    "new zealander": (-40.9006, 174.8860, "뉴질랜드(New Zealand)"),

    # 스포츠·대회
    "wimbledon": (51.4347, -0.2145, "영국(Wimbledon)"),
    "olympic": (46.5197, 6.6323, "올림픽(Olympic)"),
    "olympics": (46.5197, 6.6323, "올림픽(Olympics)"),
    "world cup": (47.3769, 8.5417, "월드컵(World Cup)"),

    # 우주·극지·해양 맥락
    "moon": (15.0, -30.0, "달(Moon)"),
    "lunar": (15.0, -30.0, "달(Lunar)"),
    "mars": (25.0, 20.0, "화성(Mars)"),
    "spacecraft": (18.0, 5.0, "우주(Space)"),
    "orbit": (18.0, 5.0, "궤도(Orbit)"),
    "antarctica": (-82.8628, 135.0000, "남극(Antarctica)"),
    "arctic": (78.0, 15.0, "북극(Arctic)"),
    "pacific": (-5.0, -150.0, "태평양(Pacific)"),
    "atlantic": (20.0, -40.0, "대서양(Atlantic)"),
}

PREFERRED_CSV_FILENAMES = [
    "EVENTS(!).csv",
]


def get_data_folder_path() -> Path:
    current_dir_data = Path("data")
    if current_dir_data.exists():
        return current_dir_data

    file_parent_data = Path(__file__).resolve().parent / "data"
    if file_parent_data.exists():
        return file_parent_data

    project_root_data = Path(__file__).resolve().parent.parent / "data"
    if project_root_data.exists():
        return project_root_data

    return current_dir_data


def resolve_events_csv_path() -> Path:
    data_dir = get_data_folder_path()
    for filename in PREFERRED_CSV_FILENAMES:
        candidate = data_dir / filename
        if candidate.exists():
            return candidate
    return data_dir / PREFERRED_CSV_FILENAMES[0]


def load_events_data(csv_path: Path) -> pd.DataFrame:
    if not csv_path.exists():
        return pd.DataFrame(columns=["month", "day", "year", "event_en", "event_ko", "event_ko1", "image_url"])

    df = pd.read_csv(csv_path, encoding="utf-8-sig")

    if "event_ko" not in df.columns:
        df["event_ko"] = ""
    if "event_ko1" not in df.columns:
        df["event_ko1"] = ""
    if "image_url" not in df.columns:
        df["image_url"] = ""

    df["month"] = pd.to_numeric(df["month"], errors="coerce")
    df["day"] = pd.to_numeric(df["day"], errors="coerce")
    df["year"] = pd.to_numeric(df["year"], errors="coerce")
    df = df.dropna(subset=["month", "day", "year"])

    df["month"] = df["month"].astype(int)
    df["day"] = df["day"].astype(int)
    df["year"] = df["year"].astype(int)
    df["event_en"] = df["event_en"].fillna("").astype(str)
    df["event_ko"] = df["event_ko"].fillna("").astype(str)
    df["event_ko1"] = df["event_ko1"].fillna("").astype(str)
    df["image_url"] = df["image_url"].fillna("").astype(str)

    if "curated_score" in df.columns:
        df["curated_score"] = pd.to_numeric(df["curated_score"], errors="coerce").fillna(0)

    return df


def select_day_events(df: pd.DataFrame, month: int, day: int, limit: int = 4) -> pd.DataFrame:
    matched = df[(df["month"] == month) & (df["day"] == day)].copy()
    if matched.empty:
        return matched

    if "curated_score" in matched.columns:
        matched = matched.sort_values(by=["curated_score", "year"], ascending=[False, False])
    else:
        matched = matched.sort_values(by="year", ascending=False)

    return matched.head(limit)


def get_korean_description(row: pd.Series) -> str:
    ko1_text = "" if pd.isna(row.get("event_ko1", "")) else str(row.get("event_ko1", "")).strip()
    ko_text = "" if pd.isna(row.get("event_ko", "")) else str(row.get("event_ko", "")).strip()
    en_text = "" if pd.isna(row.get("event_en", "")) else str(row.get("event_en", "")).strip()

    if ko1_text and "MYMEMORY WARNING" not in ko1_text.upper() and ko1_text.lower() != "nan":
        return ko1_text
    if ko_text and "MYMEMORY WARNING" not in ko_text.upper() and ko_text.lower() != "nan":
        return ko_text
    return en_text


@st.cache_data(show_spinner=False)
def search_commons_event_photo(event_en: str, year: int) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9\s-]", " ", event_en)
    stopwords = {
        "the", "a", "an", "in", "on", "at", "of", "for", "to", "and", "or",
        "is", "are", "was", "were", "by", "with", "from", "as", "its", "their",
        "after", "during", "over", "into", "two", "three", "people", "killed",
        "injured", "year", "years",
    }
    keywords = [w for w in cleaned.split() if len(w) > 2 and w.lower() not in stopwords][:4]
    if not keywords:
        return ""

    query = f"{year} {' '.join(keywords)}"
    try:
        resp = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params={
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrnamespace": "6",
                "gsrsearch": f"filetype:bitmap {query}",
                "gsrlimit": "3",
                "prop": "imageinfo",
                "iiprop": "url",
                "iiurlwidth": "480",
            },
            headers={"User-Agent": "BirthdayWorldMapApp/1.0"},
            timeout=4,
        )
        if resp.status_code != 200:
            return ""
        data = resp.json()
        pages = data.get("query", {}).get("pages", {})
        for page in pages.values():
            info_list = page.get("imageinfo", [])
            if info_list:
                thumb_url = info_list[0].get("thumburl") or info_list[0].get("url") or ""
                if thumb_url:
                    return thumb_url
    except Exception:
        return ""

    return ""


def get_event_photo_url(row: pd.Series) -> str:
    custom_url = "" if pd.isna(row.get("image_url", "")) else str(row.get("image_url", "")).strip()
    if custom_url and custom_url.lower() != "nan":
        return custom_url

    en_text = str(row.get("event_en", "")).strip()
    year = int(row.get("year", 2000))
    if en_text:
        return search_commons_event_photo(en_text, year)

    return ""


def format_year_label(year: int) -> str:
    current_year = datetime.now().year
    years_ago = max(0, current_year - year)
    return f"{year}년-지금으로부터 {years_ago}년 전"


def translate_missing_for_day(df: pd.DataFrame, month: int, day: int, csv_path: Path) -> pd.DataFrame:
    if not HAS_TRANSLATOR or df.empty:
        return df

    target_df = select_day_events(df, month, day, limit=4)
    target_indices = target_df.index.tolist()

    needs_translation = False
    for idx in target_indices:
        current_ko = str(df.at[idx, "event_ko1"]).strip()
        if not current_ko or "MYMEMORY WARNING" in current_ko.upper() or current_ko.lower() == "nan":
            needs_translation = True
            break

    if not needs_translation:
        return df

    translator = MyMemoryTranslator(source="en-US", target="ko-KR")
    updated = False

    for idx in target_indices:
        current_ko = str(df.at[idx, "event_ko1"]).strip()
        en_text = str(df.at[idx, "event_en"]).strip()
        is_missing = (not current_ko) or ("MYMEMORY WARNING" in current_ko.upper()) or (current_ko.lower() == "nan")

        if is_missing and en_text:
            try:
                time.sleep(1.2)
                translated = translator.translate(en_text[:450])
                if translated and "MYMEMORY WARNING" not in translated.upper():
                    df.at[idx, "event_ko1"] = translated
                    updated = True
            except Exception:
                break

    if updated:
        try:
            df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        except Exception:
            pass

    return df


def _matches_keyword(lower_text: str, keyword: str) -> bool:
    escaped = re.escape(keyword)
    pattern = rf"(?<!\w){escaped}(?!\w)"
    return re.search(pattern, lower_text) is not None


def find_country_coordinates(event_text: str, index_num: int) -> tuple[float, float, str]:
    lower_text = event_text.lower()
    combined_coords = {**COUNTRY_COORDS, **EXTRA_CONTEXT_COORDS}
    sorted_keys = sorted(combined_coords.keys(), key=len, reverse=True)

    for key in sorted_keys:
        if _matches_keyword(lower_text, key):
            base_lat, base_lon, label = combined_coords[key]
            offset_lat = (index_num - 1.5) * 1.4
            offset_lon = (index_num - 1.5) * 1.8
            return base_lat + offset_lat, base_lon + offset_lon, label

    fallback_spots = [
        (28.0, 10.0, "국가 불명"),
        (15.0, 75.0, "국가 불명"),
        (-15.0, -55.0, "국가 불명"),
        (45.0, -85.0, "국가 불명"),
    ]
    base_lat, base_lon, label = fallback_spots[index_num % len(fallback_spots)]
    return base_lat, base_lon, label


def build_event_map(day_events: pd.DataFrame) -> folium.Map:
    world_map = folium.Map(location=[20.0, 10.0], zoom_start=2, tiles="OpenStreetMap")

    # (테두리 색, 채우기 색)
    palette = [
        ("#E5A95C", "#FFDDA6"),
        ("#E08B8B", "#FFCCCC"),
        ("#67B867", "#B8F3B8"),
        ("#7B86E0", "#CCD1FF"),
    ]

    for i, (_, row) in enumerate(day_events.iterrows()):
        year = int(row["year"])
        year_label = format_year_label(year)
        en_text = str(row["event_en"]).strip()
        description = get_korean_description(row)
        stroke_color, fill_color = palette[i % len(palette)]

        lat, lon, country_name = find_country_coordinates(f"{en_text} {description}", i)
        photo_url = get_event_photo_url(row)

        photo_html = ""
        if photo_url:
            photo_html = (
                f"<img src=\"{photo_url}\" alt=\"{year}년 사건 사진\" "
                f"style='width: 100%; height: 175px; object-fit: cover; border-radius: 8px; "
                f"margin-bottom: 10px; display: block;' "
                f"onerror=\"this.style.display='none';\">"
            )

        popup_html = (
            f"<div style='width: 340px; padding: 6px; font-size: 15px; line-height: 1.55;'>"
            f"<div style='font-size: 17px; font-weight: 700; line-height: 1.4; margin-bottom: 10px;'>"
            f"[{year_label}]<br>"
            f"{country_name}"
            f"</div>"
            f"{photo_html}"
            f"<div>{description}</div>"
            f"</div>"
        )

        folium.CircleMarker(
            location=[lat, lon],
            radius=22,
            color=stroke_color,
            weight=3,
            fill=True,
            fill_color=fill_color,
            fill_opacity=0.88,
            popup=folium.Popup(popup_html, max_width=370),
            tooltip="❗",
        ).add_to(world_map)

    return world_map


def render_page() -> None:
    st.title("생일 세계 지도 - 내 생일에 어떤 일이 일어났을까?")
    st.caption("담당: 정윤서(한문학과)")
    st.write("생일을 입력하면 그 날 일어난 전 세계의 일들을 표시합니다.")

    csv_path = resolve_events_csv_path()
    df = load_events_data(csv_path)

    if df.empty:
        st.error(
            f"'{csv_path}' 파일을 찾을 수 없거나 데이터가 비어 있습니다. "
            "data/ 폴더에 EVENTS(!).csv 파일을 확인해 주세요."
        )
        return

    col1, col2 = st.columns(2)
    with col1:
        selected_month = st.selectbox(
            "월(月) 선택",
            options=list(range(1, 13)),
            index=0,
            key="team_birthday_world_map_month",
        )
    with col2:
        selected_day = st.selectbox(
            "일(日) 선택",
            options=list(range(1, 32)),
            index=0,
            key="team_birthday_world_map_day",
        )

    matched = select_day_events(df, selected_month, selected_day, limit=4)

    if matched.empty:
        st.warning(f"{selected_month}월 {selected_day}일에 해당하는 사건 데이터가 없습니다.")
        return

    df = translate_missing_for_day(df, selected_month, selected_day, csv_path)
    matched = select_day_events(df, selected_month, selected_day, limit=4)

    st.subheader(f"{selected_month}월 {selected_day}일, 그 날 지구에서는...")
    st.caption("지도 위의 동그라미를 클릭하여 설명을 확인해보세요!")

    event_map = build_event_map(matched)
    map_html = event_map._repr_html_()
    st.components.v1.html(map_html, height=620)


if __name__ == "__main__":
    st.set_page_config(page_title="생일 세계 지도 - 내 생일에 어떤 일이 일어났을까?", layout="wide")
    render_page()