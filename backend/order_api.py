from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from db import get_db_connection, release_db_connection

order_api = Blueprint('order_api', __name__)

@order_api.route('/api/orders', methods=['GET'])
@jwt_required()
def get_orders():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT o.*, c.name as customername
            FROM salesorder o
            JOIN customer c ON o.customerid = c.customerid
            ORDER BY o.orderdate DESC
        """)
        rows = cursor.fetchall()
        
        orders = []
        for row in rows:
            orders.append({
                'orderId': row[0],
                'customerId': row[1],
                'customerName': row[4],  # 从JOIN查询中获取客户名称
                'orderDate': row[2].strftime('%Y-%m-%d'),
                'totalAmount': float(row[3])
            })
        
        return jsonify(orders), 200
    except Exception as e:
        return jsonify({"message": f"获取订单失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@order_api.route('/api/orders/<int:order_id>', methods=['GET'])
@jwt_required()
def get_order(order_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 获取订单基本信息
        cursor.execute("""
            SELECT o.*, c.name as customername
            FROM salesorder o
            JOIN customer c ON o.customerid = c.customerid
            WHERE o.orderid = %s
        """, (order_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({"message": "订单不存在"}), 404
        
        order = {
            'orderId': row[0],
            'customerId': row[1],
            'customerName': row[4],  # 从JOIN查询中获取客户名称
            'orderDate': row[2].strftime('%Y-%m-%d'),
            'totalAmount': float(row[3]),
            'details': []
        }
        
        # 获取订单详情
        cursor.execute("""
            SELECT od.*, p.model, b.brandname
            FROM orderdetail od
            JOIN phone p ON od.phoneid = p.phoneid
            JOIN brand b ON p.brandid = b.brandid
            WHERE od.orderid = %s
        """, (order_id,))
        details = cursor.fetchall()
        
        for detail in details:
            order['details'].append({
                'phoneId': detail[1],
                'phoneModel': detail[4],  # 从JOIN查询中获取手机型号
                'brandName': detail[5],   # 从JOIN查询中获取品牌名称
                'quantity': detail[2],
                'unitPrice': float(detail[3]),
                'subtotal': float(detail[2] * detail[3])
            })
        
        return jsonify(order), 200
    except Exception as e:
        return jsonify({"message": f"获取订单详情失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@order_api.route('/api/orders', methods=['POST'])
@jwt_required()
def create_order():
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 开始事务
        conn.autocommit = False
        
        # 创建订单
        cursor.execute(
            "INSERT INTO salesorder (customerid, orderdate, totalamount) VALUES (%s, %s, 0) RETURNING orderid",
            (data['customerId'], data.get('orderDate', 'CURRENT_DATE'))
        )
        order_id = cursor.fetchone()[0]
        
        # 添加订单详情
        total_amount = 0
        for item in data['items']:
            cursor.execute(
                "INSERT INTO orderdetail (orderid, phoneid, quantity, unitprice) VALUES (%s, %s, %s, %s)",
                (order_id, item['phoneId'], item['quantity'], item['unitPrice'])
            )
            total_amount += item['quantity'] * item['unitPrice']
        
        # 更新订单总金额
        cursor.execute(
            "UPDATE salesorder SET totalamount = %s WHERE orderid = %s",
            (total_amount, order_id)
        )
        
        # 提交事务
        conn.commit()
        
        return jsonify({"message": "订单创建成功", "orderId": order_id}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"创建订单失败: {str(e)}"}), 500
    finally:
        conn.autocommit = True
        cursor.close()
        release_db_connection(conn)

@order_api.route('/api/orders/<int:order_id>', methods=['DELETE'])
@jwt_required()
def delete_order(order_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 开始事务
        conn.autocommit = False
        
        # 删除订单详情
        cursor.execute("DELETE FROM orderdetail WHERE orderid = %s", (order_id,))
        
        # 删除订单
        cursor.execute("DELETE FROM salesorder WHERE orderid = %s", (order_id,))
        
        if cursor.rowcount <= 0:
            conn.rollback()
            return jsonify({"message": "订单不存在"}), 404
        
        # 提交事务
        conn.commit()
        
        return jsonify({"message": "订单删除成功"}), 200
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"删除订单失败: {str(e)}"}), 500
    finally:
        conn.autocommit = True
        cursor.close()
        release_db_connection(conn)

@order_api.route('/api/customers/<int:customer_id>/orders', methods=['GET'])
@jwt_required()
def get_customer_orders(customer_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT * FROM salesorder 
            WHERE customerid = %s 
            ORDER BY orderdate DESC
        """, (customer_id,))
        rows = cursor.fetchall()
        
        orders = []
        for row in rows:
            orders.append({
                'orderId': row[0],
                'customerId': row[1],
                'orderDate': row[2].strftime('%Y-%m-%d'),
                'totalAmount': float(row[3])
            })
        
        return jsonify(orders), 200
    except Exception as e:
        return jsonify({"message": f"获取客户订单失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

# 使用存储过程创建订单
@order_api.route('/api/place-order', methods=['POST'])
@jwt_required()
def place_order():
    data = request.get_json()
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # 调用存储过程创建订单
        cursor.execute(
            "CALL place_order(%s, %s, %s, %s)",
            (
                data['customerId'],
                data['phoneId'],
                data['quantity'],
                data['unitPrice']
            )
        )
        conn.commit()
        
        return jsonify({"message": "订单创建成功"}), 201
    except Exception as e:
        conn.rollback()
        return jsonify({"message": f"创建订单失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)
