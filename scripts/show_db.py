from sqlalchemy import create_engine, MetaData

# 替换为你的数据库连接字符串
DATABASE_URI = "mysql+mysqlconnector://root:qhuJ123@localhost/elderly_care_service"

engine = create_engine(DATABASE_URI)
metadata = MetaData()
metadata.reflect(bind=engine)

for table_name, table in metadata.tables.items():
    print(f"Table: {table_name}")
    for column in table.columns:
        print(f"  {column.name}: {column.type}")
    print()