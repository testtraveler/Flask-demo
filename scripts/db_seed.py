import mysql.connector
import random
import string
import datetime
import uuid

# 数据库连接配置
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'qhuJ123',  # 替换为你的数据库密码
    'database': 'elderly_care_service'
}

# 连接到数据库
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor()

def clear_tables():
    # 删除依赖 user_roles 的子表数据
    cursor.execute("DELETE FROM users")
    cursor.execute("DELETE FROM companions")
    cursor.execute("DELETE FROM pets")
    cursor.execute("DELETE FROM device_registry")
    cursor.execute("DELETE FROM service_orders")
    cursor.execute("DELETE FROM locations")
    cursor.execute("DELETE FROM health_metrics")
    cursor.execute("DELETE FROM alerts")
    cursor.execute("DELETE FROM feedbacks")
    cursor.execute("DELETE FROM companion_skills")

    # 删除基础表数据
    cursor.execute("DELETE FROM user_roles")
    cursor.execute("DELETE FROM service_types")
    cursor.execute("DELETE FROM order_statuses")

    conn.commit()

# 生成随机字符串
def random_string(length):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

# 生成随机手机号
def random_phone():
    return '1' + ''.join(random.choices(string.digits, k=10))

def random_datetime():
    random.seed(random.randint(1,1000000))
    # 随机生成年份（例如：2000-2025）
    year = random.randint(2000, 2025)
    
    # 随机生成月份（1-12）
    month = random.randint(1, 12)
    
    # 随机生成日期（1-28，避免闰月问题）
    day = random.randint(1, 28)
    
    # 随机生成小时（0-23）
    hour = random.randint(0, 23)
    
    # 随机生成分钟（0-59）
    minute = random.randint(0, 59)
    
    # 随机生成秒（0-59）
    second = random.randint(0, 59)
    
    # 构造日期时间对象
    return datetime.datetime(year, month, day, hour, minute, second)

# 插入基础字典表数据
def insert_base_data():
    # 插入用户角色
    roles = ['老人', '家属', '陪伴者']
    for role in roles:
        cursor.execute("INSERT INTO user_roles (role_name) VALUES (%s)", (role,))
    conn.commit()

    # 插入服务类型
    services = [
        ('陪伴服务', '提供日常陪伴服务'),
        ('医疗协助', '协助老人就医'),
        ('家务帮助', '帮助老人做家务'),
        ('心理辅导', '提供心理辅导服务')
    ]
    for name, description in services:
        cursor.execute("INSERT INTO service_types (name, description) VALUES (%s, %s)", (name, description))
    conn.commit()

    # 插入订单状态
    statuses = ['pending', 'matched', 'in_progress', 'completed']
    for status in statuses:
        cursor.execute("INSERT INTO order_statuses (status) VALUES (%s)", (status,))
    conn.commit()

