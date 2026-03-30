from flask import Flask, jsonify, request
from flask_cors import CORS
from db import get_db_connection
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

APP_NAME = os.getenv("APP_NAME", "Quản Lý Sinh Viên")

# ═══════════════════════════════════════════════
#  HEALTH CHECK
# ═══════════════════════════════════════════════
@app.route("/health")
def health():
    return jsonify({"status": "ok"})

# ═══════════════════════════════════════════════
#  ABOUT - trả về HTML page
# ═══════════════════════════════════════════════
@app.route("/about")
def about():
    return f"""
    <!DOCTYPE html>
    <html lang="vi">
    <head>
        <meta charset="UTF-8">
        <title>About - {APP_NAME}</title>
        <style>
            body {{
                font-family: Arial, sans-serif;
                background: linear-gradient(135deg, #667eea, #764ba2);
                margin: 0; padding: 0;
            }}
            .container {{
                max-width: 600px;
                margin: 80px auto;
                background: white;
                border-radius: 15px;
                box-shadow: 0 10px 25px rgba(0,0,0,0.3);
                padding: 30px;
                text-align: center;
            }}
            h1 {{ color: #333; }}
            p  {{ color: #666; }}
            .info {{ text-align: left; margin-top: 20px; }}
            .info li {{
                list-style: none;
                padding: 12px;
                margin: 8px 0;
                background: #f4f4f4;
                border-radius: 10px;
            }}
            .footer {{ margin-top: 20px; font-size: 13px; color: #aaa; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎓 {APP_NAME}</h1>
            <p>Hệ thống quản lý thông tin sinh viên</p>
            <div class="info">
                <h3>👨‍💻 Thông tin sinh viên phát triển</h3>
                <ul>
                    <li><b>Họ tên:</b> Nguyễn Minh Trí</li>
                    <li><b>MSSV:</b> 2251220182</li>
                    <li><b>Lớp:</b> 22CT2</li>
                </ul>
            </div>
            <div class="footer">© 2026 - Student Project</div>
        </div>
    </body>
    </html>
    """

# ═══════════════════════════════════════════════
#  GET ALL SINH VIEN
# ═══════════════════════════════════════════════
@app.route("/api/sinhvien", methods=["GET"])
def get_sinhvien():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Tìm kiếm theo tên hoặc lớp
    search = request.args.get("search", "").strip()
    lop    = request.args.get("lop", "").strip()
    
    query = "SELECT * FROM sinh_vien WHERE 1=1"
    params = []
    if search:
        query += " AND (ten_sv LIKE %s OR ma_sv LIKE %s)"
        params += [f"%{search}%", f"%{search}%"]
    if lop:
        query += " AND lop = %s"
        params.append(lop)
    query += " ORDER BY ma_sv"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    
    for r in rows:
        if r.get("ngay_sinh"):
            r["ngay_sinh"] = str(r["ngay_sinh"])
        if r.get("created_at"):
            r["created_at"] = str(r["created_at"])
    return jsonify(rows)

# ═══════════════════════════════════════════════
#  GET ONE SINH VIEN
# ═══════════════════════════════════════════════
@app.route("/api/sinhvien/<int:sv_id>", methods=["GET"])
def get_one_sinhvien(sv_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM sinh_vien WHERE id=%s", (sv_id,))
    row = cursor.fetchone()
    cursor.close()
    conn.close()
    if not row:
        return jsonify({"error": "Không tìm thấy sinh viên"}), 404
    if row.get("ngay_sinh"):
        row["ngay_sinh"] = str(row["ngay_sinh"])
    if row.get("created_at"):
        row["created_at"] = str(row["created_at"])
    return jsonify(row)

# ═══════════════════════════════════════════════
#  ADD SINH VIEN
# ═══════════════════════════════════════════════
@app.route("/api/sinhvien", methods=["POST"])
def add_sinhvien():
    data      = request.get_json()
    ma_sv     = data.get("ma_sv", "").strip()
    ten_sv    = data.get("ten_sv", "").strip()
    ngay_sinh = data.get("ngay_sinh", "")
    gioi_tinh = data.get("gioi_tinh", "")
    lop       = data.get("lop", "").strip()
    sdt       = data.get("sdt", "").strip()
    dia_chi   = data.get("dia_chi", "")

    if not all([ma_sv, ten_sv, lop]):
        return jsonify({"error": "Thiếu thông tin bắt buộc (ma_sv, ten_sv, lop)"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO sinh_vien (ma_sv, ten_sv, ngay_sinh, gioi_tinh, lop, sdt, dia_chi) VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (ma_sv, ten_sv, ngay_sinh or None, gioi_tinh, lop, sdt, dia_chi)
        )
        conn.commit()
        new_id = cursor.lastrowid
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()
    return jsonify({"message": "Thêm sinh viên thành công", "id": new_id}), 201

# ═══════════════════════════════════════════════
#  UPDATE SINH VIEN
# ═══════════════════════════════════════════════
@app.route("/api/sinhvien/<int:sv_id>", methods=["PUT"])
def update_sinhvien(sv_id):
    data      = request.get_json()
    ten_sv    = data.get("ten_sv", "").strip()
    ngay_sinh = data.get("ngay_sinh", "")
    gioi_tinh = data.get("gioi_tinh", "")
    lop       = data.get("lop", "").strip()
    sdt       = data.get("sdt", "").strip()
    dia_chi   = data.get("dia_chi", "")

    if not all([ten_sv, lop]):
        return jsonify({"error": "Thiếu thông tin bắt buộc"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "UPDATE sinh_vien SET ten_sv=%s, ngay_sinh=%s, gioi_tinh=%s, lop=%s, sdt=%s, dia_chi=%s WHERE id=%s",
            (ten_sv, ngay_sinh or None, gioi_tinh, lop, sdt, dia_chi, sv_id)
        )
        conn.commit()
    except Exception as e:
        conn.rollback()
        return jsonify({"error": str(e)}), 400
    finally:
        cursor.close()
        conn.close()
    return jsonify({"message": "Cập nhật thành công"})

# ═══════════════════════════════════════════════
#  DELETE SINH VIEN
# ═══════════════════════════════════════════════
@app.route("/api/sinhvien/<int:sv_id>", methods=["DELETE"])
def delete_sinhvien(sv_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM sinh_vien WHERE id=%s", (sv_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Xóa sinh viên thành công"})

# ═══════════════════════════════════════════════
#  STATS
# ═══════════════════════════════════════════════
@app.route("/api/stats", methods=["GET"])
def get_stats():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT COUNT(*) as total FROM sinh_vien")
    total = cursor.fetchone()["total"]
    cursor.execute("SELECT COUNT(DISTINCT lop) as so_lop FROM sinh_vien")
    so_lop = cursor.fetchone()["so_lop"]
    cursor.execute("SELECT COUNT(*) as nam FROM sinh_vien WHERE gioi_tinh='Nam'")
    nam = cursor.fetchone()["nam"]
    cursor.execute("SELECT COUNT(*) as nu FROM sinh_vien WHERE gioi_tinh='Nữ'")
    nu = cursor.fetchone()["nu"]
    cursor.close()
    conn.close()
    return jsonify({
        "total_sinhvien": total,
        "so_lop": so_lop,
        "nam": nam,
        "nu": nu
    })

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
