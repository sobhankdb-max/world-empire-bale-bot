# -*- coding: utf-8 -*-
"""World Empire Bale Bot - one file.
Install: pip install requests
Run: python main.py
"""
import json, random, sqlite3, time
from datetime import datetime
import requests

TOKEN = "1817025292:RAe7ZEQEENFTxoezgI_TMXCwXCuCV8_ZSMI"
BASE_URL = f"https://tapi.bale.ai/bot{TOKEN}"
DB_NAME = "game.db"
OWNER_USERNAME = "sobhankdb17"   # بدون @
OWNER_ENTRY_TEXT = "مالک"
NEWS_CHANNEL_ID = "4476655432"             # مثلا @YourNewsChannel
FORCE_JOIN_CHANNEL = "4476655432"          # اگر خالی باشد عضویت اجباری خاموش است
START_MONEY = 2500
BASE_DAILY_INCOME = 800
MAX_LEVEL = 100
MAX_SCIENCE = 500
WAR_COOLDOWN = 7 * 24 * 3600
SEASON_DAYS = 45

def today_key(): return datetime.now().strftime("%Y-%m-%d")
def money(n): return f"{int(n):,}".replace(',', '٬')
def now(): return int(time.time())

COUNTRIES = [
    ("IR","🇮🇷 ایران","🛢️ درآمد نفت +12٪",{"oil_income":12}),
    ("US","🇺🇸 آمریکا","✈️ نیروی هوایی +10٪",{"air":10}),
    ("RU","🇷🇺 روسیه","🚜 تانک‌ها +10٪",{"tank":10}),
    ("CN","🇨🇳 چین","🏭 کارخانه‌ها +10٪",{"factory":10}),
    ("TR","🇹🇷 ترکیه","🛸 پهپادها +10٪",{"drone":10}),
    ("DE","🇩🇪 آلمان","🔧 ارتقا ارزان‌تر",{"upgrade_discount":10}),
    ("GB","🇬🇧 انگلیس","🚢 نیروی دریایی +10٪",{"navy":10}),
    ("JP","🇯🇵 ژاپن","🧠 علم +12٪",{"science":12}),
    ("BR","🇧🇷 برزیل","😊 رضایت +8٪",{"sat":8}),
    ("IN","🇮🇳 هند","🪖 سرباز ارزان‌تر",{"soldier_discount":10}),
    ("SA","🇸🇦 عربستان","🛢️ نفت +15٪",{"oil_income":15}),
    ("AE","🇦🇪 امارات","🏦 سقف وام +15٪",{"loan":15}),
    ("EG","🇪🇬 مصر","🌊 راه دریایی +8٪",{"sea":8}),
    ("FR","🇫🇷 فرانسه","🛡️ دفاع +8٪",{"defense":8}),
    ("IT","🇮🇹 ایتالیا","🏛️ شهرسازی +8٪",{"city":8}),
    ("ES","🇪🇸 اسپانیا","🚚 ترابری +8٪",{"transport":8}),
    ("KR","🇰🇷 کره جنوبی","🛰️ جاسوسی +10٪",{"spy":10}),
    ("AU","🇦🇺 استرالیا","⛏️ معادن +10٪",{"mine":10}),
    ("UA","🇺🇦 اوکراین","🛡️ دفاع زمینی +10٪",{"ground_def":10}),
    ("CA","🇨🇦 کانادا","💎 منابع کمیاب +8٪",{"rare":8}),
]
CNAME = {c[0]: c[1] for c in COUNTRIES}
CBONUS = {c[0]: c[3] for c in COUNTRIES}

# مسیرهای ساده بر اساس نقشه؛ بعدا قابل کامل‌تر شدن
ROUTES = {
    ("IR","TR"): ["IR","TR"], ("IR","DE"): ["IR","TR","BG","RO","HU","AT","DE"],
    ("CN","DE"): ["CN","KZ","RU","BY","PL","DE"], ("RU","TR"): ["RU","GE","TR"],
    ("US","GB"): ["US","ATLANTIC","GB"], ("GB","DE"): ["GB","NL","DE"],
    ("JP","US"): ["JP","PACIFIC","US"], ("SA","EG"): ["SA","RED_SEA","EG"],
}

def item(code, id, name, emoji, cat, lvl, price, weight=0, volume=0, atk=0, dfs=0, speed=0, fuel=0, inc=0, sci=0, sat=0, cw=0, cv=0, rare="⚪ معمولی"):
    return dict(code=str(code), id=id, name=name, emoji=emoji, category=cat, level=lvl, price=price, weight=weight, volume=volume, attack=atk, defense=dfs, speed=speed, fuel=fuel, income=inc, science_income=sci, satisfaction=sat, capacity_weight=cw, capacity_volume=cv, rarity=rare)

