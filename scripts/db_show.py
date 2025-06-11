import mysql.connector
import logging
import os

# 确保日志目录存在
if not os.path.exists("logs"):
    os.makedirs("logs",exist_ok=True)

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("logs/db_show.log"),  # 将日志写入文件
        logging.StreamHandler()  # 同时输出到控制台
    ]
)

logger = logging.getLogger(__name__)

# 数据库连接配置
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'qhuJ123',  # 替换为你的数据库密码
    'database': 'elderly_care_service'
}

# 连接到数据库
conn = mysql.connector.connect(**db_config)
cursor = conn.cursor(dictionary=True)  # 使用字典格式返回查询结果

# 查询并记录表内的信息
def log_table_data(table_name):
    try:
        cursor.execute(f"SELECT * FROM {table_name}")
        rows = cursor.fetchall()
        if rows:
            logger.info(f"表 {table_name} 的内容:")
            for row in rows:
                logger.info(row)
        else:
            logger.info(f"表 {table_name} 没有数据。")
    except mysql.connector.Error as err:
        logger.error(f"查询表 {table_name} 时出错: {err}")

# 主函数
def main():
    tables = [
        "user_roles",
        "service_types",
        "order_statuses",
        "users",
        "companions",
        "pets",
        "device_registry",
        "service_orders",
        "locations",
        "health_metrics",
        "alerts",
        "feedbacks",
        "companion_skills"
    ]

    for table in tables:
        log_table_data(table)

    logger.info("所有表的信息已记录到日志文件。")

if __name__ == "__main__":
    try:
        main()
    finally:
        cursor.close()
        conn.close()