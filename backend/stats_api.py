from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from db import get_db_connection, release_db_connection

stats_api = Blueprint('stats_api', __name__)

@stats_api.route('/api/stats/brand-sales', methods=['GET'])
@jwt_required()
def get_brand_sales_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT b.brandname, SUM(od.quantity) as totalsold, SUM(od.quantity * od.unitprice) as totalrevenue
            FROM orderdetail od
            JOIN phone p ON od.phoneid = p.phoneid
            JOIN brand b ON p.brandid = b.brandid
            GROUP BY b.brandname
            ORDER BY totalrevenue DESC
        """)
        rows = cursor.fetchall()
        
        stats = []
        for row in rows:
            stats.append({
                'brandName': row[0],
                'totalSold': row[1],
                'totalRevenue': float(row[2])
            })
        
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({"message": f"获取品牌销售统计失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@stats_api.route('/api/stats/monthly-sales', methods=['GET'])
@jwt_required()
def get_monthly_sales_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                EXTRACT(YEAR FROM o.orderdate) as year,
                EXTRACT(MONTH FROM o.orderdate) as month,
                COUNT(DISTINCT o.orderid) as ordercount,
                SUM(o.totalamount) as totalsales
            FROM salesorder o
            GROUP BY EXTRACT(YEAR FROM o.orderdate), EXTRACT(MONTH FROM o.orderdate)
            ORDER BY year DESC, month DESC
        """)
        rows = cursor.fetchall()
        
        stats = []
        for row in rows:
            stats.append({
                'year': int(row[0]),
                'month': int(row[1]),
                'orderCount': row[2],
                'totalSales': float(row[3])
            })
        
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({"message": f"获取月度销售统计失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@stats_api.route('/api/stats/top-phones', methods=['GET'])
@jwt_required()
def get_top_phones_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            SELECT 
                p.model,
                b.brandname,
                SUM(od.quantity) as totalsold,
                SUM(od.quantity * od.unitprice) as totalrevenue
            FROM orderdetail od
            JOIN phone p ON od.phoneid = p.phoneid
            JOIN brand b ON p.brandid = b.brandid
            GROUP BY p.model, b.brandname
            ORDER BY totalsold DESC
            LIMIT 10
        """)
        rows = cursor.fetchall()
        
        stats = []
        for row in rows:
            stats.append({
                'model': row[0],
                'brandName': row[1],
                'totalSold': row[2],
                'totalRevenue': float(row[3])
            })
        
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({"message": f"获取热销手机统计失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)

@stats_api.route('/api/stats/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_stats():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        stats = {}
        
        # 总销售额
        cursor.execute("SELECT SUM(totalamount) FROM salesorder")
        stats['totalSales'] = float(cursor.fetchone()[0] or 0)
        
        # 总订单数
        cursor.execute("SELECT COUNT(*) FROM salesorder")
        stats['totalOrders'] = cursor.fetchone()[0]
        
        # 总客户数
        cursor.execute("SELECT COUNT(*) FROM customer")
        stats['totalCustomers'] = cursor.fetchone()[0]
        
        # VIP客户数
        cursor.execute("SELECT COUNT(*) FROM customer WHERE isvip = TRUE")
        stats['vipCustomers'] = cursor.fetchone()[0]
        
        # 总手机数量
        cursor.execute("SELECT COUNT(*) FROM phone")
        stats['totalPhones'] = cursor.fetchone()[0]
        
        # 总品牌数量
        cursor.execute("SELECT COUNT(*) FROM brand")
        stats['totalBrands'] = cursor.fetchone()[0]
        
        # 平均订单金额
        cursor.execute("SELECT AVG(totalamount) FROM salesorder")
        stats['avgOrderAmount'] = float(cursor.fetchone()[0] or 0)
        
        return jsonify(stats), 200
    except Exception as e:
        return jsonify({"message": f"获取仪表盘统计失败: {str(e)}"}), 500
    finally:
        cursor.close()
        release_db_connection(conn)
