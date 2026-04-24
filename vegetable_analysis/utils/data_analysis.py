import pandas as pd


def analyze_vegetable_data(df):

    # 日期转换
    df["date"] = pd.to_datetime(df["date"])

    # ======================
    # 1 水菜蔬菜种类分布
    # ======================

    veg_dist = (
        df["name"]
        .value_counts()
        .reset_index()
    )

    veg_dist.columns = ["name", "value"]

    veg_dist["value"] = veg_dist["value"].astype(int)

    veg_dist = veg_dist.to_dict("records")


    # ======================
    # 2 每日蔬菜价格分布
    # ======================

    daily_price = []

    for date, group in df.groupby(df["date"].dt.strftime("%Y-%m-%d")):

        for _, row in group.iterrows():

            daily_price.append({

                "date": str(date),

                "name": str(row["name"]),

                "price": float(row["avg_price"])

            })


    # ======================
    # 3 每日前5
    # ======================

    daily_top5 = []

    for date, group in df.groupby(df["date"].dt.strftime("%Y-%m-%d")):

        top5 = group.sort_values("avg_price", ascending=False).head(5)

        for _, row in top5.iterrows():

            daily_top5.append({

                "date": str(date),

                "name": str(row["name"]),

                "price": float(row["avg_price"])

            })


    # ======================
    # 4 每日后5
    # ======================

    daily_bottom5 = []

    for date, group in df.groupby(df["date"].dt.strftime("%Y-%m-%d")):

        bottom5 = group.sort_values("avg_price").head(5)

        for _, row in bottom5.iterrows():

            daily_bottom5.append({

                "date": str(date),

                "name": str(row["name"]),

                "price": float(row["avg_price"])

            })


    # ======================
    # 5 蔬菜年度价格趋势
    # ======================

    df["year"] = df["date"].dt.year

    vegetable_trend = []

    for (name, year), group in df.groupby(["name", "year"]):

        trend = group.sort_values("date")

        vegetable_trend.append({

            "name": str(name),

            "year": int(year),

            "dates": trend["date"].dt.strftime("%Y-%m-%d").tolist(),

            "prices": [float(i) for i in trend["avg_price"].tolist()]

        })


    # ======================
    # 筛选列表
    # ======================

    vegetable_list = [str(i) for i in sorted(df["name"].unique())]

    year_list = [int(i) for i in sorted(df["year"].unique())]

    date_list = [str(i) for i in sorted(df["date"].dt.strftime("%Y-%m-%d").unique())]


    # ======================
    # 返回
    # ======================

    return {

        "water_type_distribution": veg_dist,

        "daily_price": daily_price,

        "daily_top5": daily_top5,

        "daily_bottom5": daily_bottom5,

        "vegetable_trend": vegetable_trend,

        "vegetable_list": vegetable_list,

        "year_list": year_list,

        "date_list": date_list

    }