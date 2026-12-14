const shapeFields = {
    square: [{id: 'a', label: 'طول ضلع مربع:'}],
    rectangle: [{id: 'l', label: 'طول مستطیل:'}, {id: 'w', label: 'عرض مستطیل:'}],
    triangle: [{id: 'b', label: 'قاعده مثلث:'}, {id: 'h', label: 'ارتفاع مثلث:'}, {id: 's1', label: 'ضلع دوم (برای محیط):'}, {id: 's2', label: 'ضلع سوم (برای محیط):'}],
    circle: [{id: 'r', label: 'شعاع دایره (r):'}],
    trapezoid: [{id: 'b1', label: 'قاعده کوچک:'}, {id: 'b2', label: 'قاعده بزرگ:'}, {id: 'h', label: 'ارتفاع:'}, {id: 's1', label: 'ساق اول (اختیاری):'}, {id: 's2', label: 'ساق دوم (اختیاری):'}],
    rhombus: [{id: 'd1', label: 'قطر بزرگ:'}, {id: 'd2', label: 'قطر کوچک:'}, {id: 'a', label: 'طول یک ضلع (برای محیط):'}],
    cube: [{id: 'a', label: 'طول یال مکعب:'}],
    cuboid: [{id: 'l', label: 'طول:'}, {id: 'w', label: 'عرض:'}, {id: 'h', label: 'ارتفاع:'}],
    cylinder: [{id: 'r', label: 'شعاع قاعده (r):'}, {id: 'h', label: 'ارتفاع استوانه (h):'}],
    sphere: [{id: 'r', label: 'شعاع کره (r):'}]
};

function renderShapeInputs() {
    const shape = document.getElementById('shape-select').value;
    const container = document.getElementById('shape-inputs');
    container.innerHTML = '';
    shapeFields[shape].forEach(f => {
        container.innerHTML += `
            <div class="input-group">
                <label>${f.label}</label>
                <input type="number" step="any" id="shp-${f.id}" placeholder="عدد وارد کنید">
            </div>
        `;
    });
}

function updatePythLabels() {
    const mode = document.getElementById('pyth-mode').value;
    if (mode === 'hypotenuse') {
        document.getElementById('pyth-lbl-1').innerText = 'ضلع قائمه اول (a):';
        document.getElementById('pyth-lbl-2').innerText = 'ضلع قائمه دوم (b):';
    } else {
        document.getElementById('pyth-lbl-1').innerText = 'اندازه وتر (c):';
        document.getElementById('pyth-lbl-2').innerText = 'ضلع قائمه معلوم (a):';
    }
}

function switchTab(tabId, btn) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
    document.getElementById(tabId).classList.add('active');
    btn.classList.add('active');
    document.getElementById('result-box').style.display = 'none';
}

function drawLabel(ctx, text, x, y, color = '#fbbf24') {
    ctx.save();
    ctx.font = 'bold 12px Tahoma, sans-serif';
    ctx.fillStyle = 'rgba(4, 12, 24, 0.85)';
    const w = ctx.measureText(text).width + 10;
    ctx.fillRect(x - w/2, y - 10, w, 18);
    ctx.fillStyle = color;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText(text, x, y);
    ctx.restore();
}

