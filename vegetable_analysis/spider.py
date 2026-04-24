"""
数据爬虫模块
该文件负责从北京新发地农产品价格网站爬取蔬菜中水菜价格数据。
主要功能包括：
向网站接口发送 POST 请求获取价格数据
解析返回的 JSON 数据
提取蔬菜名称、分类、价格、单位、发布日期等信息
将数据整理为 DataFrame
将数据保存至 MySQL 数据库
主要爬取字段包括：
一级分类
二级分类
品名
最低价
平均价
最高价
单位
发布日期
爬虫通过分页方式获取数据，并批量插入数据库。
"""
import requests
import pandas as pd
import time
from datetime import datetime
import pymysql
from sqlalchemy import create_engine

url = "http://www.xinfadi.com.cn/getPriceData.html"

headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}   # 用于模拟浏览器访问，避免被服务器拒绝。


# 配置连接信息
MYSQL_USER = "root"  # 你的 MySQL 用户名
MYSQL_PASSWORD = "Hrt1314ahs#"  # 你的 MySQL 密码
MYSQL_HOST = "localhost"  # 一般不改
MYSQL_PORT = 3306  # 一般不改
MYSQL_DB = "mydata"  # 你的数据库名（数据demo_dashuju所在的库）


# 创建 MySQL 连接引擎
engine = create_engine(f"mysql+pymysql://{MYSQL_USER}:{MYSQL_PASSWORD}@{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}?charset=utf8mb4")


# 获取最新数据
def get_latest_date():
    conn = pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        charset="utf8mb4"
    )

    cursor = conn.cursor()

    cursor.execute("SELECT MAX(发布日期) FROM demo_dashuju")

    result = cursor.fetchone()

    cursor.close()
    conn.close()

    return result[0]


# 爬取单页
def get_page(page):
    data = {
        "limit": 20,
        "current": page,
        "prodPcatid": "1186",  # 蔬菜
        "prodCatid": "1199"  # 水菜
    }
    response = requests.post(url, headers=headers, data=data)
    response.encoding = "utf-8"
    return response.json()


# 循环爬取全部数据
def get_all_data():

    latest_date = get_latest_date()

    print("数据库最新日期:", latest_date)

    all_data = []

    total_pages = 50   # 不需要790页

    for page in range(1, total_pages + 1):

        print(f"正在爬取第 {page} 页")

        data = get_page(page)

        if not data["list"]:
            break

        for item in data["list"]:

            pub_date = datetime.strptime(item["pubDate"], "%Y-%m-%d %H:%M:%S").date()

            # 如果数据已经存在，停止爬取
            if latest_date and pub_date <= latest_date:
                print("发现旧数据，停止爬取")
                return all_data

            record = {
                "一级分类": item["prodCat"],
                "二级分类": item["prodPcat"],
                "品名": item["prodName"],
                "最低价": float(item["lowPrice"]),
                "平均价": float(item["avgPrice"]),
                "最高价": float(item["highPrice"]),
                "单位": item["unitInfo"],
                "发布日期": pub_date
            }

            all_data.append(record)

        time.sleep(0.5)

    return all_data


# 保存到 MySQL
def save_to_mysql(data):

    if not data:
        print("没有新数据")
        return

    df = pd.DataFrame(data)

    conn = pymysql.connect(
        host=MYSQL_HOST,
        user=MYSQL_USER,
        password=MYSQL_PASSWORD,
        database=MYSQL_DB,
        charset="utf8mb4"
    )

    cursor = conn.cursor()

    sql = """
    INSERT INTO demo_dashuju
    (一级分类, 二级分类, 品名, 最低价, 平均价, 最高价, 单位, 发布日期)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """

    values = [tuple(row) for row in df.values]

    cursor.executemany(sql, values)     # 批量插入数据

    conn.commit()

    cursor.close()
    conn.close()

    print("新增数据:", len(values))


# 主程序
if __name__ == "__main__":
    print("开始爬取水菜数据...")
    data = get_all_data()
    save_to_mysql(data)
    print("🎉 全部任务完成！")
