import os
from flask import Flask, render_template_string
import requests
from datetime import datetime, timedelta

app = Flask(__name__)

# ============================================================
# ตั้งค่า Access Token
# แนะนำให้ใส่ผ่านช่อง Secrets ของ Replit (ปลอดภัยกว่า) โดยตั้งชื่อ key ว่า
# LOYVERSE_ACCESS_TOKEN แล้วปล่อยบรรทัดด้านล่างนี้ไว้แบบเดิมได้เลย
# ถ้าไม่ได้ใช้ Secrets ให้แทนที่ข้อความในเครื่องหมายคำพูดด้วย Token ของคุณตรง ๆ
# ============================================================
LOYVERSE_ACCESS_TOKEN = os.environ.get("LOYVERSE_ACCESS_TOKEN", "e1aff7fda7eb4e2ea23702876ba2d9cf")

# ถ้ามีหลายสาขาและอยากดูแค่สาขาเดียว ใส่ store_id ตรงนี้ ถ้าอยากเห็นทุกสาขารวมกัน ปล่อยเป็น None
STORE_ID = None
# ============================================================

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
<style>
  body { font-family: -apple-system, "Segoe UI", sans-serif; max-width: 480px; margin: 0 auto; padding: 16px; color: #222; }
  h2 { font-size: 18px; margin-bottom: 12px; }
  input { width: 100%; padding: 10px; font-size: 16px; box-sizing: border-box; margin-bottom: 12px;
          border: 1px solid #ccc; border-radius: 8px; }
  table { width: 100%; border-collapse: collapse; }
  td, th { padding: 10px 4px; border-bottom: 1px solid #eee; text-align: left; font-size: 14px; }
  .sku { color: #888; font-size: 12px; }
  .qty { text-align: right; font-weight: bold; white-space: nowrap; }
  .low { color: #c0392b; }
  .empty { color: #888; text-align: center; padding: 20px 0; }
  .error { background: #fdecea; color: #c0392b; padding: 10px; border-radius: 8px; margin-bottom: 12px; font-size: 13px; }
  .updated { color: #999; font-size: 12px; margin-top: 12px; text-align: right; }
</style>
</head>
<body>
<h2>เช็คสต๊อกสินค้า</h2>
{% if error %}
<div class="error">เชื่อมต่อ Loyverse ไม่สำเร็จ: {{ error }}<br>(โชว์ข้อมูลล่าสุดที่เคยดึงได้แทน ถ้ามี)</div>
{% endif %}
<input id="search" placeholder="ค้นหาชื่อสินค้า, SKU, หรือสี" onkeyup="filterRows()" autofocus>
<table id="stock-table">
<thead><tr><th>สินค้า</th><th class="qty">คงเหลือ</th></tr></thead>
<tbody>
{% for row in rows %}
<tr>
  <td>{{ row.item_name }}{% if row.option %} — {{ row.option }}{% endif %}<br><span class="sku">{{ row.sku }}</span></td>
  <td class="qty {{ 'low' if row.available <= 3 else '' }}">{{ row.available }}</td>
</tr>
{% endfor %}
</tbody>
</table>
{% if not rows %}
<p class="empty">ยังไม่มีข้อมูลสินค้า — ตรวจสอบ Access Token</p>
{% endif %}
<p class="updated">อัปเดตทุก 60 วินาที</p>
<script>
function filterRows() {
  const q = document.getElementById('search').value.toLowerCase();
  document.querySelectorAll('#stock-table tbody tr').forEach(tr => {
    tr.style.display = tr.innerText.toLowerCase().includes(q) ? '' : 'none';
  });
}
</script>
</body>
</html>
"""


@app.route("/")
def stock_view():
    rows, error = get_stock_rows()
    return render_template_string(TEMPLATE, rows=rows, error=error)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
