import sys
from flask import Blueprint, render_template, jsonify, request, redirect, url_for
from flask_login import login_required, current_user
from models import VegetableData
from utils.data_analysis import analyze_vegetable_data
import pandas as pd
import subprocess
import os
import threading

main_bp = Blueprint("main", __name__)  # 创建主页面蓝图


# 后台运行爬虫获取最新数据
def run_spider():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    spider_path = os.path.join(base_dir, "spider.py")

    subprocess.run([sys.executable, spider_path])


# 展示dashboard页面
@main_bp.route("/")
@login_required
def dashboard():
    return render_template("dashboard.html", user=current_user)


# 展示数据分析页面
@main_bp.route("/analysis")
@login_required
def analysis():
    return render_template("analysis.html")


# API：获取每页蔬菜数据，查询数据，对数据排序
@main_bp.route("/api/vegetable-data")
@login_required
def get_data():
    page = request.args.get("page", 1, type=int)
    name = request.args.get("name", "")
    category = request.args.get("category", "")

    query = VegetableData.query

    if name:
        query = query.filter(VegetableData.name.like(f"%{name}%"))

    if category:
        query = query.filter(VegetableData.level1 == category)

    query = query.order_by(VegetableData.date.desc())

    pagination = query.paginate(page=page, per_page=20, error_out=False)

    return jsonify({

        "items": [i.to_dict() for i in pagination.items],

        "total": pagination.total,

        "page": pagination.page,

        "pages": pagination.pages

    })


# API：数据分析，调用data_analysis文件中的analyze_vegetable_data函数对数据进行分析
@main_bp.route("/api/analysis/results")
@login_required
def analysis_api():

    # 从数据库读取全部数据
    data = VegetableData.query.all()

    # 转换为DataFrame
    df = pd.DataFrame([{

        "name": i.name,
        "min_price": i.min_price,
        "avg_price": i.avg_price,
        "max_price": i.max_price,
        "date": i.date,
        "level1": i.level1,
        "level2": i.level2

    } for i in data])

    # 数据分析
    result = analyze_vegetable_data(df)

    return jsonify(result)


# 更新数据（后台运行爬虫）
@main_bp.route("/update-data")
@login_required
def update_data():
    thread = threading.Thread(target=run_spider)
    thread.start()

    return redirect(url_for("main.dashboard"))
