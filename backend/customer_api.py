from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from db import get_db_connection, release_db_connection

customer_api = Blueprint('customer_api', __name__)

@customer_api.route('/api/customers', methods=['GET'])
@jwt_required()
def get_customers():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM customer ORDER BY name")
        rows = cursor.fetchall()
        
        customers = []
        for row in rows:
            # 注意：电话和邮箱是加密的，需要解密
            # 由于解密需要密钥，这里简化处理，直接返回原始值
            customers.append({
                'customerId': row[0],
                'name': row[1],
                'gender': row[2],
                'phoneNumber': row[3],  # 这里应该使用解密函数
                'email': row[4],  # 这里应该使用解密函数
                'isVIP': row[5]
            })
        
        return jsonify(customers), 200
    except Exception as e:
        return jsonify({"message": f"获取客户失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@customer_api.route('/api/customers/<int:customer_id>', methods=['GET'])
@jwt_required()
def get_customer(customer_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT * FROM customer WHERE customerid = %s", (customer_id,))
        row = cursor.fetchone()
        
        if row:
            customer = {
                'customerId': row[0],
                'name': row[1],
                'gender': row[2],
                'phoneNumber': row[3],  # 这里应该使用解密函数
                'email': row[4],  # 这里应该使用解密函数
                'isVIP': row[5]
            }
            return jsonify(customer), 200
        else:
            return jsonify({"message": "客户不存在"}), 404
    except Exception as e:
        return jsonify({"message": f"获取客户详情失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@customer_api.route('/api/customers', methods=['POST'])
@jwt_required()
def add_customer():
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 实际应用中，应该加密电话和邮箱
        cursor.execute(
            """
            INSERT INTO customer (name, gender, phonenumber, email, isvip) 
            VALUES (%s, %s, %s, %s, %s) 
            RETURNING customerid
            """,
            (
                data['name'], 
                data['gender'], 
                data['phoneNumber'],  # 这里应该使用加密函数
                data['email'],  # 这里应该使用加密函数
                data.get('isVIP', False)
            )
        )
        customer_id = cursor.fetchone()[0]
        conn.commit()
        
        return jsonify({"message": "客户添加成功", "customerId": customer_id}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"添加客户失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@customer_api.route('/api/customers/<int:customer_id>', methods=['PUT'])
@jwt_required()
def update_customer(customer_id):
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 实际应用中，应该加密电话和邮箱
        cursor.execute(
            """
            UPDATE customer 
            SET name = %s, gender = %s, phonenumber = %s, email = %s, isvip = %s 
            WHERE customerid = %s
            """,
            (
                data['name'], 
                data['gender'], 
                data['phoneNumber'],  # 这里应该使用加密函数
                data['email'],  # 这里应该使用加密函数
                data.get('isVIP', False),
                customer_id
            )
        )
        conn.commit()
        
        if cursor.rowcount > 0:
            return jsonify({"message": "客户更新成功"}), 200
        else:
            return jsonify({"message": "客户不存在"}), 404
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"更新客户失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@customer_api.route('/api/customers/<int:customer_id>', methods=['DELETE'])
@jwt_required()
def delete_customer(customer_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 检查客户是否有订单
        cursor.execute("SELECT COUNT(*) FROM salesorder WHERE customerid = %s", (customer_id,))
        count = cursor.fetchone()[0]
        
        if count > 0:
            return jsonify({"message": "此客户已有订单，无法删除"}), 400
        
        cursor.execute("DELETE FROM customer WHERE customerid = %s", (customer_id,))
        conn.commit()
        
        if cursor.rowcount > 0:
            return jsonify({"message": "客户删除成功"}), 200
        else:
            return jsonify({"message": "客户不存在"}), 404
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"删除客户失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

# 更新VIP状态的API
@customer_api.route('/api/update-vip-status', methods=['POST'])
@jwt_required()
def update_vip_status():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 调用存储过程更新VIP状态
        cursor.execute("CALL update_vip_status()")
        conn.commit()
        
        return jsonify({"message": "VIP状态更新成功"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"更新VIP状态失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)
