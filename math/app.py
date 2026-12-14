from flask import Flask, render_template, request, jsonify
import math
import re

app = Flask(__name__)

def prime_factors_str(n):
    if n <= 1:
        return str(n)
    factors = {}
    d = 2
    temp = n
    while d * d <= temp:
        while temp % d == 0:
            factors[d] = factors.get(d, 0) + 1
            temp //= d
        d += 1
    if temp > 1:
        factors[temp] = factors.get(temp, 0) + 1
    parts = [f"{k}^{v}" if v > 1 else f"{k}" for k, v in factors.items()]
    return " × ".join(parts)

def simplify_algebra_pure(raw_expr):
    """موتور ساده‌سازی و جمع جملات متشابه جبری پایه هشتم با پایتون خالص"""
    s = raw_expr.replace(' ', '').replace('−', '-').replace('×', '*').replace('^', '**')
    if not s:
        return None, "عبارت خالی است"

    def expand_parens(text):
        pattern = re.compile(r'([+-]?\d*\.?\d*)\*?\(([^()]+)\)')
        while pattern.search(text):
            def repl(m):
                coef_str = m.group(1)
                inner = m.group(2)
                if coef_str in ('', '+'):
                    mult = 1.0
                elif coef_str == '-':
                    mult = -1.0
                else:
                    mult = float(coef_str)
                
                inner_terms = re.findall(r'[+-]?[^+-]+', inner)
                expanded_parts = []
                for it in inner_terms:
                    tm = re.match(r'^([+-]?\d*\.?\d*)\*?([a-zA-Z\*\*\d]*)$', it)
                    if not tm:
                        raise ValueError("فرمت پرانتز نامعتبر است")
                    c_s, var_s = tm.group(1), tm.group(2)
                    if c_s in ('', '+'):
                        c_val = 1.0
                    elif c_s == '-':
                        c_val = -1.0
                    else:
                        c_val = float(c_s)
                    new_c = mult * c_val
                    if new_c == 0:
                        continue
                    sign = '+' if new_c > 0 else ''
                    c_fmt = str(int(new_c)) if new_c.is_integer() else str(round(new_c, 4))
                    if var_s:
                        if c_fmt == '1': c_fmt = ''
                        elif c_fmt == '-1': c_fmt = '-'
                        expanded_parts.append(f"{sign}{c_fmt}*{var_s}" if c_fmt not in ('', '-') else f"{sign}{c_fmt}{var_s}")
                    else:
                        expanded_parts.append(f"{sign}{c_fmt}")
                return ''.join(expanded_parts) if expanded_parts else '+0'
            text = pattern.sub(repl, text)
        return text

    expanded = expand_parens(s)
    terms = re.findall(r'[+-]?[^+-]+', expanded)
    like_terms = {}

    for t in terms:
        m = re.match(r'^([+-]?\d*\.?\d*)\*?([a-zA-Z][a-zA-Z0-9\*]*)?$', t)
        if not m or (m.group(1) in ('', '+', '-') and not m.group(2)):
            raise ValueError("عبارت نامعتبر")
        c_str, var_part = m.group(1), (m.group(2) or '')
        if c_str in ('', '+'):
            coef = 1.0
        elif c_str == '-':
            coef = -1.0
        else:
            coef = float(c_str)

        if var_part:
            factors = sorted(var_part.split('*'))
            norm_var = '*'.join(factors)
        else:
            norm_var = ''

        like_terms[norm_var] = like_terms.get(norm_var, 0.0) + coef

    sorted_vars = sorted([k for k in like_terms.keys() if k != ''])
    if '' in like_terms:
        sorted_vars.append('')

    result_parts = []
    for var in sorted_vars:
        val = like_terms[var]
        if abs(val) < 1e-9:
            continue
        val_fmt = str(int(val)) if val.is_integer() else str(round(val, 4))
        disp_var = var.replace('**', '^').replace('*', '')
        if var == '':
            part = val_fmt
        else:
            if val_fmt == '1':
                part = disp_var
            elif val_fmt == '-1':
                part = f"-{disp_var}"
            else:
                part = f"{val_fmt}{disp_var}"

        if not result_parts:
            result_parts.append(part)
        else:
            if part.startswith('-'):
                result_parts.append(f" - {part[1:]}")
            else:
                result_parts.append(f" + {part}")

    final_str = ''.join(result_parts) if result_parts else "0"
    return final_str, None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/api/calc', methods=['POST'])
