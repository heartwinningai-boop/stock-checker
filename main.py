import os
import base64
from flask import Flask, render_template_string, Response
import requests
from datetime import datetime, timedelta

app = Flask(__name__)

# ============================================================
# ตั้งค่า Access Token
# แนะนำให้ใส่ผ่านช่อง Secrets ของ Replit (ปลอดภัยกว่า) โดยตั้งชื่อ key ว่า
# LOYVERSE_ACCESS_TOKEN แล้วปล่อยบรรทัดด้านล่างนี้ไว้แบบเดิมได้เลย
# ถ้าไม่ได้ใช้ Secrets ให้แทนที่ข้อความในเครื่องหมายคำพูดด้วย Token ของคุณตรง ๆ
# ============================================================
LOYVERSE_ACCESS_TOKEN = os.environ.get("LOYVERSE_ACCESS_TOKEN", "e1aff7fda7eb4e2ea23702876ba2d9cf").strip()

# ถ้ามีหลายสาขาและอยากดูแค่สาขาเดียว ใส่ store_id ตรงนี้ ถ้าอยากเห็นทุกสาขารวมกัน ปล่อยเป็น None
STORE_ID = None
# ============================================================

ICON_192_B64 = "iVBORw0KGgoAAAANSUhEUgAAAMAAAADACAIAAADdvvtQAAACgUlEQVR4nO3ZwUkEMRiAUVesQGxhLcz1bDGexcJsYcUavIk3wS+TzMB7pz3NhuTjJ5DT+XK9gf+6Xb0Ajk1AJAIiERCJgEgERCIgEgGRCIhEQCQCIhEQiYBIBEQiIBIBkQiIREAkAiIREImASAREIiASAZEIiERAJAIiERCJgEgERCIgEgGRCIhEQCQCIhEQiYBIBEQiIBIBkQiIREAkAiIREImASAREIiASAZHcDfnKy9P9kO8w0+v7V/+ICUQyJqAhLTPTqCMzgUgERCIgkmEBuQYdyMDDMoFIBEQiIJKRAbkGHcLYYzKBSAREIiCSwQG5Bu3c8AMygUgERCIgkvEBuQbt1hZHYwKRCIhEQCSbBOQatEMbHYoJRHI6X64L//7j7WHhv//p8fnz5/dul/p7kfOZQCQCIhEQiYBIVga022vpsazdRhOIREAkAiIREImASAREIiASAZEIiERAJMsC8o4x0MLNNIFIBEQiIBIBkQiIREAkAiIREImASAREsiYg7xjDrdpSE4hEQCQCIhEQiYBIBEQiIBIBkQiIREAkCwLyjrGRJRtrApEIiERAJAIiERCJgEgERCIgEgGRCIhkdkDeMTY1f3tNIBIBkQiIREAkAiIREImASAREIiASAZFMDcg7xgSTN9kEIhEQiYBIBEQiIBIBkQiIREAkAiIREMm8gLxjTDNzq00gEgGRCIhEQCQCIjmdL9fVa+DATCASAZEIiERAJAIiERCJgEgERCIgEgGRCIhEQCQCIhEQiYBIBEQiIBIBkQiIREAkAiIREImASAREIiASAZEIiERAJAIiERCJgEgERCIgEgGRCIhEQCQCIhEQiYBIBEQiIJJvMt89zURj5VIAAAAASUVORK5CYII="
ICON_512_B64 = "iVBORw0KGgoAAAANSUhEUgAAAgAAAAIACAIAAAB7GkOtAAAIdklEQVR4nO3cwW0cRxBAUdNwBIJToAMTdXYwPhsOTCnQUAy++GTJu7Ozw53t+u+deRhgUfXRDaJfXt/efwKg5+ezPwCAcwgAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBA1C9nf8BOv3/+dPYnAPzrj7++nf0JezgBAEStGoBFewvMs+46WjUAANxJAACiBAAgauEArHvvBoyx9CJaOAAA3EMAAKLWDsDShy9gdauvoLUDAMBuAgAQJQAAUcsHYPU7OGBRA5bP8gEAYB8BAIgSAICoCQEYcBMHrGXG2pkQAAB2EACAqCEBmHEcA5YwZuEMCQAAtxIAgCgBAIiaE4Axt3LAM5u0auYEAICbCABA1KgATDqaAU9o2JIZFQAAthMAgCgBAIiaFoBhN3TA85i3XqYFAICNBAAgSgAAogYGYN49HXC6kYtlYAAA2EIAAKJmBmDkYQ04y9SVMjMAAFwlAABRAgAQNTYAU+/sgAcbvEzGBgCAywQAIGpyAAYf3IDHmL1GJgcAgAsEACBKAACihgdg9v0d8KHGL5DhAQDg/wgAQJQAAETND8D4WzzgIxRWx/wAAPBDAgAQlQhA4SgHHCiyNBIBAOB7AgAQJQAAUZUARG70gPt11kUlAAD8x8vr2/vZ3zDK1z9/PfsTuOS3L39f/Rs/4tPa8vOxnRMAQJQAAEQJAECUAABECQBAlAAcyX+PwIcyYscSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBOIxXSuABDNqBBAAgSgAAogQAIEoAAKIEACBKAACiBAAgSgAAogQAIEoAAKIEACBKAI7hfRJ4GON2FAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEoADeJkEHszQHUIAAKIEACBKAACiBAAgSgAAogQAIEoAAKIEACBKAACiBAAgSgAAogTgXt4kgVMYvfsJAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQA3MVrJHAiA3gnAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSgP28QwKnM4b3EACAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAdjJCyTwJAzjbgIAECUAAFECABAlAABRAgAQJQAAUQIAECUAAFECABAlAABRAgAQJQB7eHsEnoqR3EcAAKIEACBKAACiBAAgSgAAogQAIEoAAKIEACBKAACiBAAgSgAAogTgZl4dgSdkMHcQAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBuI33RuBpGc9bCQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAAEQJAECUANzASyPw5AzpTQQAIEoAAKIEACBKAACiBAAgSgAAogQAIEoAAKIEACBKAACiBAAgSgC28sYILMGobicAAFECABAlAABRAgAQJQAAUQIAECUAAFECABAlAABRAgAQJQAAUQKwiddFYCEGdiMBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBKA67wrAssxtlsIAECUAABECQBAlAAARAkAQJQAAEQJAECUAABECQBAlAAARAkAQJQAXOFFEViU4b1KAACiBAAgSgAAogQAIEoAAKIEACBKAACiBAAgSgAAogQAIEoAAKIE4BJvicDSjPBlAgAQJQAAUQIAECUAAFECABAlAABRL69v72d/AwAncAIAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIgSAIAoAQCIEgCAKAEAiBIAgCgBAIj6B/eVjal/rNKrAAAAAElFTkSuQmCC"

