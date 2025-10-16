from flask import Blueprint, render_template, send_file
import matplotlib.pyplot as plt
from io import BytesIO
import pandas as pd
plt.rc('font', family = 'Malgun Gothic')
plt.rc('axes', unicode_minus = False)
plt.switch_backend('agg')

bp = Blueprint('visual', __name__, url_prefix='/visual')

df = pd.read_csv("data/일자별 서울시 평균 대기환경 정보 2020-2024년.csv")
df['측정일시'] = pd.to_datetime(df['측정일시'], format="%Y%m%d")
x = df.index

@bp.route('/')
def visual():
    return render_template('index.html', pageName='visual.html', title='기간별 대기농도')

@bp.route('/graph1')
def graph1():
    fig, axs = plt.subplots(2, 2, figsize=(15, 10))
    fig.suptitle('일별 대기정보(2020~2024년)', size=20)
    axs1 = axs[0, 0]
    axs1.set_title('일별 이산화질소농도', size=15)
    axs1.plot(x, df['이산화질소농도(ppm)'], label='이산화질소농도(ppm)', marker='.', lw=0.7, ms=3, markeredgecolor="#756AA8")
    axs1.set_xlabel('측정일시')
    axs1.legend()

    axs2 = axs[0, 1]
    axs2.set_title('일별 오존농도', size=15)
    axs2.plot(x, df['오존농도(ppm)'], label='오존농도(ppm)', marker='.', lw=0.7, ms=3, c='y', markeredgecolor="#68653A")
    axs2.set_xlabel('측정일시')
    axs2.legend()

    axs3 = axs[1, 0]
    axs3.set_title('일별 일산화탄소농도', size=15)
    axs3.plot(x, df['일산화탄소농도(ppm)'], label='일산화탄소농도(ppm)', marker='.', lw=0.7, ms=3, c='g', markeredgecolor="#2F5E4A")
    axs3.set_xlabel('측정일시')
    axs3.legend()

    axs4 = axs[1, 1]
    axs4.set_title('아황산가스농도', size=15)
    axs4.plot(x, df['아황산가스농도(ppm)'], label='아황산가스농도(ppm)', marker='.', lw=0.7, ms=3, c="#D8871E", markeredgecolor="#5E3602DC")
    axs4.set_xlabel('측정일시')
    axs4.legend()

    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')


@bp.route('/graph2')
def graph2():
    plt.figure(figsize=(11, 6))
    plt.title('서울시 미세먼지 농도(2020~2024년)', size=15)
    plt.plot(x, df['미세먼지농도(㎍/㎥)'], label='미세먼지농도(㎍/㎥)',marker='.', lw=0.7, ms=3)
    plt.axhline(y=30, color='green', linestyle='-', label='보통(31~80)(㎍/㎥)')
    plt.axhline(y=80, color="#E4B022", linestyle='-', label='나쁨(81~150)(㎍/㎥)')
    plt.axhline(y=150, color='red', linestyle='-', label='매우나쁨(151이상)(㎍/㎥)')
    mask = df['미세먼지농도(㎍/㎥)'] > 80
    plt.scatter(x[mask], df['미세먼지농도(㎍/㎥)'][mask], color='#E4B022', marker='o', s=20)
    mask = df['미세먼지농도(㎍/㎥)'] > 150
    plt.scatter(x[mask], df['미세먼지농도(㎍/㎥)'][mask], color='red', marker='o', s=20)
    plt.legend()

    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')


@bp.route('/graph3')
def graph3():
    plt.figure(figsize=(11, 6))
    plt.title('서울시 초미세먼지 농도(2020~2024년)', size=15)
    plt.plot(x, df['초미세먼지농도(㎍/㎥)'], label='초미세먼지농도(㎍/㎥)',marker='.', lw=0.7, ms=3)
    plt.axhline(y=15, color='green', linestyle='-', label='보통(16~50)(㎍/㎥)')
    plt.axhline(y=50, color="#E4B022", linestyle='-', label='나쁨(51~100)(㎍/㎥)')
    plt.axhline(y=100, color='red', linestyle='-', label='매우나쁨(101이상)(㎍/㎥)')
    mask = df['초미세먼지농도(㎍/㎥)'] > 50
    plt.scatter(x[mask], df['초미세먼지농도(㎍/㎥)'][mask], color='#E4B022', marker='o', s=20)
    mask = df['초미세먼지농도(㎍/㎥)'] > 100
    plt.scatter(x[mask], df['초미세먼지농도(㎍/㎥)'][mask], color='red', marker='o', s=20)
    plt.legend()

    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')