function drawGraphic(drawData) {
    const container = document.getElementById('canvas-container');
    const layout = document.getElementById('result-layout');
    if (!drawData) {
        container.style.display = 'none';
        layout.classList.remove('with-canvas');
        return;
    }

    container.style.display = 'flex';
    layout.classList.add('with-canvas');
    document.getElementById('canvas-caption').innerText = drawData.caption || 'ترسیم هندسی';

    const canvas = document.getElementById('math-canvas');
    const ctx = canvas.getContext('2d');
    const W = canvas.width, H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    ctx.strokeStyle = 'rgba(56, 189, 248, 0.08)';
    ctx.lineWidth = 1;
    for (let x = 20; x < W; x += 20) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, H); ctx.stroke(); }
    for (let y = 20; y < H; y += 20) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(W, y); ctx.stroke(); }

    ctx.strokeStyle = '#00d2ff';
    ctx.fillStyle = 'rgba(0, 210, 255, 0.16)';
    ctx.lineWidth = 2.5;
    ctx.lineJoin = 'round';

    const kind = drawData.kind, p = drawData.params;

    if (kind === 'square') {
        const s = 120, x = (W - s)/2, y = (H - s)/2;
        ctx.beginPath(); ctx.rect(x, y, s, s); ctx.fill(); ctx.stroke();
        drawLabel(ctx, `a = ${p.a}`, x + s/2, y + s + 16);
        drawLabel(ctx, `a = ${p.a}`, x - 28, y + s/2);
    } else if (kind === 'rectangle') {
        const ratio = Math.min(Math.max(p.l / (p.w || 1), 0.4), 2.4);
        let rw = 160, rh = 160 / ratio;
        if (rh > 130) { rh = 130; rw = rh * ratio; }
        const x = (W - rw)/2, y = (H - rh)/2;
        ctx.beginPath(); ctx.rect(x, y, rw, rh); ctx.fill(); ctx.stroke();
        drawLabel(ctx, `طول = ${p.l}`, x + rw/2, y + rh + 16);
        drawLabel(ctx, `عرض = ${p.w}`, x - 34, y + rh/2);
    } else if (kind === 'triangle') {
        const x1 = 70, y1 = 185, x2 = 250, y2 = 185, x3 = 155, y3 = 55;
        ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.lineTo(x3, y3); ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.save(); ctx.setLineDash([5, 4]); ctx.strokeStyle = '#fbbf24';
        ctx.beginPath(); ctx.moveTo(x3, y3); ctx.lineTo(x3, y1); ctx.stroke(); ctx.restore();
        drawLabel(ctx, `قاعده = ${p.b}`, (x1+x2)/2, y1 + 16);
        drawLabel(ctx, `h = ${p.h}`, x3 + 28, (y3+y1)/2, '#34d399');
    } else if (kind === 'circle') {
        const r = 72, cx = W/2, cy = H/2;
        ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI * 2); ctx.fill(); ctx.stroke();
        ctx.strokeStyle = '#fbbf24';
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + r, cy); ctx.stroke();
        drawLabel(ctx, `r = ${p.r}`, cx + r/2, cy - 14);
    } else if (kind === 'trapezoid') {
        const topW = 90, botW = 180, h = 105, yTop = 65, yBot = yTop + h;
        ctx.beginPath();
        ctx.moveTo(W/2 - topW/2, yTop); ctx.lineTo(W/2 + topW/2, yTop);
        ctx.lineTo(W/2 + botW/2, yBot); ctx.lineTo(W/2 - botW/2, yBot); ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = '#fbbf24';
        ctx.beginPath(); ctx.moveTo(W/2 - topW/2, yTop); ctx.lineTo(W/2 - topW/2, yBot); ctx.stroke(); ctx.restore();
        drawLabel(ctx, `b1 = ${p.b1}`, W/2, yTop - 14);
        drawLabel(ctx, `b2 = ${p.b2}`, W/2, yBot + 16);
        drawLabel(ctx, `h = ${p.h}`, W/2 - topW/2 - 26, (yTop+yBot)/2, '#34d399');
    } else if (kind === 'rhombus') {
        const cx = W/2, cy = H/2, dx = 85, dy = 55;
        ctx.beginPath();
        ctx.moveTo(cx, cy - dy); ctx.lineTo(cx + dx, cy);
        ctx.lineTo(cx, cy + dy); ctx.lineTo(cx - dx, cy); ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = '#fbbf24';
        ctx.beginPath();
        ctx.moveTo(cx - dx, cy); ctx.lineTo(cx + dx, cy);
        ctx.moveTo(cx, cy - dy); ctx.lineTo(cx, cy + dy); ctx.stroke(); ctx.restore();
        drawLabel(ctx, `d1 = ${p.d1}`, cx + 38, cy - 12);
        drawLabel(ctx, `d2 = ${p.d2}`, cx - 32, cy + 24, '#34d399');
    } else if (kind === 'cube' || kind === 'cuboid') {
        const w = kind === 'cube' ? 95 : 125, h = kind === 'cube' ? 95 : 80, d = 35;
        const x = (W - w - d)/2 + 10, y = (H - h + d)/2 - 10;
        ctx.beginPath(); ctx.rect(x, y, w, h); ctx.fill(); ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(x, y); ctx.lineTo(x+d, y-d); ctx.lineTo(x+w+d, y-d);
        ctx.lineTo(x+w+d, y+h-d); ctx.lineTo(x+w, y+h);
        ctx.moveTo(x+w, y); ctx.lineTo(x+w+d, y-d); ctx.stroke();
        if (kind === 'cube') drawLabel(ctx, `a = ${p.a}`, x + w/2, y + h + 16);
        else {
            drawLabel(ctx, `طول=${p.l}`, x + w/2, y + h + 16);
            drawLabel(ctx, `ارتفاع=${p.h}`, x - 34, y + h/2, '#34d399');
            drawLabel(ctx, `عرض=${p.w}`, x + w + d + 20, y + h/2 - d/2, '#38bdf8');
        }
    } else if (kind === 'cylinder') {
        const cx = W/2, topY = 55, botY = 180, rx = 58, ry = 18;
        ctx.beginPath(); ctx.ellipse(cx, topY, rx, ry, 0, 0, Math.PI*2); ctx.fill(); ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(cx - rx, topY); ctx.lineTo(cx - rx, botY);
        ctx.ellipse(cx, botY, rx, ry, 0, Math.PI, 0, true);
        ctx.lineTo(cx + rx, topY); ctx.stroke();
        ctx.strokeStyle = '#fbbf24';
        ctx.beginPath(); ctx.moveTo(cx, topY); ctx.lineTo(cx + rx, topY); ctx.stroke();
        drawLabel(ctx, `r = ${p.r}`, cx + rx/2, topY - 16);
        drawLabel(ctx, `h = ${p.h}`, cx - rx - 28, (topY+botY)/2, '#34d399');
    } else if (kind === 'sphere') {
        const cx = W/2, cy = H/2, r = 72;
        ctx.beginPath(); ctx.arc(cx, cy, r, 0, Math.PI*2); ctx.fill(); ctx.stroke();
        ctx.save(); ctx.setLineDash([4, 4]); ctx.strokeStyle = '#38bdf8';
        ctx.beginPath(); ctx.ellipse(cx, cy, r, 22, 0, 0, Math.PI*2); ctx.stroke(); ctx.restore();
        ctx.strokeStyle = '#fbbf24';
        ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + r, cy); ctx.stroke();
        drawLabel(ctx, `r = ${p.r}`, cx + r/2, cy - 15);
    } else if (kind === 'pythagoras') {
        const maxLeg = Math.max(p.a, p.b), scale = 125 / maxLeg;
        const drawW = Math.max(p.b * scale, 55), drawH = Math.max(p.a * scale, 55);
        const x0 = 85, y0 = 185, x1 = x0 + drawW, y1 = y0, x2 = x0, y2 = y0 - drawH;
        ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x1, y1); ctx.lineTo(x2, y2); ctx.closePath();
        ctx.fill(); ctx.stroke();
        ctx.strokeStyle = '#fbbf24'; ctx.lineWidth = 2;
        ctx.strokeRect(x0, y0 - 16, 16, 16);
        drawLabel(ctx, `a = ${p.a}`, x0 - 30, (y0 + y2)/2, '#38bdf8');
        drawLabel(ctx, `b = ${p.b}`, (x0 + x1)/2, y0 + 18, '#38bdf8');
        drawLabel(ctx, `وتر c = ${p.c}`, (x1 + x2)/2 + 28, (y1 + y2)/2 - 10, '#34d399');
    } else if (kind === 'heron') {
        const sides = [p.a, p.b, p.c].sort((x, y) => y - x);
        const base = sides[0], s1 = sides[1], s2 = sides[2];
        const cosA = (base*base + s1*s1 - s2*s2) / (2 * base * s1);
        const sinA = Math.sqrt(Math.max(0, 1 - cosA*cosA));
        const rawX = s1 * cosA, rawY = s1 * sinA;
        const minX = Math.min(0, rawX), maxX = Math.max(base, rawX);
        const spanX = maxX - minX, spanY = Math.max(rawY, 0.1);
        const scale = Math.min(190 / spanX, 125 / spanY);
        const offsetX = (W - spanX * scale) / 2 - minX * scale, baseY = 185;
        const pA = { x: offsetX, y: baseY }, pB = { x: offsetX + base * scale, y: baseY }, pC = { x: offsetX + rawX * scale, y: baseY - rawY * scale };
        ctx.beginPath(); ctx.moveTo(pA.x, pA.y); ctx.lineTo(pB.x, pB.y); ctx.lineTo(pC.x, pC.y); ctx.closePath();
        ctx.fill(); ctx.stroke();
        drawLabel(ctx, `${base}`, (pA.x + pB.x)/2, baseY + 16, '#fbbf24');
        drawLabel(ctx, `${s1}`, (pA.x + pC.x)/2 - 22, (pA.y + pC.y)/2 - 6, '#38bdf8');
        drawLabel(ctx, `${s2}`, (pB.x + pC.x)/2 + 22, (pB.y + pC.y)/2 - 6, '#34d399');
    }
}

