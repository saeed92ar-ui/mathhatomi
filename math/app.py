import json
import os
from datetime import datetime
from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder='.', static_url_path='')
DATA_FILE = 'leaderboard.json'

def load_leaderboard():
    if not os.path.exists(DATA_FILE):
        initial_data = [
            {"name": "سعید اعرابیان", "grade": "هشتم", "xp": 450, "date": "1405/09/25"},
            {"name": "تیم انرژی اتمی بندرعباس", "grade": "نهم", "xp": 380, "date": "1405/09/25"}
        ]
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(initial_data, f, ensure_ascii=False, indent=2)
        return initial_data
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_leaderboard(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

QUESTIONS = [
    {
        "id": 1, "level": "هفتم", "topic": "جبر و معادله",
        "q": "اگر مجموع سه عدد فرد متوالی 81 باشد، عدد میانی کدام است؟",
        "options": ["25", "27", "29", "31"], "ans": 1,
        "explain": "میانگین سه عدد متوالی همیشه برابر عدد میانی است: 81 ÷ 3 = 27"
    },
    {
        "id": 2, "level": "هشتم", "topic": "فیثاغورس",
        "q": "در یک مثلث قائم‌الزاویه، اگر اضلاع قائمه 5 و 12 باشند، ارتفاع وارد بر وتر تقریباً چند است؟",
        "options": ["4.6", "5.2", "6.0", "4.2"], "ans": 0,
        "explain": "وتر برابر 13 است. با فرمول مساحت: (5 × 12) ÷ 13 ≈ 4.61"
    },
    {
        "id": 3, "level": "نهم", "topic": "مجموعه‌ها و احتمال",
        "q": "اگر A زیرمجموعه B باشد، حاصل (A ∩ B) ∪ (B - A) کدام است؟",
        "options": ["A", "B", "تهی", "B - A"], "ans": 1,
        "explain": "چون A داخل B است، اشتراکشان A می‌شود و اجتماع A با B - A کل مجموعه B را می‌سازد."
    },
    {
        "id": 4, "level": "تیزهوشان", "topic": "نظریه اعداد",
        "q": "باقی‌مانده تقسیم عدد 2 به توان 100 بر 3 کدام است؟",
        "options": ["0", "1", "2", "3"], "ans": 1,
        "explain": "توان‌های زوج 2 بر 3 باقی‌مانده 1 دارند، چون 2 هم‌نهشت با (1-) به پیمانه 3 است و توان زوج آن 1 می‌شود."
    },
    {
        "id": 5, "level": "تیزهوشان", "topic": "شمارش و ترکیبیات",
        "q": "در یک مهمانی 10 نفر حضور دارند و هر نفر با بقیه دقیقاً یک بار دست می‌دهد. چند دست‌دادن انجام می‌شود؟",
        "options": ["90", "45", "50", "100"], "ans": 1,
        "explain": "فرمول ترکیب 2 از 10 است: (10 × 9) ÷ 2 = 45"
    },
    {
        "id": 6, "level": "تیزهوشان", "topic": "هندسه پیشرفته",
        "q": "مجموع زوایای داخلی یک 12-ضلعی منتظم چند درجه است؟",
        "options": ["1440", "1620", "1800", "1980"], "ans": 2,
        "explain": "با فرمول (n - 2) × 180 داریم: 10 × 180 = 1800 درجه."
    },
    {
        "id": 7, "level": "هشتم", "topic": "آمار و احتمال",
        "q": "دو تاس با هم پرتاب می‌شوند. احتمال اینکه مجموع دو عدد ظاهر شده 7 باشد چقدر است؟",
        "options": ["1/6", "1/12", "5/36", "7/36"], "ans": 0,
        "explain": "6 حالت مطلوب وجود دارد: (1,6),(2,5),(3,4),(4,3),(5,2),(6,1) از 36 حالت کل یعنی 1/6."
    },
    {
        "id": 8, "level": "نهم", "topic": "معادلات و اتحاد",
        "q": "اگر x + 1/x = 4 باشد، مقدار x² + 1/x² چند است؟",
        "options": ["16", "14", "18", "12"], "ans": 1,
        "explain": "طرفین را به توان 2 می‌رسانیم: x² + 2 + 1/x² = 16 پس حاصل 14 است."
    }
]

@app.route('/')
def serve_index():
    return send_from_directory('.', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('.', filename)

@app.route('/api/questions', methods=['GET'])
def get_questions():
    level = request.args.get('level')
    if level and level != 'همه':
        filtered = [q for q in QUESTIONS if q['level'] == level]
        return jsonify(filtered)
    return jsonify(QUESTIONS)

@app.route('/api/leaderboard', methods=['GET'])
def get_leaderboard():
    board = load_leaderboard()
    board.sort(key=lambda x: x.get('xp', 0), reverse=True)
    return jsonify(board[:20])

@app.route('/api/score', methods=['POST'])
def add_score():
    payload = request.get_json(silent=True) or {}
    name = str(payload.get('name', '')).strip()[:30]
    grade = str(payload.get('grade', 'هشتم')).strip()
    try:
        xp = int(payload.get('xp', 0))
    except (ValueError, TypeError):
        xp = 0

    if not name or xp <= 0:
        return jsonify({"error": "نام و امتیاز معتبر وارد کنید"}), 400

    board = load_leaderboard()
    updated = False
    for entry in board:
        if entry['name'] == name:
            if xp > entry['xp']:
                entry['xp'] = xp
                entry['grade'] = grade
                entry['date'] = datetime.now().strftime('%Y/%m/%d')
            updated = True
            break

    if not updated:
        board.append({
            "name": name,
            "grade": grade,
            "xp": xp,
            "date": datetime.now().strftime('%Y/%m/%d')
        })

    board.sort(key=lambda x: x.get('xp', 0), reverse=True)
    save_leaderboard(board)
    return jsonify({"status": "ok", "leaderboard": board[:20]})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)