ITEMS = {
"soldiers":{"title":"🪖 سربازان","items":[
 item(10001,"soldier","سرباز عادی","🪖","soldiers",1,80,.1,1,10,8,10), item(10002,"rifleman","تفنگدار","🪖","soldiers",2,150,.1,1,18,12,10), item(10003,"commando","تکاور","🎖️","soldiers",5,500,.1,1,40,25,15,rare="🟢 کمیاب"), item(10004,"sniper","اسنایپر","🎯","soldiers",8,950,.1,1,80,20,8,rare="🔵 نادر"), item(10005,"engineer","مهندس رزمی","🧰","soldiers",10,1200,.1,1,50,60,8,rare="🔵 نادر"), item(10006,"medic","پزشک نظامی","🏥","soldiers",12,1600,.1,1,20,90,10,sat=1,rare="🔵 نادر"), item(10007,"marines","تفنگداران دریایی","⚓","soldiers",15,2600,.1,1,120,80,14,rare="🟣 حماسی"), item(10008,"paratrooper","چترباز","🪂","soldiers",18,3500,.1,1,150,90,22,rare="🟣 حماسی"), item(10009,"special_forces","نیروهای ویژه","🥷","soldiers",25,7000,.1,1,280,170,25,rare="🟠 افسانه‌ای"), item(10010,"royal_guard","گارد ویژه","👑","soldiers",35,12500,.1,1,450,380,20,rare="🔴 اسطوره‌ای") ]},
"tanks":{"title":"🚜 تانک‌ها","items":[
 item(11001,"t55","T-55","🚜","tanks",1,1200,36,10,70,60,50,8), item(11002,"t72","T-72","🚜","tanks",3,2600,41,12,110,90,60,10), item(11003,"m60","M60","🚜","tanks",4,3100,46,13,125,105,48,12), item(11004,"leopard1","Leopard 1","🚜","tanks",6,4500,42,13,150,110,65,13,rare="🟢 کمیاب"), item(11005,"t90","T-90","🚜","tanks",8,7200,48,15,220,190,60,16,rare="🔵 نادر"), item(11006,"merkava","Merkava","🚜","tanks",12,10500,65,18,260,300,55,20,rare="🔵 نادر"), item(11007,"abrams","M1 Abrams","🚜","tanks",16,16000,62,18,360,330,67,25,rare="🟣 حماسی"), item(11008,"leopard2","Leopard 2","🚜","tanks",20,21000,63,19,430,390,70,27,rare="🟣 حماسی"), item(11009,"k2","K2 Black Panther","🚜","tanks",27,31000,55,18,620,520,70,30,rare="🟠 افسانه‌ای"), item(11010,"armata","T-14 Armata","🚜","tanks",35,48000,55,20,850,760,75,35,rare="🔴 اسطوره‌ای") ]},
"jets":{"title":"✈️ جنگنده‌ها","items":[
 item(12001,"mig21","MiG-21","✈️","jets",4,9000,8,15,120,60,2100,25), item(12002,"f5","F-5","✈️","jets",5,11000,9,16,150,80,1700,25), item(12003,"f16","F-16","✈️","jets",8,18000,9,18,260,160,2100,35,rare="🟢 کمیاب"), item(12004,"mig29","MiG-29","✈️","jets",10,22000,11,20,300,180,2400,38,rare="🟢 کمیاب"), item(12005,"rafale","Rafale","✈️","jets",15,36000,10,22,460,310,1900,45,rare="🔵 نادر"), item(12006,"f18","F/A-18","✈️","jets",17,42000,14,23,500,330,1900,50,rare="🔵 نادر"), item(12007,"su35","Su-35","✈️","jets",22,57000,19,26,720,460,2400,55,rare="🟣 حماسی"), item(12008,"f35","F-35","✈️","jets",30,85000,20,30,1050,760,1900,65,rare="🟠 افسانه‌ای"), item(12009,"j20","J-20","✈️","jets",38,120000,21,33,1350,900,2100,75,rare="🔴 اسطوره‌ای"), item(12010,"su57","Su-57","✈️","jets",42,150000,25,35,1550,1040,2100,80,rare="🔴 اسطوره‌ای") ]},
"drones":{"title":"🛸 پهپادها","items":[
 item(13001,"small_drone","پهپاد سبک","🛸","drones",3,2500,.1,2,40,10,120,2), item(13002,"tb2","Bayraktar TB2","🛸","drones",8,9000,.7,6,150,60,220,8,rare="🟢 کمیاب"), item(13003,"shahed","پهپاد انتحاری","🛸","drones",9,7500,.2,3,220,20,180,5,rare="🟢 کمیاب"), item(13004,"mq1","MQ-1 Predator","🛸","drones",12,14000,1,8,260,90,220,12,rare="🔵 نادر"), item(13005,"mq9","MQ-9 Reaper","🛸","drones",18,26000,2.2,12,430,160,480,20,rare="🟣 حماسی"), item(13006,"stealth_drone","پهپاد شبح","🛸","drones",30,60000,4,20,800,420,900,30,rare="🟠 افسانه‌ای"), item(13007,"swarm_drone","گروه پهپادی","🛸","drones",35,90000,5,25,1100,450,700,40,rare="🟠 افسانه‌ای"), item(13008,"ai_drone","پهپاد هوشمند","🤖","drones",45,150000,5,25,1700,900,1100,50,rare="🔴 اسطوره‌ای"), item(13009,"sea_drone","پهپاد دریایی","🚤","drones",22,39000,3,15,650,260,160,20,rare="🟣 حماسی"), item(13010,"spy_drone","پهپاد جاسوسی","📡","drones",16,21000,1,10,100,120,350,10,sci=2,rare="🔵 نادر") ]},
"ships":{"title":"🚢 نیروی دریایی","items":[
 item(14001,"patrol_boat","قایق گشتی","🚤","ships",3,4000,20,30,60,50,60,15), item(14002,"missile_boat","قایق موشک‌انداز","🚤","ships",7,12000,200,150,250,120,70,35,rare="🟢 کمیاب"), item(14003,"corvette","ناوچه سبک","🚢","ships",12,25000,1500,800,420,280,50,90,rare="🔵 نادر"), item(14004,"frigate","ناوچه","🚢","ships",16,42000,4000,1400,650,500,48,140,rare="🔵 نادر"), item(14005,"destroyer","ناوشکن","🚢","ships",22,80000,9000,3000,1000,800,55,220,rare="🟣 حماسی"), item(14006,"submarine","زیردریایی","🚤","ships",28,120000,7000,2500,1250,900,45,250,rare="🟠 افسانه‌ای"), item(14007,"cruiser","رزم‌ناو","🚢","ships",32,150000,15000,4500,1500,1250,50,320,rare="🟠 افسانه‌ای"), item(14008,"carrier_light","ناو هواپیمابر سبک","🛳️","ships",38,220000,45000,7000,1800,1700,45,500,rare="🔴 اسطوره‌ای"), item(14009,"carrier","ناو هواپیمابر","🛳️","ships",48,400000,100000,10000,3000,2800,50,800,rare="🔴 اسطوره‌ای"), item(14010,"nuclear_sub","زیردریایی هسته‌ای","☢️","ships",55,520000,12000,3500,3800,3000,55,1000,rare="🔴 اسطوره‌ای") ]},
"transport":{"title":"🚚 ترابری","items":[
 item(15001,"pickup","وانت نظامی","🛻","transport",1,700,2,4,speed=90,fuel=2,cw=1,cv=4), item(15002,"truck","کامیون سنگین","🚚","transport",2,2500,8,8,speed=80,fuel=3,cw=30,cv=20), item(15003,"trailer","تریلی تانک‌بر","🚛","transport",6,8000,12,20,speed=70,fuel=8,cw=70,cv=45,rare="🟢 کمیاب"), item(15004,"rail","قطار باری","🚂","transport",10,22000,300,300,speed=120,fuel=20,cw=2000,cv=1000,rare="🔵 نادر"), item(15005,"cargo_ship","کشتی باری","🚢","transport",12,38000,5000,2000,speed=40,fuel=100,cw=100000,cv=5000,rare="🔵 نادر"), item(15006,"c130","C-130 ترابری","✈️","transport",15,50000,70,50,speed=600,fuel=55,cw=20,cv=40,rare="🟣 حماسی"), item(15007,"c17","C-17 ترابری","✈️","transport",22,95000,120,80,speed=830,fuel=90,cw=100,cv=80,rare="🟣 حماسی"), item(15008,"oil_tanker","نفتکش","🛢️","transport",20,85000,30000,5000,speed=35,fuel=150,cw=250000,cv=8000,rare="🟣 حماسی"), item(15009,"sub_transport","زیردریایی ترابری","🚤","transport",30,150000,3000,1200,speed=35,fuel=130,cw=1000,cv=500,rare="🟠 افسانه‌ای"), item(15010,"space_cargo","ترابری فضایی","🚀","transport",60,800000,100,100,speed=10000,fuel=2000,cw=50,cv=50,rare="🔴 اسطوره‌ای") ]},
"mines":{"title":"⛏️ معادن","items":[
 item(16001,"stone_mine","معدن سنگ","🪨","mines",1,2000,inc=120), item(16002,"iron_mine","معدن آهن","⛓️","mines",3,4500,inc=220), item(16003,"coal_mine","معدن زغال‌سنگ","⚫","mines",4,5500,inc=260), item(16004,"copper_mine","معدن مس","🟤","mines",6,8000,inc=360,rare="🟢 کمیاب"), item(16005,"gold_mine","معدن طلا","🪙","mines",9,15000,inc=650,rare="🔵 نادر"), item(16006,"oil_well","چاه نفت","🛢️","mines",13,35000,inc=1500,rare="🟣 حماسی"), item(16007,"gas_field","میدان گاز","🔥","mines",16,42000,inc=1750,rare="🟣 حماسی"), item(16008,"diamond_mine","معدن الماس","💎","mines",25,90000,inc=4000,rare="🟠 افسانه‌ای"), item(16009,"lithium_mine","معدن لیتیوم","🔋","mines",30,130000,inc=4800,sci=5,rare="🟠 افسانه‌ای"), item(16010,"uranium_mine","معدن اورانیوم","☢️","mines",42,250000,inc=9000,sci=10,rare="🔴 اسطوره‌ای") ]},
"city":{"title":"🏛️ شهرسازی","items":[
 item(17001,"bus_station","ایستگاه اتوبوس","🚌","city",1,1200,sat=2), item(17002,"school","مدرسه","🏫","city",2,2500,sci=2,sat=3), item(17003,"police","اداره پلیس","🚓","city",3,3500,dfs=30,sat=4), item(17004,"hospital","بیمارستان","🏥","city",5,7000,sci=1,sat=7), item(17005,"fire_station","آتش‌نشانی","🚒","city",6,6000,sat=5), item(17006,"park","پارک ملی","🌳","city",7,5000,sat=8), item(17007,"university","دانشگاه","🎓","city",12,18000,sci=15,sat=5,rare="🔵 نادر"), item(17008,"metro","مترو","🚇","city",16,38000,inc=500,sat=10,rare="🟣 حماسی"), item(17009,"airport","فرودگاه","🛫","city",20,65000,inc=1000,sat=8,rare="🟣 حماسی"), item(17010,"research_city","شهرک علمی","🔬","city",35,180000,sci=45,sat=12,rare="🔴 اسطوره‌ای") ]},
"space":{"title":"☢️ فضایی و هسته‌ای","items":[
 item(18001,"research_lab","آزمایشگاه تحقیقاتی","🔬","space",10,20000,inc=300,sci=12,rare="🔵 نادر"), item(18002,"cyber_center","مرکز سایبری","💻","space",16,45000,atk=100,dfs=100,sci=20,rare="🟣 حماسی"), item(18003,"nuclear_plant","نیروگاه هسته‌ای","☢️","space",35,280000,inc=12000,sci=25,sat=-3,rare="🔴 اسطوره‌ای"), item(18004,"spy_satellite","ماهواره جاسوسی","🛰️","space",40,350000,sci=20,rare="🔴 اسطوره‌ای"), item(18005,"space_center","مرکز فضایی","🚀","space",45,500000,inc=5000,sci=60,sat=5,rare="🔴 اسطوره‌ای") ]},
}
ALL = {i['id']: i for c in ITEMS.values() for i in c['items']}
BYCODE = {i['code']: i for i in ALL.values()}