BASE_URL = "https://api.loyverse.com/v1.0"
HEADERS = {"Authorization": f"Bearer {LOYVERSE_ACCESS_TOKEN}"}

# แคชข้อมูลไว้ 60 วินาที กันเรียก Loyverse API ถี่เกินไปตอนพนักงานหลายคนเปิดพร้อมกัน
_cache = {"data": None, "time": None, "error": None}
CACHE_SECONDS = 60


def fetch_all(endpoint, response_key, params=None):
    """ดึงข้อมูลจาก Loyverse API แบบไล่ทีละหน้า (pagination) จนครบทุกรายการ"""
    results = []
    cursor = None
    params = dict(params or {})
    while True:
        query = dict(params)
        query["limit"] = 250
        if cursor:
            query["cursor"] = cursor
        resp = requests.get(f"{BASE_URL}/{endpoint}", headers=HEADERS, params=query, timeout=20)
        resp.raise_for_status()
        data = resp.json()
        results.extend(data.get(response_key, []))
        cursor = data.get("cursor")
        if not cursor:
            break
    return results


def get_stock_rows():
    now = datetime.utcnow()
    if _cache["data"] is not None and _cache["time"] and now - _cache["time"] < timedelta(seconds=CACHE_SECONDS):
        return _cache["data"], _cache["error"]

    if not LOYVERSE_ACCESS_TOKEN or not LOYVERSE_ACCESS_TOKEN.isascii():
        # ยังไม่ได้ตั้งค่า Token หรือ Token มีตัวอักษรที่ไม่ใช่ภาษาอังกฤษ/ตัวเลขปนอยู่
        # (มักเกิดจากชื่อ Environment Variable พิมพ์ผิด มีช่องว่างเกิน หรือยังไม่ได้บันทึกค่า)
        return _cache["data"] or [], (
            "ยังไม่พบ Access Token ที่ถูกต้อง — ตรวจสอบว่าตั้งชื่อ Environment Variable "
            "เป็น LOYVERSE_ACCESS_TOKEN เป๊ะ ๆ (ไม่มีช่องว่างเกิน) และค่าเป็น Token จริงจาก Loyverse"
        )

    try:
        items = fetch_all("items", "items")
        inv_params = {"store_ids": STORE_ID} if STORE_ID else {}
        inventory = fetch_all("inventory", "inventory_levels", params=inv_params)
    except requests.exceptions.RequestException as exc:
        # ถ้าเชื่อมต่อ Loyverse ไม่ได้ (token ผิด, เน็ตหลุด ฯลฯ) ให้โชว์ error แทนที่จะพัง
        return _cache["data"] or [], str(exc)

    stock_by_variant = {}
    for level in inventory:
        vid = level.get("variant_id")
        stock_by_variant[vid] = stock_by_variant.get(vid, 0) + (level.get("in_stock") or 0)

    rows = []
    for item in items:
        item_name = item.get("item_name", "")
        for variant in item.get("variants", []):
            vid = variant.get("variant_id")
            option = variant.get("option1_value") or ""
            rows.append({
                "item_name": item_name,
                "option": option,
                "sku": variant.get("sku") or "-",
                "available": stock_by_variant.get(vid, 0),
            })

    rows.sort(key=lambda r: (r["item_name"], r["option"]))
    _cache["data"] = rows
    _cache["time"] = now
    _cache["error"] = None
    return rows, None


