import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or "vegetable-secret"

    SQLALCHEMY_DATABASE_URI = "mysql+pymysql://root:Hrt1314ahs#@localhost/mydata?charset=utf8mb4"

    SQLALCHEMY_TRACK_MODIFICATIONS = False      # 设置是否开启动态追踪