QUESTS = {
 "income": ("دریافت درآمد روزانه",1,80,300), "buy": ("خرید ۳ آیتم",3,120,500),
 "shop": ("بازدید از فروشگاه",1,40,100), "science": ("افزایش ۱۰ علم",10,160,600),
 "war": ("شرکت در جنگ",1,200,1000), "upgrade": ("ارتقای یک وسیله",1,160,700)
}
UP_OPTS = [("attack","💣 دمیج +8٪",8),("defense","🛡️ زره +8٪",8),("speed","🚀 سرعت +6٪",6),("fuel","⛽ مصرف کمتر +6٪",6),("accuracy","🎯 دقت +7٪",7),("stealth","🕵️ مخفی‌کاری +5٪",5),("capacity","📦 ظرفیت +10٪",10),("repair","🔧 تعمیرپذیری +5٪",5)]
ALLY_NAMES = ["عقاب‌های شرق","فولاد جهانی","پیمان آسمان","اتحاد اژدها","شیران صحرا","محور دریا","سپاه آفتاب","فرمانروایان نوین","سایه‌های شمال","طوفان آهنین","پادشاهان جهان","ستارگان جنگ","نگهبانان صلح","امپراتوری سرخ","ارتش طلایی","جبهه متحد","قدرت برتر","اتحاد کبرا","پرچم‌های آزاد","نظم نوین"]

# DB
def db():
    con=sqlite3.connect(DB_NAME); con.row_factory=sqlite3.Row; return con

def init_db():
    con=db(); c=con.cursor()
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA synchronous=NORMAL")
    con.execute("PRAGMA busy_timeout=5000")
    c.execute("""CREATE TABLE IF NOT EXISTS users(user_id INTEGER PRIMARY KEY,username TEXT,country_code TEXT UNIQUE,country_name TEXT,level INTEGER DEFAULT 1,xp INTEGER DEFAULT 0,money INTEGER DEFAULT 2500,science INTEGER DEFAULT 0,satisfaction INTEGER DEFAULT 70,reputation INTEGER DEFAULT 100,debt INTEGER DEFAULT 0,loan_daily INTEGER DEFAULT 0,loan_days_left INTEGER DEFAULT 0,last_income_day TEXT DEFAULT '',last_war INTEGER DEFAULT 0,alliance_id INTEGER,border_policy TEXT DEFAULT 'permit',border_tax INTEGER DEFAULT 0,invited_by INTEGER,invite_count INTEGER DEFAULT 0)""")
    c.execute("""CREATE TABLE IF NOT EXISTS owned_items(user_id INTEGER,item_id TEXT,qty INTEGER DEFAULT 0,upgrade INTEGER DEFAULT 0,upgrade_json TEXT DEFAULT '{}',damaged INTEGER DEFAULT 0,PRIMARY KEY(user_id,item_id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS cart(user_id INTEGER,item_id TEXT,qty INTEGER DEFAULT 1,PRIMARY KEY(user_id,item_id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS wishlist(user_id INTEGER,item_id TEXT,PRIMARY KEY(user_id,item_id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS quests(user_id INTEGER,quest_id TEXT,progress INTEGER DEFAULT 0,done INTEGER DEFAULT 0,day_key TEXT,PRIMARY KEY(user_id,quest_id,day_key))""")
    c.execute("""CREATE TABLE IF NOT EXISTS alliances(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT UNIQUE,owner_user_id INTEGER,max_members INTEGER DEFAULT 10,bank INTEGER DEFAULT 0,created_at INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS gift_codes(code TEXT PRIMARY KEY,item_id TEXT,qty INTEGER,max_uses INTEGER,used_count INTEGER DEFAULT 0,money INTEGER DEFAULT 0,xp INTEGER DEFAULT 0,created_at INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS gift_claims(code TEXT,user_id INTEGER,PRIMARY KEY(code,user_id))""")
    c.execute("""CREATE TABLE IF NOT EXISTS discounts(code TEXT PRIMARY KEY,percent INTEGER,expires_at INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS inventions(id INTEGER PRIMARY KEY AUTOINCREMENT,user_id INTEGER,name TEXT,category TEXT,options_json TEXT,created_at INTEGER)""")
    c.execute("""CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value TEXT)""")
    for k,v in [('season_start',str(now())),('force_join','0'),('news_channel',NEWS_CHANNEL_ID)]: c.execute("INSERT OR IGNORE INTO settings VALUES(?,?)",(k,v))
    con.commit(); con.close()

# Bale API
def api(method, data):
    try: return requests.post(f"{BASE_URL}/{method}", json=data, timeout=60).json()
    except Exception as e: print('ERROR:',e); return {}
def send(chat_id,text,kb=None):
    d={'chat_id':chat_id,'text':text}
    if kb: d['reply_markup']=kb
    return api('sendMessage',d)
def answer_callback(cid): api('answerCallbackQuery',{'callback_query_id':cid})
def keyboard(rows): return {'inline_keyboard':rows}
def button(t,c): return {'text':t,'callback_data':c}

# Helpers
def setting(k,default=''):
    con=db(); r=con.execute('SELECT value FROM settings WHERE key=?',(k,)).fetchone(); con.close(); return r['value'] if r else default
def set_setting(k,v):
    con=db(); con.execute('INSERT OR REPLACE INTO settings VALUES(?,?)',(k,str(v))); con.commit(); con.close()
def is_owner(username): return (username or '').replace('@','').lower()==OWNER_USERNAME.lower()
def user(uid):
    con=db(); r=con.execute('SELECT * FROM users WHERE user_id=?',(uid,)).fetchone(); con.close(); return r
def create_user(uid,username,ref=None):
    con=db(); con.execute('INSERT OR IGNORE INTO users(user_id,username,money,invited_by) VALUES(?,?,?,?)',(uid,username,START_MONEY,ref)); con.commit(); con.close()
def bonus(u): return CBONUS.get(u['country_code'],{}) if u else {}
def publish(text):
    ch=setting('news_channel',NEWS_CHANNEL_ID)
    if ch: send(ch,text)
def req_xp(lvl): return 100+(lvl-1)*90+int((lvl-1)**1.45*30)
def power(uid):
    con=db(); rows=con.execute('SELECT * FROM owned_items WHERE user_id=?',(uid,)).fetchall(); con.close(); s=0
    for r in rows:
        it=ALL.get(r['item_id']);
        if it: s+=int((it['attack']+it['defense'])*r['qty']*(1+r['upgrade']*.08))
    u=user(uid); return s + (u['level']*300 if u else 0) + (u['science']*10 if u else 0)