# 插入用户主表数据
def insert_users():
    user_roles = ['老人', '家属', '陪伴者']
    for _ in range(50):  # 插入50个用户
        user_id = str(uuid.uuid4())
        phone_number = random_phone()
        password_hash = random_string(64)  # 模拟密码哈希
        full_name = random_string(10)
        user_role = random.choice(user_roles)
        cursor.execute("SELECT id FROM user_roles WHERE role_name = %s", (user_role,))
        user_role_id = cursor.fetchone()[0]
        cursor.execute("""
            INSERT INTO users (id, phone_number, password_hash, full_name, user_role_id, is_verified)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, phone_number, password_hash, full_name, user_role_id, random.choice([True, False])))
    conn.commit()

# 插入陪伴者信息表数据
def insert_companions():
    cursor.execute("SELECT id FROM users WHERE user_role_id = (SELECT id FROM user_roles WHERE role_name = '陪伴者')")
    companion_users = cursor.fetchall()
    for user_id in companion_users:
        cursor.execute("""
            INSERT INTO companions (user_id, certification_id, service_count, avg_rating)
            VALUES (%s, %s, %s, %s)
        """, (user_id[0], random_string(50), random.randint(0, 100), round(random.uniform(0, 5), 2)))
    conn.commit()

# 插入宠物信息表数据
def insert_pets():
    cursor.execute("SELECT id FROM users WHERE user_role_id = (SELECT id FROM user_roles WHERE role_name = '老人')")
    owner_users = cursor.fetchall()
    for owner_id in owner_users:
        if random.random() < 0.5:  # 50% 的老人有宠物
            pet_id = str(uuid.uuid4())
            pet_name = random_string(10)
            pet_type = random.choice(['猫', '狗', '兔子', '鸟'])
            special_notes = random_string(50)
            cursor.execute("""
                INSERT INTO pets (id, owner_id, name, pet_type, special_notes)
                VALUES (%s, %s, %s, %s, %s)
            """, (pet_id, owner_id[0], pet_name, pet_type, special_notes))
    conn.commit()

def random_mac_address():
    return ':'.join([''.join(random.choices(string.hexdigits.upper(), k=2)) for _ in range(6)])

# 插入设备注册表数据
def insert_devices():
    cursor.execute("SELECT id FROM users")
    users = cursor.fetchall()
    for user_id in users:
        device_id = str(uuid.uuid4())
        device_type = random.choice(['watch', 'phone', 'bracelet'])
        mac_address = random_mac_address()
        last_active = random_datetime()
        cursor.execute("""
            INSERT INTO device_registry (id, user_id, device_type, mac_address, last_active)
            VALUES (%s, %s, %s, %s, %s)
        """, (device_id, user_id[0], device_type, mac_address, last_active))
    conn.commit()

# 插入服务订单表数据
def insert_service_orders():
    cursor.execute("SELECT id FROM users WHERE user_role_id = (SELECT id FROM user_roles WHERE role_name = '老人')")
    customer_users = cursor.fetchall()
    cursor.execute("SELECT id FROM users WHERE user_role_id = (SELECT id FROM user_roles WHERE role_name = '陪伴者')")
    companion_users = cursor.fetchall()
    cursor.execute("SELECT id FROM service_types")
    service_types = cursor.fetchall()
    cursor.execute("SELECT id FROM order_statuses")
    order_statuses = cursor.fetchall()
    for _ in range(100):  # 插入100个订单
        customer_id = random.choice(customer_users)[0]
        companion_id = random.choice(companion_users)[0] if random.random() < 0.8 else None
        service_type_id = random.choice(service_types)[0]
        order_status_id = random.choice(order_statuses)[0]
        scheduled_time = random_datetime()
        duration_minutes = random.randint(30, 180)
        address = random_string(100)
        cursor.execute("""
            INSERT INTO service_orders (id, customer_id, companion_id, service_type_id, scheduled_time, duration_minutes, address, order_status_id)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """, (str(uuid.uuid4()), customer_id, companion_id, service_type_id, scheduled_time, duration_minutes, address, order_status_id))
    conn.commit()

# 插入实时位置表数据
def insert_locations():
    cursor.execute("SELECT id FROM users")
    users = cursor.fetchall()
    cursor.execute("SELECT id FROM service_orders")
    orders = cursor.fetchall()
    for _ in range(200):  # 插入200个位置记录
        user_id = random.choice(users)[0]
        order_id = random.choice(orders)[0] if random.random() < 0.5 else None
        latitude = round(random.uniform(-90, 90), 6)
        longitude = round(random.uniform(-180, 180), 6)
        recorded_at = random_datetime()
        cursor.execute("""
            INSERT INTO locations (user_id, order_id, latitude, longitude, recorded_at)
            VALUES (%s, %s, %s, %s, %s)
        """, (user_id, order_id, latitude, longitude, recorded_at))
    conn.commit()

# 插入健康监测表数据
def insert_health_metrics():
    cursor.execute("SELECT id FROM users WHERE user_role_id = (SELECT id FROM user_roles WHERE role_name = '老人')")
    users = cursor.fetchall()
    cursor.execute("SELECT id FROM device_registry")
    devices = cursor.fetchall()
    for _ in range(200):  # 插入200条健康记录
        user_id = random.choice(users)[0]
        device_id = random.choice(devices)[0]
        heart_rate = random.randint(60, 120)
        blood_pressure = f"{random.randint(90, 140)}/{random.randint(60, 90)}"
        fall_detected = random.choice([True, False])
        recorded_at = random_datetime()
        cursor.execute("""
            INSERT INTO health_metrics (user_id, device_id, heart_rate, blood_pressure, fall_detected, recorded_at)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, device_id, heart_rate, blood_pressure, fall_detected, recorded_at))
    conn.commit()

# 插入告警事件表数据
def insert_alerts():
    cursor.execute("SELECT id FROM users")
    users = cursor.fetchall()
    cursor.execute("SELECT id FROM service_orders")
    orders = cursor.fetchall()
    alert_types = ['health', 'geo', 'service']
    for _ in range(100):  # 插入100条告警记录
        user_id = random.choice(users)[0]
        order_id = random.choice(orders)[0] if random.random() < 0.5 else None
        alert_type = random.choice(alert_types)
        message = random_string(100)
        severity = random.randint(1, 3)
        triggered_at = random_datetime()
        resolved_at = triggered_at + datetime.timedelta(hours=random.randint(1, 24)) if random.random() < 0.8 else None
        cursor.execute("""
            INSERT INTO alerts (user_id, order_id, alert_type, message, severity, triggered_at, resolved_at)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (user_id, order_id, alert_type, message, severity, triggered_at, resolved_at))
    conn.commit()

# 插入服务反馈表数据
def insert_feedbacks():
    cursor.execute("SELECT id FROM service_orders")
    orders = cursor.fetchall()
    for order_id in orders:
        rating = random.randint(1, 5)
        comment = random_string(200)
        cursor.execute("""
            INSERT INTO feedbacks (order_id, rating, comment)
            VALUES (%s, %s, %s)
        """, (order_id[0], rating, comment))
    conn.commit()

# 插入陪伴者技能表数据
def insert_companion_skills():
    cursor.execute("SELECT user_id FROM companions")
    companions = cursor.fetchall()
    cursor.execute("SELECT id FROM service_types")
    service_types = cursor.fetchall()
    for companion_id in companions:
        for service_type_id in service_types:
            proficiency_level = random.randint(1, 5)
            cursor.execute("""
                INSERT INTO companion_skills (companion_id, service_type_id, proficiency_level)
                VALUES (%s, %s, %s)
            """, (companion_id[0], service_type_id[0], proficiency_level))
    conn.commit()

# 主程序
def main():
    clear_tables()  # 清理现有数据
    insert_base_data()
    insert_users()
    insert_companions()
    insert_pets()
    insert_devices()
    insert_service_orders()
    insert_locations()
    insert_health_metrics()
    insert_alerts()
    insert_feedbacks()
    insert_companion_skills()
    print("数据插入完成！")


if __name__ == "__main__":
    try:
        main()
    finally:
        cursor.close()
        conn.close()