TEMPLATE = """
<!doctype html>
<html lang="th">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>เช็คสต๊อกสินค้า</title>
<link rel="manifest" href="/manifest.json">
<link rel="icon" href="/icon-192.png">
<link rel="apple-touch-icon" href="/icon-192.png">
<meta name="theme-color" content="#2563eb">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="เช็คสต๊อก">
<style>
  * { box-sizing: border-box; }
  body {
    font-family: "Segoe UI", -apple-system, "Noto Sans Thai", sans-serif;
    max-width: 480px; margin: 0 auto; padding: 0 0 32px;
    background: #f4f5f7; color: #1a1a1a;
  }
  header {
    position: sticky; top: 0; z-index: 5;
    background: #2563eb; color: #fff;
    padding: calc(env(safe-area-inset-top, 0px) + 16px) 16px 14px;
  }
  header h1 { font-size: 17px; font-weight: 600; margin: 0 0 2px; }
  header p { font-size: 12px; margin: 0; color: #dbeafe; }
  .search-wrap { padding: 12px 16px 4px; background: #f4f5f7; }
  .search-box {
    display: flex; align-items: center; gap: 8px;
    background: #fff; border: 1px solid #e2e4e9; border-radius: 12px;
    padding: 0 12px;
  }
  .search-box svg { flex-shrink: 0; opacity: 0.45; }
  .search-box input {
    flex: 1; border: none; outline: none; background: transparent;
    padding: 11px 0; font-size: 15px; color: #1a1a1a;
  }
  .error {
    margin: 10px 16px 0; background: #fdecea; color: #b3261e;
    padding: 10px 12px; border-radius: 10px; font-size: 12.5px; line-height: 1.5;
  }
  .list { padding: 8px 16px 0; }
  .card {
    background: #fff; border-radius: 12px; padding: 12px 14px;
    margin-bottom: 8px; display: flex; justify-content: space-between;
    align-items: center; gap: 10px; border: 1px solid #ececee;
  }
  .card .name { font-size: 14.5px; font-weight: 500; line-height: 1.4; }
  .card .sku { font-size: 12px; color: #9a9aa2; margin-top: 2px; }
  .pill {
    flex-shrink: 0; min-width: 44px; text-align: center;
    font-size: 14px; font-weight: 700; padding: 6px 10px; border-radius: 999px;
    background: #e8f6ee; color: #1a7a43;
  }
  .pill.low { background: #fdecea; color: #b3261e; }
  .pill.mid { background: #fef6e0; color: #9a6b00; }
  .empty {
    text-align: center; color: #9a9aa2; padding: 48px 20px; font-size: 13.5px; line-height: 1.6;
  }
  .updated {
    text-align: center; color: #b0b0b8; font-size: 11.5px; margin-top: 14px;
  }
</style>
</head>
<body>
<header>
  <h1>เช็คสต๊อกสินค้า</h1>
  <p>{{ rows|length }} รายการ{% if rows %} · เหลือน้อย {{ rows|selectattr('available', 'le', 3)|list|length }} รายการ{% endif %}</p>
</header>
{% if error %}
<div class="error">เชื่อมต่อ Loyverse ไม่สำเร็จ: {{ error }}<br>(โชว์ข้อมูลล่าสุดที่เคยดึงได้แทน ถ้ามี)</div>
{% endif %}
<div class="search-wrap">
  <div class="search-box">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
      <circle cx="11" cy="11" r="7"></circle><path d="M21 21l-4.3-4.3"></path>
    </svg>
    <input id="search" placeholder="ค้นหาชื่อสินค้าหรือสี" onkeyup="filterRows()" autofocus>
  </div>
</div>
<div class="list" id="stock-list">
{% for row in rows %}
<div class="card">
  <div>
    <div class="name">{{ row.item_name }}{% if row.option %} — {{ row.option }}{% endif %}</div>
  </div>
  <div class="pill {{ 'low' if row.available <= 0 else ('mid' if row.available <= 3 else '') }}">{{ row.available }}</div>
</div>
{% endfor %}
</div>
{% if not rows %}
<p class="empty">ยังไม่มีข้อมูลสินค้า<br>ตรวจสอบ Access Token</p>
{% endif %}
<p class="updated">อัปเดตทุก 60 วินาที</p>
<script>
function filterRows() {
  const q = document.getElementById('search').value.toLowerCase();
  document.querySelectorAll('#stock-list .card').forEach(card => {
    card.style.display = card.innerText.toLowerCase().includes(q) ? '' : 'none';
  });
}
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/service-worker.js');
}
</script>
</body>
</html>
"""