def addxp(uid,amt):
    con=db(); con.execute('UPDATE users SET xp=xp+? WHERE user_id=?',(amt,uid)); con.commit(); con.close(); check_level(uid)
def check_level(uid):
    u=user(uid); con=db()
    while u and u['level']<MAX_LEVEL and u['xp']>=req_xp(u['level']):
        nl=u['level']+1; reward=nl*600
        con.execute('UPDATE users SET level=?,xp=xp-?,money=money+? WHERE user_id=?',(nl,req_xp(u['level']),reward,uid))
        u=user(uid)
    con.commit(); con.close()
def qprogress(uid,qid,amt=1):
    if qid not in QUESTS: return
    title,target,xp,rew=QUESTS[qid]; d=today_key(); con=db()
    r=con.execute('SELECT * FROM quests WHERE user_id=? AND quest_id=? AND day_key=?',(uid,qid,d)).fetchone()
    if not r:
        con.execute('INSERT INTO quests(user_id,quest_id,progress,done,day_key) VALUES(?,?,?,?,?)',(uid,qid,0,0,d)); r=con.execute('SELECT * FROM quests WHERE user_id=? AND quest_id=? AND day_key=?',(uid,qid,d)).fetchone()
    if not r['done']:
        p=min(target,r['progress']+amt); done=1 if p>=target else 0
        con.execute('UPDATE quests SET progress=?,done=? WHERE user_id=? AND quest_id=? AND day_key=?',(p,done,uid,qid,d))
        if done: con.execute('UPDATE users SET xp=xp+?,money=money+? WHERE user_id=?',(xp,rew,uid))
    con.commit(); con.close(); check_level(uid)
def country_buttons(prefix,back='menu'):
    rows=[]; row=[]
    for code,name,_,_ in COUNTRIES:
        row.append(button(name,f'{prefix}:{code}'))
        if len(row)==2: rows.append(row); row=[]
    if row: rows.append(row)
    rows.append([button('⬅️ برگشت',back)])
    return keyboard(rows)

def current_discount():
    con=db(); rows=con.execute('SELECT * FROM discounts WHERE expires_at>?',(now(),)).fetchall(); con.close()
    if not rows: return 0,''
    r=max(rows,key=lambda x:x['percent']); return r['percent'],r['code']
def price_for(u,it):
    p=it['price']; b=bonus(u)
    if it['category']=='soldiers': p=int(p*(100-b.get('soldier_discount',0))/100)
    if it['category']=='mines': pass
    disc,_=current_discount(); p=int(p*(100-disc)/100) if disc else p
    return max(1,p)

# Main Menus
def main_menu(chat_id):
    send(chat_id,'🌍 World Empire\nفرماندهی کشور، اقتصاد، جنگ، اتحاد، علم و سیاست خارجی.',keyboard([
        [button('📊 کشور من','profile'),button('🎖️ لول و کوئست','level_menu')],[button('🛒 فروشگاه','shop'),button('💰 درآمد روزانه','income')],[button('⚔️ جنگ','war'),button('🚚 ترابری','transport')],[button('🤝 اتحادها','alliances'),button('🛂 مرزها','borders')],[button('🚫 تحریم','sanctions'),button('🧠 علم و اختراع','science')],[button('🛰️ جاسوسی','spy'),button('🏦 وام','loans')],[button('🎁 کد هدیه','gift_enter'),button('👥 دعوت دوستان','invite')],[button('🏆 رنکینگ','ranking')]
    ]))
def start(chat_id,uid,username,text=''):
    ref=None
    if text.startswith('/start ref_'):
        try: ref=int(text.replace('/start ref_','').strip())
        except: ref=None
    create_user(uid,username,ref); u=user(uid)
    if u['country_code']: main_menu(chat_id); return
    con=db(); taken={r['country_code'] for r in con.execute('SELECT country_code FROM users WHERE country_code IS NOT NULL')}; con.close()
    rows=[]
    for code,name,bt,_ in COUNTRIES:
        rows.append([button(('🔒' if code in taken else '🔓')+f' {name} | {bt}', f'taken:{code}' if code in taken else f'country:{code}')])
    send(chat_id,'🌍 کشور خودت را انتخاب کن. هر کشور فقط یک رهبر دارد.',keyboard(rows))
def choose_country(chat_id,uid,code):
    c=next((x for x in COUNTRIES if x[0]==code),None)
    if not c: send(chat_id,'❌ کشور پیدا نشد.'); return
    con=db(); ex=con.execute('SELECT user_id FROM users WHERE country_code=?',(code,)).fetchone()
    if ex: con.close(); send(chat_id,'❌ این کشور قبلاً انتخاب شده.'); return
    con.execute('UPDATE users SET country_code=?,country_name=? WHERE user_id=?',(code,c[1],uid)); con.commit(); con.close()
    send(chat_id,f'✅ کشور شما ثبت شد:\n{c[1]}\n\nویژگی اختصاصی:\n{c[2]}'); main_menu(chat_id)

def profile(chat_id,uid):
    u=user(uid)
    if not u or not u['country_code']: start(chat_id,uid,''); return
    bt=next((c[2] for c in COUNTRIES if c[0]==u['country_code']),'ندارد')
    send(chat_id,f'''📊 پرونده رسمی کشور

🌍 کشور: {u['country_name']}
👑 رهبر: @{u['username'] or u['user_id']}
🎖️ لول: {u['level']}/{MAX_LEVEL}
⭐ XP: {u['xp']}/{req_xp(u['level'])}
💰 خزانه: {money(u['money'])}
🧠 علم: {u['science']}/{MAX_SCIENCE}
😊 رضایت: {u['satisfaction']}٪
🏦 بدهی: {money(u['debt'])}
⚔️ قدرت: {money(power(uid))}
🎁 دعوت‌ها: {u['invite_count']}

ویژگی اختصاصی: {bt}''',keyboard([[button('📦 دارایی‌ها','inventory'),button('🎖️ لول و کوئست','level_menu')],[button('⬅️ منو','menu')]]))
def level_menu(chat_id,uid):
    u=user(uid); unlock=[]
    for it in ALL.values():
        if u['level']<it['level']<=u['level']+5: unlock.append(f"🔓 لول {it['level']}: {it['emoji']} {it['name']}")
    send(chat_id,f"🎖️ مرکز پیشرفت کشور\n\nلول: {u['level']}/{MAX_LEVEL}\nXP: {u['xp']}/{req_xp(u['level'])}\n\nبازشدنی‌های نزدیک:\n"+("\n".join(unlock[:10]) if unlock else 'فعلاً موردی نیست.'),keyboard([[button('📜 کوئست‌ها','quests'),button('⬆️ لول‌آپ','try_levelup')],[button('⬅️ منو','menu')]]))
def quests(chat_id,uid):
    d=today_key(); con=db(); text='📜 مأموریت‌های امروز\n\n'
    for qid,(title,target,xp,rew) in QUESTS.items():
        r=con.execute('SELECT * FROM quests WHERE user_id=? AND quest_id=? AND day_key=?',(uid,qid,d)).fetchone(); p=r['progress'] if r else 0; done=r['done'] if r else 0
        text+=f"{'✅' if done else '⏳'} {title}\nپیشرفت: {p}/{target} | XP: {xp} | جایزه: 💰{rew}\n\n"
    con.close(); send(chat_id,text,keyboard([[button('⬅️ منو','menu')]]))
def try_level(chat_id,uid):
    before=user(uid)['level']; check_level(uid); after=user(uid)['level']
    send(chat_id,'✅ لول کشور بالا رفت.' if after>before else f"⏳ XP کافی نیست. XP: {user(uid)['xp']}/{req_xp(user(uid)['level'])}",keyboard([[button('⬅️ منو','menu')]]))