async function calculate(type) {
    let payload = { type: type };

    if (type === 'geometry') {
        const shape = document.getElementById('shape-select').value;
        payload.shape = shape;
        payload.params = {};
        shapeFields[shape].forEach(f => {
            payload.params[f.id] = parseFloat(document.getElementById('shp-' + f.id).value) || 0;
        });
    } else if (type === 'algebra') {
        payload.expr = document.getElementById('alg-expr').value;
    } else if (type === 'gcd_lcm') {
        payload.n1 = parseInt(document.getElementById('num1').value);
        payload.n2 = parseInt(document.getElementById('num2').value);
    } else if (type === 'pythagoras') {
        payload.mode = document.getElementById('pyth-mode').value;
        payload.v1 = parseFloat(document.getElementById('pyth-a').value);
        payload.v2 = parseFloat(document.getElementById('pyth-b').value);
    } else if (type === 'heron') {
        payload.a = parseFloat(document.getElementById('heron-a').value);
        payload.b = parseFloat(document.getElementById('heron-b').value);
        payload.c = parseFloat(document.getElementById('heron-c').value);
    }

    const res = await fetch('/api/calc', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    });
    const data = await res.json();
    const box = document.getElementById('result-box');
    const content = document.getElementById('result-content');
    content.innerHTML = data.result;
    drawGraphic(data.draw);
    box.style.display = 'block';
}

renderShapeInputs();