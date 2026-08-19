def compute_growth(df, year1, year2):
    revenue_year1 = df.loc[df["year"] == year1, "revenue"].values[0]
    revenue_year2 = df.loc[df["year"] == year2, "revenue"].values[0]

    growth = ((revenue_year2 - revenue_year1) / revenue_year1) * 100
    return round(growth, 2)