@app.route("/")
def stock_view():
    rows, error = get_stock_rows()
    return render_template_string(TEMPLATE, rows=rows, error=error)


@app.route("/manifest.json")
def manifest():
    return Response(
        """{
  "name": "เช็คสต๊อกสินค้า",
  "short_name": "เช็คสต๊อก",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#ffffff",
  "theme_color": "#2563eb",
  "icons": [
    {"src": "/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "/icon-512.png", "sizes": "512x512", "type": "image/png"}
  ]
}""",
        mimetype="application/manifest+json",
    )


@app.route("/icon-192.png")
def icon_192():
    return Response(base64.b64decode(ICON_192_B64), mimetype="image/png")


@app.route("/icon-512.png")
def icon_512():
    return Response(base64.b64decode(ICON_512_B64), mimetype="image/png")


@app.route("/service-worker.js")
def service_worker():
    # service worker เปล่า ๆ แค่พอให้เบราว์เซอร์เสนอ "เพิ่มลงหน้าจอหลัก" ได้
    # ไม่ได้แคชอะไรไว้ ทุกครั้งที่เปิดแอปจะโหลดข้อมูลสต๊อกสดใหม่เสมอ
    return Response(
        "self.addEventListener('fetch', () => {});",
        mimetype="application/javascript",
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
