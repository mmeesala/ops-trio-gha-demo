from app.predict import predict
def test_high_risk():
    assert predict(age=25, income_k=30, tenure_yrs=0)["risk"] == "high"
def test_low_risk():
    assert predict(age=55, income_k=130, tenure_yrs=12)["risk"] == "low"
def test_probability_range():
    assert 0 <= predict(40, 80, 5)["churn_probability"] <= 1
