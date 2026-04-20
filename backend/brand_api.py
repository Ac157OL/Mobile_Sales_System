from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from db import get_db_connection, release_db_connection

brand_api = Blueprint('brand_api', __name__)

@brand_api.route('/api/brands', methods=['GET'])
@jwt_required()
def get_brands():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM brand ORDER BY brandname")
        rows = cursor.fetchall()
        
        brands = []
        for row in rows:
            brands.append({
                'brandId': row[0],
                'brandName': row[1],
                'manufacturer': row[2],
                'isFamous': row[3],
                'foundingYear': row[4],
            })
        
        return jsonify(brands), 200
    except Exception as e:
        return jsonify({"message": f"获取品牌失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@brand_api.route('/api/brands/<int:brand_id>', methods=['GET'])
@jwt_required()
def get_brand(brand_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM brand WHERE brandid = %s", (brand_id,))
        row = cursor.fetchone()
        
        if row:
            brand = {
                'brandId': row[0],
                'brandName': row[1],
                'manufacturer': row[2],
                'isFamous': row[3],
                'foundingYear': row[4],
            }
            return jsonify(brand), 200
        else:
            return jsonify({"message": "品牌不存在"}), 404
    except Exception as e:
        return jsonify({"message": f"获取品牌详情失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@brand_api.route('/api/brands', methods=['POST'])
@jwt_required()
def add_brand():
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "INSERT INTO brand (brandname, manufacturer, isfamous, foundingyear) VALUES (%s, %s, %s, %s) RETURNING brandid",
            (data['brandName'], data['manufacturer'], data['isFamous'], data['foundingYear'])
        )
        brand_id = cursor.fetchone()[0]
        conn.commit()
        
        return jsonify({"message": "品牌添加成功", "brandId": brand_id}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"添加品牌失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@brand_api.route('/api/brands/<int:brand_id>', methods=['PUT'])
@jwt_required()
def update_brand(brand_id):
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute(
            "UPDATE brand SET brandname = %s, manufacturer = %s, isfamous = %s, foundingyear = %s WHERE brandid = %s",
            (data['brandName'], data['manufacturer'], data['isFamous'], data['foundingYear'], brand_id)
        )
        conn.commit()
        
        if cursor.rowcount > 0:
            return jsonify({"message": "品牌更新成功"}), 200
        else:
            return jsonify({"message": "品牌不存在"}), 404
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"更新品牌失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@brand_api.route('/api/brands/<int:brand_id>', methods=['DELETE'])
@jwt_required()
def delete_brand(brand_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 检查品牌是否被手机使用
        cursor.execute("SELECT COUNT(*) FROM phone WHERE brandid = %s", (brand_id,))
        count = cursor.fetchone()[0]
        
        if count > 0:
            return jsonify({"message": "此品牌下存在手机，无法删除"}), 400
        
        cursor.execute("DELETE FROM brand WHERE brandid = %s", (brand_id,))
        conn.commit()
        
        if cursor.rowcount > 0:
            return jsonify({"message": "品牌删除成功"}), 200
        else:
            return jsonify({"message": "品牌不存在"}), 404
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"删除品牌失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)
