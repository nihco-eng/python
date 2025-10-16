from flask import Blueprint, render_template, request, send_file
import matplotlib.pyplot as plt
from io import BytesIO
import pandas as pd
plt.rc('font', family = 'Malgun Gothic')
plt.rc('axes', unicode_minus = False)
plt.switch_backend('agg')

bp = Blueprint('multi', __name__, url_prefix='/multi')

#다중선형회귀
@bp.route('/')
def multi():
    return render_template('index.html', pageName='multi.html', title='다중선형회귀')

#다중선형회귀 모델 생성
def model_multi():
    dataset = pd.read_csv('data/일자별 서울시 평균 대기환경 정보 2020-2024년.csv')
    dataset = dataset.drop(['측정일시', '오존농도(ppm)'], axis=1)
    dataset = dataset[['이산화질소농도(ppm)', '일산화탄소농도(ppm)', '아황산가스농도(ppm)', '초미세먼지농도(㎍/㎥)', '미세먼지농도(㎍/㎥)']]
    X = dataset.iloc[:, :-1].values
    y = dataset.iloc[:, -1].values
    from sklearn.model_selection import train_test_split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=0)
    from sklearn.linear_model import LinearRegression
    reg = LinearRegression()
    reg.fit(X_train, y_train)
    return reg

reg = model_multi()

#다중선형회귀 페이지출력
@bp.route('/predict')
def predict():
    NO2 = float(request.args['NO2'])
    CO = float(request.args['CO'])
    SO2 = float(request.args['SO2'])
    PM25 = float(request.args['PM25'])
    model = model_multi()
    pred = model.predict([[NO2, CO, SO2, PM25]])
    return f'{pred[0]:.2f}'


@bp.route('/graph')
def graph():
    x=['이산화질소농도', '일산화탄소농도', '아황산가스농도', '초미세먼지농도'] 
    y=[reg.coef_[0], reg.coef_[1], reg.coef_[2], reg.coef_[3]]
    plt.figure(figsize=(10, 3))
    plt.title('종속변수에 대한 독립변수의 기울기')
    plt.plot(x, y, marker='o')
    plt.grid(True, ls='--')

    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')