def inventory(chat_id,uid):
    con=db(); rows=con.execute('SELECT * FROM owned_items WHERE user_id=? AND qty>0',(uid,)).fetchall(); con.close()
    if not rows: send(chat_id,'📦 انبار کشور خالی است.',keyboard([[button('⬅️ منو','menu')]])); return
    text='📦 انبار کشور\n\n'; btns=[]
    for r in rows:
        it=ALL.get(r['item_id'])
        if it: text+=f"{it['emoji']} {it['name']} × {r['qty']} | +{r['upgrade']} | خراب: {r['damaged']}\n"; btns.append([button(f"🔧 ارتقای {it['name']}",f"upgrade:{it['id']}")])
    btns.append([button('⬅️ منو','menu')]); send(chat_id,text,keyboard(btns[:45]))

def shop(chat_id,uid):
    qprogress(uid,'shop',1)
    rows=[[button(cat['title'],f'cat:{cid}')] for cid,cat in ITEMS.items()]
    rows += [[button('🛒 سبد خرید','cart'),button('📋 بعداً می‌خرم','wishlist')],[button('⬅️ منو','menu')]]
    send(chat_id,'🛒 بازار جهانی\nدسته مورد نظر را انتخاب کن:',keyboard(rows))
def category(chat_id,uid,cid):
    u=user(uid); cat=ITEMS.get(cid); rows=[]
    if not cat: return
    for it in cat['items']:
        rows.append([button(('🔒' if u['level']<it['level'] else '🔓')+f" {it['emoji']} {it['name']} | 💰{money(price_for(u,it))}",f"item:{it['id']}")])
    rows.append([button('⬅️ فروشگاه','shop')]); send(chat_id,cat['title'],keyboard(rows))
def item_card(chat_id,uid,iid):
    u=user(uid); it=ALL.get(iid)
    if not it: return
    p=price_for(u,it); disc,dc=current_discount(); lock=u['level']<it['level']
    text=f"""{it['emoji']} {it['name']}

کد کالا: {it['code']}
وضعیت: {'🔒 قفل' if lock else '🔓 قابل خرید'}
لول مورد نیاز: {it['level']}
قیمت واحد: 💰{money(p)}
وزن: {it['weight']} تن | حجم: {it['volume']}
درجه: {it['rarity']}"""
    if disc: text+=f"\n🏷️ تخفیف فعال: {disc}٪ | {dc}"
    if it['attack'] or it['defense']: text+=f"\n⚔️ حمله: {it['attack']}\n🛡️ دفاع: {it['defense']}\n🚀 سرعت: {it['speed']}\n⛽ مصرف: {it['fuel']}"
    if it['capacity_weight']: text+=f"\n📦 ظرفیت وزن: {it['capacity_weight']} | ظرفیت حجم: {it['capacity_volume']}"
    if it['income'] or it['science_income'] or it['satisfaction']: text+=f"\n💵 درآمد: {it['income']}\n🧠 علم: {it['science_income']}\n😊 رضایت: {it['satisfaction']}"
    rows=[[button('🔒 خرید قفل است','locked')],[button('📋 بعداً می‌خرم',f'wish:{iid}')],[button('⬅️ فروشگاه','shop')]] if lock else [[button('➕ 1 عدد',f'qty:{iid}:1'),button('➕ 5 عدد',f'qty:{iid}:5')],[button('➕ 10 عدد',f'qty:{iid}:10'),button('➕ 50 عدد',f'qty:{iid}:50')],[button('🛒 افزودن به سبد',f'addcart:{iid}'),button('📋 بعداً می‌خرم',f'wish:{iid}')],[button('⬅️ فروشگاه','shop')]]
    send(chat_id,text,keyboard(rows))
def buy_qty(chat_id,uid,iid,qty):
    u=user(uid); it=ALL.get(iid)
    if not it: return
    if u['level']<it['level']: send(chat_id,'🔒 این کالا هنوز قفل است.'); return
    total=price_for(u,it)*qty
    if u['money']<total: send(chat_id,f'❌ موجودی کافی نیست. مبلغ لازم: {money(total)}'); return
    con=db(); con.execute('UPDATE users SET money=money-? WHERE user_id=?',(total,uid)); con.execute('INSERT INTO owned_items(user_id,item_id,qty) VALUES(?,?,?) ON CONFLICT(user_id,item_id) DO UPDATE SET qty=qty+excluded.qty',(uid,iid,qty)); con.commit(); con.close()
    qprogress(uid,'buy',qty); send(chat_id,f"✅ خرید موفق\n{it['emoji']} {it['name']} × {qty}\n💰 مبلغ: {money(total)}")
def addcart(chat_id,uid,iid):
    con=db(); con.execute('INSERT INTO cart(user_id,item_id,qty) VALUES(?,?,1) ON CONFLICT(user_id,item_id) DO UPDATE SET qty=qty+1',(uid,iid)); con.commit(); con.close(); send(chat_id,'🛒 به سبد اضافه شد.')
def cart(chat_id,uid):
    u=user(uid); con=db(); rows=con.execute('SELECT * FROM cart WHERE user_id=?',(uid,)).fetchall(); con.close()
    if not rows: send(chat_id,'🛒 سبد خالی است.',keyboard([[button('⬅️ منو','menu')]])); return
    text='🛒 سبد خرید\n\n'; total=0
    for r in rows:
        it=ALL.get(r['item_id']);
        if it: s=price_for(u,it)*r['qty']; total+=s; text+=f"{it['emoji']} {it['name']} × {r['qty']} = {money(s)}\n"
    text+=f"\nجمع کل: 💰{money(total)}"; send(chat_id,text,keyboard([[button('✅ خرید همه','buycart')],[button('🗑️ خالی کردن','clearcart')],[button('⬅️ منو','menu')]]))
def buycart(chat_id,uid):
    u=user(uid); con=db(); rows=con.execute('SELECT * FROM cart WHERE user_id=?',(uid,)).fetchall(); total=0; valid=[]
    for r in rows:
        it=ALL.get(r['item_id'])
        if it and u['level']>=it['level']: total+=price_for(u,it)*r['qty']; valid.append((it,r['qty']))
    if u['money']<total: con.close(); send(chat_id,f'❌ موجودی کافی نیست. جمع: {money(total)}'); return
    con.execute('UPDATE users SET money=money-? WHERE user_id=?',(total,uid))
    for it,qty in valid: con.execute('INSERT INTO owned_items(user_id,item_id,qty) VALUES(?,?,?) ON CONFLICT(user_id,item_id) DO UPDATE SET qty=qty+excluded.qty',(uid,it['id'],qty))
    con.execute('DELETE FROM cart WHERE user_id=?',(uid,)); con.commit(); con.close(); qprogress(uid,'buy',sum(q for _,q in valid)); send(chat_id,f'✅ کل سبد خریداری شد. مبلغ: {money(total)}')
def wish(chat_id,uid,iid):
    con=db(); con.execute('INSERT OR IGNORE INTO wishlist VALUES(?,?)',(uid,iid)); con.commit(); con.close(); send(chat_id,'📋 ثبت شد.')
def wishlist(chat_id,uid):
    con=db(); rows=con.execute('SELECT * FROM wishlist WHERE user_id=?',(uid,)).fetchall(); con.close(); text='📋 بعداً می‌خرم\n\n'
    for r in rows:
        it=ALL.get(r['item_id']); text += f"{it['emoji']} {it['name']} | کد {it['code']}\n" if it else ''
    send(chat_id,text if rows else '📋 فهرست خالی است.',keyboard([[button('⬅️ منو','menu')]]))

