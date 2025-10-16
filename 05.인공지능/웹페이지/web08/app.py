from flask import Flask, render_template, request, send_file
import pandas as pd
import pmdarima as pm
import FinanceDataReader as fdr
from io import BytesIO 
import matplotlib.pyplot as plt
plt.rc('font', family='Malgun Gothic')
plt.rc('axes', unicode_minus=False)
plt.switch_backend('agg')

app = Flask(__name__, template_folder='temp', static_folder='static')

@app.route('/data')
def data():
    code = request.args['code']
    start = request.args['start']
    end = request.args['end']
    df = getData(code, start, end)
    df.to_csv('data/마이/test1.csv', index=False)
    return 'success'

@app.route('/data1')
def data1():
    page = int(request.args['page'])
    size = int(request.args['size'])
    s = (page-1) *size #0, 5, 10
    e = (page*size) #5, 10, 15
    df = pd.read_csv('data/마이/test1.csv')
    total = len(df)
    df = df[s:e]
    table = df.to_html(classes='table table-striped table-hover', index=False)
    data = {'table':table, 'total':total}
    return data

def getData(code, start, end):
    code = request.args['code']
    start = request.args['start']
    end = request.args['end']
    df = fdr.DataReader(code, start, end)
    return df

@app.route('/img1')
def img1():
    code = request.args['code']
    start = request.args['start']
    end = request.args['end']
    df = getData(code, start, end)
    df['year'] = df.index.year
    df['month'] = df.index.month
    group = df.groupby(['year', 'month'])[['Close', 'Volume']].mean()
    group.reset_index(inplace=True)
    plt.figure(figsize=(10, 4))
    plt.plot(group.index, group['Close'], marker='o')
    xticks = [x for x in group.index]
    plt.xticks(xticks, [f'{group.loc[idx, "year"]}-{group.loc[idx, "month"]}' for idx in xticks], rotation=45)

    img = BytesIO()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')

@app.route('/img2')
def img2():
    code = request.args['code']
    start = request.args['start']
    end = request.args['end']
    df = getData(code, start, end)
    df['year'] = df.index.year
    df['month'] = df.index.month
    group = df.groupby(['year', 'month'])[['Close', 'Volume']].mean()
    group.reset_index(inplace=True)
    plt.figure(figsize=(10, 4))
    plt.bar(group.index, group['Volume'])
    xticks = [x for x in group.index]
    plt.xticks(xticks, [f'{group.loc[idx, "year"]}-{group.loc[idx, "month"]}' for idx in xticks], rotation=45)
    plt.show()

    img = BytesIO()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')

@app.route('/img3')
def img3():
    code = request.args['code']
    start = request.args['start']
    end = request.args['end']
    df = getData(code, start, end)
    y_train= df['Close']
    model = pm.auto_arima(
        y_train, d=1, start_p=0, max_p=3, start_q=0, max_q=3, m=1, seasonal=False, trace=True
    )
    model.fit(y_train)
    pred = []
    for y in y_train:
        y_pred, conf = model.predict(n_preiods=1, return_conf_int=True)
        pred.append(y_pred.tolist()[0])
        model.update(y)
    df= pd.DataFrame(y_train)
    df['예측'] = pred
    df['year'] = df.index.year
    df['month'] = df.index.month
    group = df.groupby(['year', 'month'])[['Close']].mean()
    group.reset_index(inplace=True)
    plt.figure(figsize=(10, 4))
    plt.plot(group.index, group['Close'], marker='o')
    xticks = [x for x in group.index]
    plt.xticks(xticks, [f'{group.loc[idx, "year"]}-{group.loc[idx, "month"]}' for idx in xticks], rotation=45)

    img = BytesIO()
    plt.savefig(img, format='png')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')

@app.route('/')
def index():
    return render_template('index.html', pageName='home.html', title='주가 예측')

if __name__=='__main__':
    app.run(port=5000, debug=True)