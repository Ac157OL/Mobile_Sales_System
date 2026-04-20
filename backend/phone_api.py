from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from db import get_db_connection, release_db_connection

phone_api = Blueprint('phone_api', __name__)

@phone_api.route('/api/phones', methods=['GET'])
@jwt_required()
def get_phones():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT p.*, b.brandname 
            FROM phone p JOIN brand b ON p.brandid = b.brandid 
            ORDER BY p.model
        """)
        rows = cursor.fetchall()
        
        phones = []
        for row in rows:
            phones.append({
                'phoneId': row[0],
                'model': row[1],
                'price': float(row[2]),
                'launchDate': row[3].strftime('%Y-%m-%d'),
                'brandId': row[4],
                'brandName': row[6]  # 从JOIN查询中获取品牌名称
            })
        
        return jsonify(phones), 200
    except Exception as e:
        return jsonify({"message": f"获取手机失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@phone_api.route('/api/phones/<int:phone_id>', methods=['GET'])
@jwt_required()
def get_phone(phone_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT p.*, b.brandname 
            FROM phone p JOIN brand b ON p.brandid = b.brandid 
            WHERE p.phoneid = %s
        """, (phone_id,))
        row = cursor.fetchone()
        
        if row:
            phone = {
                'phoneId': row[0],
                'model': row[1],
                'price': float(row[2]),
                'launchDate': row[3].strftime('%Y-%m-%d'),
                'brandId': row[4],
                'brandName': row[6]  # 从JOIN查询中获取品牌名称
            }
            return jsonify(phone), 200
        else:
            return jsonify({"message": "手机不存在"}), 404
    except Exception as e:
        return jsonify({"message": f"获取手机详情失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@phone_api.route('/api/phones', methods=['POST'])
@jwt_required()
def add_phone():
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO phone (model, price, launchdate, brandid) VALUES (%s, %s, %s, %s) RETURNING phoneid",
            (data['model'], data['price'], data['launchDate'], data['brandId'])
        )
        phone_id = cursor.fetchone()[0]
        conn.commit()
        
        return jsonify({"message": "手机添加成功", "phoneId": phone_id}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"添加手机失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@phone_api.route('/api/phones/<int:phone_id>', methods=['PUT'])
@jwt_required()
def update_phone(phone_id):
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "UPDATE phone SET model = %s, price = %s, launchdate = %s, brandid = %s WHERE phoneid = %s",
            (data['model'], data['price'], data['launchDate'], data['brandId'], phone_id)
        )
        conn.commit()
        
        if cursor.rowcount > 0:
            return jsonify({"message": "手机更新成功"}), 200
        else:
            return jsonify({"message": "手机不存在"}), 404
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"更新手机失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@phone_api.route('/api/phones/<int:phone_id>', methods=['DELETE'])
@jwt_required()
def delete_phone(phone_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 检查手机是否在订单中
        cursor.execute("SELECT COUNT(*) FROM orderdetail WHERE phoneid = %s", (phone_id,))
        count = cursor.fetchone()[0]
        
        if count > 0:
            return jsonify({"message": "此手机已在订单中使用，无法删除"}), 400
        
        cursor.execute("DELETE FROM phone WHERE phoneid = %s", (phone_id,))
        conn.commit()
        
        if cursor.rowcount > 0:
            return jsonify({"message": "手机删除成功"}), 200
        else:
            return jsonify({"message": "手机不存在"}), 404
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"删除手机失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@phone_api.route('/api/brands/<int:brand_id>/phones', methods=['GET'])
@jwt_required()
def get_phones_by_brand(brand_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT p.* 
            FROM Phone p 
            WHERE p.BrandID = %s
            ORDER BY p.Model
        """, (brand_id,))
        rows = cursor.fetchall()
        
        phones = []
        for row in rows:
            phones.append({
                'phoneId': row[0],
                'model': row[1],
                'price': float(row[2]),
                'launchDate': row[3].strftime('%Y-%m-%d'),
                'brandId': row[4]
            })
        
        return jsonify(phones), 200
    except Exception as e:
        return jsonify({"message": f"获取品牌手机失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)