def income(chat_id,uid):
    u=user(uid); d=today_key()
    if u['last_income_day']==d: send(chat_id,'⏳ درآمد امروز دریافت شده. دریافت بعدی از ساعت 00:00.'); return
    con=db(); rows=con.execute('SELECT * FROM owned_items WHERE user_id=?',(uid,)).fetchall(); inc=BASE_DAILY_INCOME; sci=0; sat=0; b=bonus(u); text='💰 گزارش درآمد روزانه\n\n'
    for r in rows:
        it=ALL.get(r['item_id']);
        if not it: continue
        v=it['income']*r['qty']
        if it['category']=='mines': v=int(v*(100+b.get('mine',0))/100)
        if it['id']=='oil_well': v=int(v*(100+b.get('oil_income',0))/100)
        inc+=v; sci+=it['science_income']*r['qty']; sat+=it['satisfaction']*r['qty']
        if v: text+=f"{it['emoji']} {it['name']} × {r['qty']} = 💰{money(v)}\n"
    sci=int(sci*(100+b.get('science',0))/100); final=inc
    if u['loan_days_left']>0 and u['loan_daily']>0:
        final=max(0,inc-u['loan_daily']); text+=f"\n🏦 قسط وام امروز: {money(u['loan_daily'])}"
        con.execute('UPDATE users SET debt=max(0,debt-?),loan_days_left=max(0,loan_days_left-1) WHERE user_id=?',(u['loan_daily'],uid))
    con.execute('UPDATE users SET money=money+?,science=min(?,science+?),satisfaction=max(0,min(100,satisfaction+?)),last_income_day=? WHERE user_id=?',(final,MAX_SCIENCE,sci,sat,d,uid)); con.commit(); con.close(); qprogress(uid,'income',1); qprogress(uid,'science',sci)
    send(chat_id,text+f"\n🧠 رشد علم: {sci}\n😊 رضایت: {sat}\n✅ واریزی نهایی: {money(final)}")