def calc():
    data = request.json
    t = data.get('type')

    try:
        if t == 'geometry':
            s = data['shape']
            p = data['params']
            pi = 3.14159

            if s == 'square':
                a = p['a']
                if a <= 0: return jsonify({'result': '⚠️ طول ضلع باید بزرگ‌تر از صفر باشد.'})
                return jsonify({
                    'result': f"🔹 فرمول مساحت: ضلع × ضلع = {a} × {a}\n✅ مساحت مربع: <span class='badge'>{round(a*a, 3)}</span>\n🔹 فرمول محیط: ۴ × ضلع\n✅ محیط مربع: <span class='badge'>{round(4*a, 3)}</span>",
                    'draw': {'kind': 'square', 'params': {'a': a}, 'caption': f'رسم مربع به ضلع {a}'}
                })
            elif s == 'rectangle':
                l, w = p['l'], p['w']
                if l <= 0 or w <= 0: return jsonify({'result': '⚠️ طول و عرض باید بزرگ‌تر از صفر باشند.'})
                return jsonify({
                    'result': f"🔹 فرمول مساحت: طول × عرض = {l} × {w}\n✅ مساحت مستطیل: <span class='badge'>{round(l*w, 3)}</span>\n🔹 فرمول محیط: (طول + عرض) × ۲\n✅ محیط مستطیل: <span class='badge'>{round(2*(l+w), 3)}</span>",
                    'draw': {'kind': 'rectangle', 'params': {'l': l, 'w': w}, 'caption': f'رسم مستطیل ({l} × {w})'}
                })
            elif s == 'triangle':
                b, h, s1, s2 = p['b'], p['h'], p['s1'], p['s2']
                if b <= 0 or h <= 0: return jsonify({'result': '⚠️ قاعده و ارتفاع باید مثبت باشند.'})
                area = 0.5 * b * h
                perim = b + s1 + s2 if (s1 > 0 and s2 > 0) else "وارد نشده (اضلاع را وارد کنید)"
                return jsonify({
                    'result': f"🔹 فرمول مساحت: (قاعده × ارتفاع) ÷ ۲\n✅ مساحت مثلث: <span class='badge'>{round(area, 3)}</span>\n✅ محیط مثلث: <span class='badge'>{perim}</span>",
                    'draw': {'kind': 'triangle', 'params': {'b': b, 'h': h}, 'caption': f'مثلث با قاعده {b} و ارتفاع {h}'}
                })
            elif s == 'circle':
                r = p['r']
                if r <= 0: return jsonify({'result': '⚠️ شعاع دایره باید مثبت باشد.'})
                return jsonify({
                    'result': f"🔹 فرمول مساحت: π × r² (با π ≈ 3.14)\n✅ مساحت دایره: <span class='badge'>{round(pi*r*r, 3)}</span> (یا {round(r*r, 3)}π)\n🔹 فرمول محیط: ۲ × π × r\n✅ محیط دایره: <span class='badge'>{round(2*pi*r, 3)}</span> (یا {round(2*r, 3)}π)",
                    'draw': {'kind': 'circle', 'params': {'r': r}, 'caption': f'رسم دایره به شعاع {r}'}
                })
            elif s == 'trapezoid':
                b1, b2, h, s1, s2 = p['b1'], p['b2'], p['h'], p['s1'], p['s2']
                if b1 <= 0 or b2 <= 0 or h <= 0: return jsonify({'result': '⚠️ قاعده‌ها و ارتفاع باید مثبت باشند.'})
                area = ((b1 + b2) * h) / 2
                perim = b1 + b2 + s1 + s2 if (s1 > 0 and s2 > 0) else "ساق‌ها وارد نشده‌اند"
                return jsonify({
                    'result': f"🔹 فرمول مساحت: [(قاعده کوچک + قاعده بزرگ) × ارتفاع] ÷ ۲\n✅ مساحت ذوزنقه: <span class='badge'>{round(area, 3)}</span>\n✅ محیط ذوزنقه: <span class='badge'>{perim}</span>",
                    'draw': {'kind': 'trapezoid', 'params': {'b1': b1, 'b2': b2, 'h': h}, 'caption': 'رسم شماتیک ذوزنقه'}
                })
            elif s == 'rhombus':
                d1, d2, a = p['d1'], p['d2'], p['a']
                if d1 <= 0 or d2 <= 0: return jsonify({'result': '⚠️ اندازه قطرها باید مثبت باشد.'})
                return jsonify({
                    'result': f"🔹 فرمول مساحت: (قطر بزرگ × قطر کوچک) ÷ ۲\n✅ مساحت لوزی: <span class='badge'>{round((d1*d2)/2, 3)}</span>\n✅ محیط لوزی (۴ × ضلع): <span class='badge'>{round(4*a, 3)}</span>",
                    'draw': {'kind': 'rhombus', 'params': {'d1': d1, 'd2': d2}, 'caption': 'رسم لوزی و قطرهای عمود بر هم'}
                })
            elif s == 'cube':
                a = p['a']
                if a <= 0: return jsonify({'result': '⚠️ طول یال مکعب باید مثبت باشد.'})
                return jsonify({
                    'result': f"🔹 فرمول حجم: یال × یال × یال (a³)\n✅ حجم مکعب: <span class='badge'>{round(a**3, 3)}</span>\n🔹 مساحت کل (۶ × a²): <span class='badge'>{round(6*(a**2), 3)}</span>",
                    'draw': {'kind': 'cube', 'params': {'a': a}, 'caption': f'نمای سه‌بعدی مکعب به یال {a}'}
                })
            elif s == 'cuboid':
                l, w, h = p['l'], p['w'], p['h']
                if l <= 0 or w <= 0 or h <= 0: return jsonify({'result': '⚠️ ابعاد مکعب مستطیل باید مثبت باشند.'})
                vol = l * w * h
                area = 2 * (l*w + l*h + w*h)
                return jsonify({
                    'result': f"🔹 فرمول حجم: طول × عرض × ارتفاع\n✅ حجم مکعب مستطیل: <span class='badge'>{round(vol, 3)}</span>\n🔹 مساحت کل: <span class='badge'>{round(area, 3)}</span>",
                    'draw': {'kind': 'cuboid', 'params': {'l': l, 'w': w, 'h': h}, 'caption': 'نمای سه‌بعدی مکعب مستطیل'}
                })
            elif s == 'cylinder':
                r, h = p['r'], p['h']
                if r <= 0 or h <= 0: return jsonify({'result': '⚠️ شعاع و ارتفاع باید مثبت باشند.'})
                vol = pi * (r**2) * h
                lat = 2 * pi * r * h
                tot = lat + 2 * pi * (r**2)
                return jsonify({
                    'result': f"🔹 فرمول حجم: مساحت قاعده × ارتفاع (πr²h)\n✅ حجم استوانه: <span class='badge'>{round(vol, 3)}</span> (یا {round((r**2)*h, 3)}π)\n🔹 مساحت جانبی: <span class='badge'>{round(lat, 3)}</span>\n🔹 مساحت کل: <span class='badge'>{round(tot, 3)}</span>",
                    'draw': {'kind': 'cylinder', 'params': {'r': r, 'h': h}, 'caption': 'نمای سه‌بعدی استوانه'}
                })
            elif s == 'sphere':
                r = p['r']
                if r <= 0: return jsonify({'result': '⚠️ شعاع کره باید مثبت باشد.'})
                vol = (4/3) * pi * (r**3)
                area = 4 * pi * (r**2)
                return jsonify({
                    'result': f"🔹 فرمول حجم: ⁴⁄₃ × π × r³\n✅ حجم کره: <span class='badge'>{round(vol, 3)}</span>\n🔹 مساحت رویه کره (4πr²): <span class='badge'>{round(area, 3)}</span>",
                    'draw': {'kind': 'sphere', 'params': {'r': r}, 'caption': f'نمای کره به شعاع {r}'}
                })

        elif t == 'algebra':
            raw = data.get('expr', '').strip()
            if not raw:
                return jsonify({'result': '⚠️ لطفاً یک عبارت جبری وارد کنید.'})
            simplified, err = simplify_algebra_pure(raw)
            if err:
                return jsonify({'result': f'⚠️ {err}'})
            res_text = f"🔹 عبارت ورودی: <span dir='ltr'>{raw}</span>\n"
            res_text += f"✅ شکل ساده و مرتب‌شده (پس از جمع جملات متشابه): <span class='badge' dir='ltr'>{simplified}</span>"
            return jsonify({'result': res_text})

        elif t == 'gcd_lcm':
            n1, n2 = data.get('n1'), data.get('n2')
            if not n1 or not n2 or n1 <= 0 or n2 <= 0:
                return jsonify({'result': '⚠️ لطفاً دو عدد طبیعی بزرگ‌تر از صفر وارد کنید.'})
            g = math.gcd(n1, n2)
            l = (n1 * n2) // g
            f1 = prime_factors_str(n1)
            f2 = prime_factors_str(n2)
            res_text = f"🔸 تجزیه {n1} به عوامل اول: <span dir='ltr'>{f1}</span>\n"
            res_text += f"🔸 تجزیه {n2} به عوامل اول: <span dir='ltr'>{f2}</span>\n\n"
            res_text += f"✅ ب.م.م (بزرگ‌ترین مقسوم‌علیه مشترک): <span class='badge'>{g}</span>\n"
            res_text += f"✅ ک.م.م (کوچک‌ترین مضرب مشترک): <span class='badge'>{l}</span>"
            return jsonify({'result': res_text})

        elif t == 'pythagoras':
            mode = data.get('mode')
            v1, v2 = data.get('v1'), data.get('v2')
            if not v1 or not v2 or v1 <= 0 or v2 <= 0:
                return jsonify({'result': '⚠️ لطفاً مقادیر مثبت وارد کنید.'})
            if mode == 'hypotenuse':
                c_sq = v1**2 + v2**2
                c = round(math.sqrt(c_sq), 3)
                return jsonify({
                    'result': f"📐 فرمول: c² = a² + b²\n🔹 محاسبه: c² = {v1}² + {v2}² = {round(v1**2, 3)} + {round(v2**2, 3)} = {round(c_sq, 3)}\n✅ اندازه وتر (c): <span class='badge'>{c}</span> (یا √{round(c_sq, 3)})",
                    'draw': {'kind': 'pythagoras', 'params': {'a': v1, 'b': v2, 'c': c}, 'caption': 'مثلث قائم‌الزاویه (قضیه فیثاغورس)'}
                })
            else:
                if v1 <= v2:
                    return jsonify({'result': '❌ خطا: در مثلث قائم‌الزاویه، وتر باید بزرگ‌تر از ضلع قائمه باشد!'})
                b_sq = v1**2 - v2**2
                b = round(math.sqrt(b_sq), 3)
                return jsonify({
                    'result': f"📐 فرمول: b² = c² - a²\n🔹 محاسبه: b² = {v1}² - {v2}² = {round(v1**2, 3)} - {round(v2**2, 3)} = {round(b_sq, 3)}\n✅ اندازه ضلع مجهول (b): <span class='badge'>{b}</span> (یا √{round(b_sq, 3)})",
                    'draw': {'kind': 'pythagoras', 'params': {'a': v2, 'b': b, 'c': v1}, 'caption': 'مثلث قائم‌الزاویه (قضیه فیثاغورس)'}
                })

        elif t == 'heron':
            a, b, c = data.get('a'), data.get('b'), data.get('c')
            if not a or not b or not c or a <= 0 or b <= 0 or c <= 0:
                return jsonify({'result': '⚠️ لطفاً اندازه هر سه ضلع را مثبت وارد کنید.'})
            if (a + b <= c) or (a + c <= b) or (b + c <= a):
                return jsonify({'result': '❌ خطای هندسی: با این سه عدد مثلث تشکیل نمی‌شود! (مجموع هر دو ضلع باید از ضلع سوم بزرگ‌تر باشد).'})
            s = (a + b + c) / 2
            area = math.sqrt(s * (s - a) * (s - b) * (s - c))
            return jsonify({
                'result': f"🔹 گام اول (نصف محیط): s = ({a} + {b} + {c}) ÷ 2 = {s}\n🔹 گام دوم (فرمول هرون): √[s(s-a)(s-b)(s-c)]\n✅ مساحت مثلث: <span class='badge'>{round(area, 4)}</span>",
                'draw': {'kind': 'heron', 'params': {'a': a, 'b': b, 'c': c}, 'caption': f'رسم دقیق مثلث با اضلاع {a}، {b} و {c}'}
            })

    except Exception:
        return jsonify({'result': '⚠️ خطا در ورودی! لطفاً فرمت عبارت (مثل 3x + 2y - x) یا اعداد را بررسی کنید.'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)