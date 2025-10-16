from flask import Blueprint, render_template, send_file, request
import matplotlib.pyplot as plt
from io import BytesIO
import pandas as pd
import torch
import numpy as np
from LS import createLSTM 
plt.rc('font', family = 'Malgun Gothic')
plt.rc('axes', unicode_minus = False)

bp = Blueprint('LSTM', __name__, url_prefix='/LSTM')

model, train_hist, val_hist = createLSTM()

dataset = pd.read_csv('data/일자별 서울시 평균 대기환경 정보 2020-2024년.csv')
dataset.drop(['이산화질소농도(ppm)', '오존농도(ppm)', '일산화탄소농도(ppm)', '아황산가스농도(ppm)', '초미세먼지농도(㎍/㎥)'], axis=1, inplace=True)
dataset['측정일시'] = pd.to_datetime(dataset['측정일시'], format="%Y%m%d")
dataset.set_index('측정일시', inplace=True)
dataset.index.name = None

def create_sequences(data, seq_length):
    xs = []
    ys = []
    for i in range(len(data)-seq_length):
        x = data.iloc[i:(i+seq_length)]
        y = data.iloc[i+seq_length]
        xs.append(x)
        ys.append(y)
    return np.array(xs), np.array(ys)
seq_length = 5
X, y = create_sequences(dataset, seq_length)

train_size = int(1822 * 0.8)
if train_size%2 != 0 :
    train_size = train_size + 1
    X_train, y_train = X[:train_size], y[:train_size]
    X_test, y_test = X[train_size+182:], y[train_size+182:]

MIN = X_train.min()
MAX = X_train.max()

def MinMaxScale(array, min, max):
    return (array - min) / (max - min)

X_test = MinMaxScale(X_test, MIN, MAX)
y_test = MinMaxScale(y_test, MIN, MAX)

def cvt_Tensor(array):
    return torch.from_numpy(array).float()

X_test = cvt_Tensor(X_test)
y_test = cvt_Tensor(y_test)


@bp.route('/')
def LSTM():
    return render_template('index.html', pageName='LSTM.html', title='LSTM')

@bp.route('/graph1')
def graph1():
    plt.plot(train_hist, label="Training loss")
    plt.plot(val_hist, label="Val loss")
    plt.legend()

    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')


@bp.route('/graph2')
def graph2():
    pred_dataset = X_test

    with torch.no_grad():
        y_preds = []
        for _ in range(len(pred_dataset)):
            model.reset_hidden_state()
            y_test_pred = model(torch.unsqueeze(pred_dataset[_], 0))
            pred = torch.flatten(y_test_pred).item()
     
            y_preds.append(pred)
    plt.plot(dataset.index[-len(y_test):], np.array(y_test)*(MAX-MIN)+MIN, label='실제')
    plt.plot(dataset.index[-len(y_preds):], np.array(y_preds)*(MAX-MIN)+MIN, label='예측')
    plt.xticks(rotation=45)
    plt.legend()

    img = BytesIO()
    plt.savefig(img, format='png', bbox_inches='tight')
    plt.close()
    img.seek(0)
    return send_file(img, mimetype='image/png')


@bp.route('/predict')
def predict():
    pm1 = float(request.args['pm1'])
    pm2 = float(request.args['pm2'])
    pm3 = float(request.args['pm3'])
    pm4 = float(request.args['pm4'])
    pm5 = float(request.args['pm5'] )
    
    dust = {'미세먼지농도(㎍/㎥)': [pm1, pm2, pm3, pm4, pm5]}
    index = [ '0', '1', '2', '3', '4' ]
    columns = ['미세먼지농도(㎍/㎥)']
    data1 = pd.DataFrame(dust, index=index, columns=columns)

    def create_sequences1(data, seq_length):
        xs = []
        for i in range(1):
            x = data.iloc[i:(i+seq_length)]
            xs.append(x)
        return np.array(xs)
    
    seq_length = 5
    X_test1 = create_sequences1(data1, seq_length)
    X_test1 = MinMaxScale(X_test1, MIN, MAX)
    X_test1 = cvt_Tensor(X_test1)

    pred_dataset = X_test1

    with torch.no_grad():
        y_preds = []
        for _ in range(len(pred_dataset)):
            model.reset_hidden_state()
            y_test_pred = model(torch.unsqueeze(pred_dataset[_], 0))
            pred = torch.flatten(y_test_pred).item()
            y_preds.append(pred)

    return f'{np.array(y_preds)[0]*(MAX-MIN)+MIN:.2f}'