# Other systems compact
def ranking(chat_id):
    con=db(); rows=con.execute('SELECT * FROM users WHERE country_code IS NOT NULL').fetchall(); con.close(); arr=sorted(rows,key=lambda r:power(r['user_id'])+r['money']//20,reverse=True); text='🏆 رنکینگ جهانی\n\n'
    for i,r in enumerate(arr[:20],1): text+=f"{i}. {r['country_name']} | قدرت {money(power(r['user_id']))} | لول {r['level']}\n"
    send(chat_id,text,keyboard([[button('⬅️ منو','menu')]]))
def loans(chat_id,uid):
    u=user(uid); cap=int((u['level']*2500+BASE_DAILY_INCOME*4)*(100+bonus(u).get('loan',0))/100)
    send(chat_id,f"🏦 بانک جهانی\n\nسقف وام: {money(cap)}\nبدهی: {money(u['debt'])}\nقسط روزانه: {money(u['loan_daily'])}\nروزهای باقی‌مانده: {u['loan_days_left']}",keyboard([[button('💵 25٪','loan:25'),button('💰 50٪','loan:50')],[button('🏦 100٪','loan:100'),button('❌ انصراف','menu')]]))
def take_loan(chat_id,uid,pct):
    u=user(uid)
    if u['debt']>0: send(chat_id,'❌ اول وام قبلی را تسویه کن.'); return
    cap=u['level']*2500+BASE_DAILY_INCOME*4; amt=int(cap*int(pct)/100); ret=int(amt*1.2); daily=ret//10
    con=db(); con.execute('UPDATE users SET money=money+?,debt=?,loan_daily=?,loan_days_left=10 WHERE user_id=?',(amt,ret,daily,uid)); con.commit(); con.close(); send(chat_id,f"✅ وام پرداخت شد\nدریافتی: {money(amt)}\nبرگشت به بانک: {money(ret)}\nقسط روزانه: {money(daily)}")
def war(chat_id,uid):
    u=user(uid); left=WAR_COOLDOWN-(now()-u['last_war'])
    if left>0: send(chat_id,f"⚔️ زمان باقی‌مانده تا حمله بعدی:\n{left//86400} روز، {(left%86400)//3600} ساعت، {(left%3600)//60} دقیقه"); return
    send(chat_id,'⚔️ کشور هدف را انتخاب کن:',country_buttons('attack','menu'))
def attack(chat_id,uid,code):
    u=user(uid); con=db(); t=con.execute('SELECT * FROM users WHERE country_code=?',(code,)).fetchone(); con.close()
    if not t: send(chat_id,'این کشور هنوز رهبر ندارد.'); return
    a=power(uid)+random.randint(-200,200); d=power(t['user_id'])+random.randint(-200,200); win=u if a>=d else t
    con=db(); con.execute('UPDATE users SET last_war=? WHERE user_id=?',(now(),uid)); con.commit(); con.close(); qprogress(uid,'war',1)
    msg=f"⚔️ گزارش عملیات\n\nکشور مهاجم:\n{u['country_name']}\n\nکشور مدافع:\n{t['country_name']}\n\nقدرت مهاجم: {money(a)}\nقدرت مدافع: {money(d)}\n\nپیروز:\n{win['country_name']}\n\nوضعیت تجهیزات: سالم/خراب/نابود شانسی محاسبه شد."
    send(chat_id,msg); publish('🚨 خبر جنگ\n\n'+msg)
def transport(chat_id,uid): send(chat_id,'🚚 مرکز ترابری\nمسیرها بر اساس نقشه ساده بررسی می‌شوند و برای عبور باید درخواست ارسال شود.',keyboard([[button('🧭 بررسی مسیر','route_sample')],[button('⬅️ منو','menu')]]))
def route_sample(chat_id,uid): send(chat_id,'کشور مقصد را انتخاب کن:',country_buttons('route_to','transport'))
def route_to(chat_id,uid,dest):
    u=user(uid); route=ROUTES.get((u['country_code'],dest),[u['country_code'],'...',dest]); send(chat_id,'🧭 مسیر پیشنهادی:\n\n'+' ➜ '.join(CNAME.get(x,x) for x in route)+'\n\nبرای کشورهای میانی درخواست عبور لازم است.',keyboard([[button('⬅️ منو','menu')]]))
def borders(chat_id,uid):
    u=user(uid); send(chat_id,f"🛂 مدیریت مرزها\nسیاست: {u['border_policy']}\nعوارض: {money(u['border_tax'])}",keyboard([[button('🟢 باز','border:open'),button('🔴 بسته','border:closed')],[button('🤝 متحدان','border:allies'),button('📨 با مجوز','border:permit')],[button('💰 عوارض ۱۰۰۰','tax:1000'),button('💰 عوارض ۵۰۰۰','tax:5000')],[button('🌊 راه دریایی کشور','sea_route')],[button('⬅️ منو','menu')]]))
def sanctions(chat_id,uid): send(chat_id,'🚫 تحریم اقتصادی',keyboard([[button('🌍 همه','sanction:ALL')],[button('🎯 کشور خاص','sanction_select')],[button('⬅️ منو','menu')]]))
def sanction(chat_id,uid,target):
    u=user(uid); name='همه کشورها' if target=='ALL' else CNAME.get(target,target); msg=f"🚫 خبر تحریم\n\nکشور اعمال‌کننده:\n{u['country_name']}\n\nکشور هدف:\n{name}\n\nاثر: کشور هدف بیشتر آسیب می‌بیند و کشور اجراکننده نیز کمی ضرر می‌کند."
    send(chat_id,msg); publish(msg)
def science(chat_id,uid):
    u=user(uid); send(chat_id,f"🧠 مرکز علم\nعلم: {u['science']}/{MAX_SCIENCE}\nهر ۵۰ علم = یک آپشن اختراع",keyboard([[button('🧪 اختراع نمونه','invent')],[button('⬅️ منو','menu')]]))
def invent(chat_id,uid):
    u=user(uid); slots=u['science']//50
    if slots<=0: send(chat_id,'❌ حداقل ۵۰ علم لازم داری.'); return
    ops=random.sample(UP_OPTS,min(slots,len(UP_OPTS))); name=f"اختراع ملی {random.randint(1000,9999)}"
    con=db(); con.execute('INSERT INTO inventions(user_id,name,category,options_json,created_at) VALUES(?,?,?,?,?)',(uid,name,'general',json.dumps(ops,ensure_ascii=False),now())); con.commit(); con.close(); send(chat_id,'🧪 اختراع ثبت شد\n'+name)
def spy(chat_id,uid):
    con=db(); sat=con.execute("SELECT qty FROM owned_items WHERE user_id=? AND item_id='spy_satellite'",(uid,)).fetchone(); con.close()
    if not sat or sat['qty']<=0: send(chat_id,'🛰️ برای جاسوسی باید ماهواره جاسوسی بخری.'); return
    send(chat_id,'کشور هدف جاسوسی:',country_buttons('spy_target','menu'))
def spy_target(chat_id,uid,code):
    con=db(); t=con.execute('SELECT * FROM users WHERE country_code=?',(code,)).fetchone(); con.close()
    if not t: send(chat_id,'این کشور بازیکن ندارد.'); return
    opts=random.sample(['money','science','level','satisfaction','debt','power'],3); text=f"🛰️ گزارش جاسوسی محدود\nهدف: {t['country_name']}\n\n"
    for op in opts:
        if op=='money': text+=f"💰 خزانه: {money(t['money'])}\n"
        if op=='science': text+=f"🧠 علم: {t['science']}\n"
        if op=='level': text+=f"🎖️ لول: {t['level']}\n"
        if op=='satisfaction': text+=f"😊 رضایت: {t['satisfaction']}٪\n"
        if op=='debt': text+=f"🏦 بدهی: {money(t['debt'])}\n"
        if op=='power': text+=f"⚔️ قدرت: {money(power(t['user_id']))}\n"
    send(chat_id,text)
def upgrade_menu(chat_id,uid,iid):
    it=ALL.get(iid); opts=random.sample(UP_OPTS,2); cost=int(it['price']*.55)
    send(chat_id,f"🔧 ارتقای {it['name']}\nیکی از دو گزینه را انتخاب کن.\nهزینه: {money(cost)}",keyboard([[button(opts[0][1],f"upchoose:{iid}:{opts[0][0]}:{opts[0][2]}:{cost}")],[button(opts[1][1],f"upchoose:{iid}:{opts[1][0]}:{opts[1][2]}:{cost}")],[button('⬅️ انصراف','inventory')]]))
def upchoose(chat_id,uid,iid,key,val,cost):
    u=user(uid)
    if u['money']<cost: send(chat_id,'❌ پول کافی نیست.'); return
    con=db(); r=con.execute('SELECT * FROM owned_items WHERE user_id=? AND item_id=?',(uid,iid)).fetchone()
    if not r: con.close(); send(chat_id,'این وسیله را نداری.'); return
    data=json.loads(r['upgrade_json'] or '{}'); data[key]=data.get(key,0)+int(val)
    con.execute('UPDATE users SET money=money-? WHERE user_id=?',(cost,uid)); con.execute('UPDATE owned_items SET upgrade=upgrade+1,upgrade_json=? WHERE user_id=? AND item_id=?',(json.dumps(data,ensure_ascii=False),uid,iid)); con.commit(); con.close(); qprogress(uid,'upgrade',1); send(chat_id,'✅ ارتقا ثبت شد.')
def alliances(chat_id,uid): send(chat_id,'🤝 مرکز اتحادها',keyboard([[button('➕ ساخت اتحاد','ally_create')],[button('📋 اتحاد من','ally_my'),button('🔍 لیست اتحادها','ally_list')],[button('⬅️ منو','menu')]]))
def ally_create(chat_id,uid): send(chat_id,'نام پیشنهادی اتحاد را انتخاب کن. ظرفیت: ۱۰ کشور',keyboard([[button(n,f'ally_name:{n}')] for n in ALLY_NAMES]+[[button('⬅️','alliances')]]))
def ally_name(chat_id,uid,name):
    con=db()
    try:
        cur=con.execute('INSERT INTO alliances(name,owner_user_id,max_members,created_at) VALUES(?,?,10,?)',(name,uid,now())); aid=cur.lastrowid; con.execute('UPDATE users SET alliance_id=? WHERE user_id=?',(aid,uid)); con.commit(); send(chat_id,f'✅ اتحاد ساخته شد: {name}')
    except sqlite3.IntegrityError: send(chat_id,'❌ این نام قبلاً استفاده شده.')
    con.close()
def ally_my(chat_id,uid):
    u=user(uid)
    if not u['alliance_id']: send(chat_id,'عضو اتحاد نیستی.'); return
    con=db(); al=con.execute('SELECT * FROM alliances WHERE id=?',(u['alliance_id'],)).fetchone(); mem=con.execute('SELECT country_name FROM users WHERE alliance_id=?',(u['alliance_id'],)).fetchall(); con.close(); send(chat_id,f"🤝 {al['name']}\nاعضا: {len(mem)}/{al['max_members']}\n"+'\n'.join('- '+m['country_name'] for m in mem))
def ally_list(chat_id):
    con=db(); rows=con.execute('SELECT * FROM alliances ORDER BY id DESC LIMIT 20').fetchall(); con.close(); send(chat_id,'📋 اتحادها\n\n'+'\n'.join(f"#{r['id']} {r['name']} | ظرفیت {r['max_members']}" for r in rows),keyboard([[button('⬅️','alliances')]]))

def gift_enter(chat_id): send(chat_id,'🎁 کد هدیه را به صورت پیام معمولی ارسال کن.',keyboard([[button('⬅️ منو','menu')]]))
def claim_gift(chat_id,uid,code):
    con=db(); g=con.execute('SELECT * FROM gift_codes WHERE code=?',(code,)).fetchone()
    if not g: con.close(); return False
    if con.execute('SELECT * FROM gift_claims WHERE code=? AND user_id=?',(code,uid)).fetchone(): con.close(); send(chat_id,'❌ قبلاً دریافت کرده‌ای.'); return True
    if g['used_count']>=g['max_uses']: con.close(); send(chat_id,'❌ ظرفیت تمام شده.'); return True
    if g['money']: con.execute('UPDATE users SET money=money+? WHERE user_id=?',(g['money'],uid))
    if g['xp']: con.execute('UPDATE users SET xp=xp+? WHERE user_id=?',(g['xp'],uid))
    if g['item_id']: con.execute('INSERT INTO owned_items(user_id,item_id,qty) VALUES(?,?,?) ON CONFLICT(user_id,item_id) DO UPDATE SET qty=qty+excluded.qty',(uid,g['item_id'],g['qty']))
    con.execute('UPDATE gift_codes SET used_count=used_count+1 WHERE code=?',(code,)); con.execute('INSERT INTO gift_claims VALUES(?,?)',(code,uid)); con.commit(); con.close(); send(chat_id,'✅ کد هدیه دریافت شد.'); return True

def owner_panel(chat_id,username):
    if not is_owner(username): return
    send(chat_id,'👑 پنل محرمانه مالک',keyboard([[button('🔐 عضویت اجباری','own_force')],[button('🎁 ساخت کد هدیه نمونه','own_gift')],[button('🏷️ ساخت تخفیف نمونه','own_discount')],[button('📦 کد ۵ رقمی اجناس','own_codes')],[button('📊 آمار بازی','own_stats')],[button('🚚 اهدای وسیله نمونه','own_give')],[button('📨 فوروارد همگانی','own_forward')],[button('🔁 ریست سیزن','own_season')],[button('⬅️ منو','menu')]]))
def owner_action(chat_id,uid,data):
    if data=='own_force':
        v='0' if setting('force_join','0')=='1' else '1'; set_setting('force_join',v); send(chat_id,'✅ عضویت اجباری '+('روشن' if v=='1' else 'خاموش')+' شد.')
    elif data=='own_gift':
        code='GIFT'+str(random.randint(1000,9999)); it=random.choice(list(ALL.values())); con=db(); con.execute('INSERT OR REPLACE INTO gift_codes(code,item_id,qty,max_uses,money,xp,created_at) VALUES(?,?,?,?,?,?,?)',(code,it['id'],1,20,5000,300,now())); con.commit(); con.close(); send(chat_id,f"🎁 کد هدیه ساخته شد\nکد: {code}\nآیتم: {it['name']} ×1\nپول: ۵۰۰۰\nXP: ۳۰۰\nتعداد: ۲۰ نفر")
    elif data=='own_discount':
        code='DISC'+str(random.randint(1000,9999)); con=db(); con.execute('INSERT OR REPLACE INTO discounts VALUES(?,?,?)',(code,25,now()+24*3600)); con.commit(); con.close(); send(chat_id,f'🏷️ تخفیف ساخته شد\nکد: {code}\nدرصد: ۲۵٪\nمدت: ۲۴ ساعت')
    elif data=='own_codes': send(chat_id,'📦 کد اجناس\n\n'+'\n'.join(f"{i['code']} | {i['emoji']} {i['name']}" for i in list(ALL.values())[:100]))
    elif data=='own_stats':
        con=db(); u=con.execute('SELECT COUNT(*) c FROM users').fetchone()['c']; cc=con.execute('SELECT COUNT(*) c FROM users WHERE country_code IS NOT NULL').fetchone()['c']; con.close(); send(chat_id,f'📊 آمار\nکاربران: {u}\nکشورها: {cc}')
    else: send(chat_id,'این گزینه در نسخه بعد کامل‌تر می‌شود.')
def invite(chat_id,uid): send(chat_id,f"👥 دعوت دوستان\nبا هر ۳ دعوت موفق جایزه می‌گیری.\nلینک نمونه:\nhttps://ble.ir/YourBotUsername?start=ref_{uid}",keyboard([[button('⬅️ منو','menu')]]))

# Router
def handle_callback(cb):
    data=cb['data']; chat_id=cb['message']['chat']['id']; uid=cb['from']['id']; username=cb['from'].get('username',''); answer_callback(cb['id'])
    if data.startswith('own_'):
        if is_owner(username): owner_action(chat_id,uid,data)
        return
    if data=='menu': main_menu(chat_id)
    elif data=='profile': profile(chat_id,uid)
    elif data=='level_menu': level_menu(chat_id,uid)
    elif data=='quests': quests(chat_id,uid)
    elif data=='try_levelup': try_level(chat_id,uid)
    elif data=='shop': shop(chat_id,uid)
    elif data.startswith('cat:'): category(chat_id,uid,data.split(':',1)[1])
    elif data.startswith('item:'): item_card(chat_id,uid,data.split(':',1)[1])
    elif data.startswith('qty:'):
        _,iid,qty=data.split(':'); buy_qty(chat_id,uid,iid,int(qty))
    elif data.startswith('addcart:'): addcart(chat_id,uid,data.split(':',1)[1])
    elif data.startswith('wish:'): wish(chat_id,uid,data.split(':',1)[1])
    elif data=='cart': cart(chat_id,uid)
    elif data=='buycart': buycart(chat_id,uid)
    elif data=='clearcart':
        con=db(); con.execute('DELETE FROM cart WHERE user_id=?',(uid,)); con.commit(); con.close(); send(chat_id,'🗑️ سبد خالی شد.')
    elif data=='wishlist': wishlist(chat_id,uid)
    elif data=='inventory': inventory(chat_id,uid)
    elif data.startswith('upgrade:'): upgrade_menu(chat_id,uid,data.split(':',1)[1])
    elif data.startswith('upchoose:'):
        _,iid,k,v,c=data.split(':'); upchoose(chat_id,uid,iid,k,int(v),int(c))
    elif data=='income': income(chat_id,uid)
    elif data=='ranking': ranking(chat_id)
    elif data=='loans': loans(chat_id,uid)
    elif data.startswith('loan:'): take_loan(chat_id,uid,data.split(':',1)[1])
    elif data=='war': war(chat_id,uid)
    elif data.startswith('attack:'): attack(chat_id,uid,data.split(':',1)[1])
    elif data=='transport': transport(chat_id,uid)
    elif data=='route_sample': route_sample(chat_id,uid)
    elif data.startswith('route_to:'): route_to(chat_id,uid,data.split(':',1)[1])
    elif data=='borders': borders(chat_id,uid)
    elif data.startswith('border:'):
        con=db(); con.execute('UPDATE users SET border_policy=? WHERE user_id=?',(data.split(':',1)[1],uid)); con.commit(); con.close(); send(chat_id,'✅ سیاست مرزی ثبت شد.')
    elif data.startswith('tax:'):
        con=db(); con.execute('UPDATE users SET border_tax=? WHERE user_id=?',(int(data.split(':',1)[1]),uid)); con.commit(); con.close(); send(chat_id,'✅ عوارض ثبت شد.')
    elif data=='sea_route': send(chat_id,'🌊 راه دریایی کشور',keyboard([[button('🌍 همه','sea_close:ALL')],[button('🎯 کشور خاص','sea_select')],[button('⬅️','borders')]]))
    elif data.startswith('sea_close:'):
        u=user(uid); target=data.split(':',1)[1]; msg=f"🌊 خبر راه دریایی\n\nکشور اجراکننده:\n{u['country_name']}\n\nهدف:\n{('همه کشورها' if target=='ALL' else CNAME.get(target,target))}\n\nوضعیت:\n🔴 محدود شد"; send(chat_id,msg); publish(msg)
    elif data=='sea_select': send(chat_id,'کشور هدف:',country_buttons('sea_close','borders'))
    elif data=='sanctions': sanctions(chat_id,uid)
    elif data.startswith('sanction:'): sanction(chat_id,uid,data.split(':',1)[1])
    elif data=='sanction_select': send(chat_id,'کشور هدف:',country_buttons('sanction','sanctions'))
    elif data=='science': science(chat_id,uid)
    elif data=='invent': invent(chat_id,uid)
    elif data=='spy': spy(chat_id,uid)
    elif data.startswith('spy_target:'): spy_target(chat_id,uid,data.split(':',1)[1])
    elif data=='alliances': alliances(chat_id,uid)
    elif data=='ally_create': ally_create(chat_id,uid)
    elif data.startswith('ally_name:'): ally_name(chat_id,uid,data.split(':',1)[1])
    elif data=='ally_my': ally_my(chat_id,uid)
    elif data=='ally_list': ally_list(chat_id)
    elif data=='gift_enter': gift_enter(chat_id)
    elif data=='invite': invite(chat_id,uid)
    elif data.startswith('country:'): choose_country(chat_id,uid,data.split(':',1)[1])
    elif data.startswith('taken:'): send(chat_id,'❌ این کشور قبلاً انتخاب شده.')
    else: send(chat_id,'این گزینه هنوز کامل نشده.',keyboard([[button('⬅️ منو','menu')]]))

def handle_message(m):
    chat_id=m['chat']['id']; uid=m['from']['id']; username=m['from'].get('username',''); text=m.get('text','').strip(); create_user(uid,username)
    if text==OWNER_ENTRY_TEXT:
        if is_owner(username): owner_panel(chat_id,username)
        return
    if claim_gift(chat_id,uid,text): return
    if text.startswith('/start'): start(chat_id,uid,username,text)
    else: main_menu(chat_id)

def run():
    if TOKEN=='توکن_ربات_بله_اینجا': print('ERROR: TOKEN را وارد کن.'); return
    init_db(); offset=0; print('درحال روشن شدن فایل World Empire...')
    while True:
        try:
            res=api('getUpdates',{'offset':offset,'timeout':30})
            for up in res.get('result',[]):
                offset=up['update_id']+1
                if 'message' in up: handle_message(up['message'])
                if 'callback_query' in up: handle_callback(up['callback_query'])
        except KeyboardInterrupt: print('ربات خاموش شد.'); break
        except Exception as e: print('ERROR:',e); time.sleep(3)

if __name__=='__main__': run()
