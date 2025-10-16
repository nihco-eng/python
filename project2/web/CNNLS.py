def createCNNLSTM():
    import torch
    import os
    import numpy as np
    import pandas as pd
    from tqdm import tqdm
    from pylab import rcParams
    import matplotlib.pyplot as plt
    from pandas.plotting import register_matplotlib_converters
    from torch import nn
    plt.rc('font', family='Malgun Gothic')
    plt.rc('axes', unicode_minus=False)
    rcParams['figure.figsize'] = 14, 10
    register_matplotlib_converters()
    RANDOM_SEED = 42
    np.random.seed(RANDOM_SEED)
    torch.manual_seed(RANDOM_SEED)
    dataset = pd.read_csv('data/일자별 서울시 평균 대기환경 정보 2020-2024년.csv')
    dataset.drop(['이산화질소농도(ppm)', '오존농도(ppm)', '일산화탄소농도(ppm)', '아황산가스농도(ppm)', '초미세먼지농도(㎍/㎥)'], axis=1, inplace=True)
    dataset['측정일시'] = pd.to_datetime(dataset['측정일시'], format="%Y%m%d")
    dataset.set_index('측정일시', inplace=True)
    dataset.index.name = None

    # N크기의 시계열 데이터를 N-seq_length개의 데이터로 변환(시퀀스 길이는 5로 설정)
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

    # 구축된 데이터를 학습용(8): 검증용(1) :시험용(1)로 split
    train_size = int(1822 * 0.8)
    if train_size%2 != 0 :
        train_size = train_size + 1
    X_train, y_train = X[:train_size], y[:train_size]
    X_val, y_val = X[train_size:train_size+182], y[train_size:train_size+182]
    X_test, y_test = X[train_size+182:], y[train_size+182:]

    #데이터 스케일링(데이터의 범위를 0과 1사이로 변환 시키는 MinMax scaling)
    MIN = X_train.min()
    MAX = X_train.max()

    def MinMaxScale(array, min, max):
        return (array - min) / (max - min)

    X_train = MinMaxScale(X_train, MIN, MAX)
    y_train = MinMaxScale(y_train, MIN, MAX)
    X_val = MinMaxScale(X_val, MIN, MAX)
    y_val = MinMaxScale(y_val, MIN, MAX)
    X_test = MinMaxScale(X_test, MIN, MAX)
    y_test = MinMaxScale(y_test, MIN, MAX)


    # PyTorch 모델에 입력되기 위해 np.array 데이터 타입를 torch.Tensor 타입으로 변환
    def cvt_Tensor(array):
        return torch.from_numpy(array).float()

    X_train = cvt_Tensor(X_train)
    y_train = cvt_Tensor(y_train)
    X_val = cvt_Tensor(X_val)
    y_val = cvt_Tensor(y_val)
    X_test = cvt_Tensor(X_test)
    y_test = cvt_Tensor(y_test)

    c = nn.Conv1d(in_channels=1, out_channels=1, kernel_size=2, stride=1)
    input = torch.Tensor([[[1,2,3,4,5]]])
    output = c(input)
    w_list = []
    for param in c.parameters():
        w_list.append(param)

    w = w_list[0]
    b = w_list[1]

    w1 = w[0][0][0]
    w2 = w[0][0][1]

    class dustPredictor(nn.Module):
        def __init__(self, n_features, n_hidden, seq_len, n_layers):
            super(dustPredictor, self).__init__()
            self.n_hidden = n_hidden
            self.seq_len = seq_len
            self.n_layers = n_layers
            self.c1 = nn.Conv1d(in_channels=1, out_channels=1, kernel_size = 2, stride = 1) # 1D CNN 레이어 추가
            self.lstm = nn.LSTM(
                input_size=n_features,
                hidden_size=n_hidden,
                num_layers=n_layers
            )
            self.linear = nn.Linear(in_features=n_hidden, out_features=1)
        def reset_hidden_state(self):
            self.hidden = (
                torch.zeros(self.n_layers, self.seq_len-1, self.n_hidden),
                torch.zeros(self.n_layers, self.seq_len-1, self.n_hidden)
            )
        def forward(self, sequences):
            sequences = self.c1(sequences.view(len(sequences), 1, -1))
            lstm_out, self.hidden = self.lstm(
                sequences.view(len(sequences), self.seq_len-1, -1),
                self.hidden
            )
            last_time_step = lstm_out.view(self.seq_len-1, len(sequences), self.n_hidden)[-1]
            y_pred = self.linear(last_time_step)
            return y_pred
        
    def train_model(model, train_data, train_labels, val_data=None, val_labels=None, num_epochs=100, verbose = 10, patience = 10):
        loss_fn = torch.nn.L1Loss() #
        optimiser = torch.optim.Adam(model.parameters(), lr=0.001)
        train_hist = []
        val_hist = []
        for t in range(num_epochs):
            epoch_loss = 0
            for idx, seq in enumerate(train_data): # sample 별 hidden state reset을 해줘야 함 
                model.reset_hidden_state()
                # train loss
                seq = torch.unsqueeze(seq, 0)
                y_pred = model(seq)
                loss = loss_fn(y_pred[0].float(), train_labels[idx]) # 1개의 step에 대한 loss
                # update weights
                optimiser.zero_grad()
                loss.backward()
                optimiser.step()
                epoch_loss += loss.item()
            train_hist.append(epoch_loss / len(train_data))

            if val_data is not None:
                with torch.no_grad():
                    val_loss = 0
                    for val_idx, val_seq in enumerate(val_data):
                        model.reset_hidden_state() #seq 별로 hidden state 초기화 
                        val_seq = torch.unsqueeze(val_seq, 0)
                        y_val_pred = model(val_seq)
                        val_step_loss = loss_fn(y_val_pred[0].float(), val_labels[val_idx])
                        val_loss += val_step_loss              
                val_hist.append(val_loss / len(val_data)) # val hist에 추가

                ## verbose 번째 마다 loss 출력 
                if t % verbose == 0:
                    print(f'Epoch {t} train loss: {epoch_loss / len(train_data)} val loss: {val_loss / len(val_data)}')

                ## patience 번째 마다 early stopping 여부 확인
                if (t % patience == 0) & (t != 0):
                
                    ## loss가 커졌다면 early stop
                    if val_hist[t - patience] < val_hist[t] :
                        print('\n Early Stopping')
                        break

            elif t % verbose == 0:
                print(f'Epoch {t} train loss: {epoch_loss / len(train_data)}')

                
        return model, train_hist, val_hist
        
    model = dustPredictor(
        n_features=1,
        n_hidden=4,
        seq_len=seq_length,
        n_layers=1
    )

    model, train_hist, val_hist = train_model(
    model,
    X_train,
    y_train,
    X_val,
    y_val,
    num_epochs=100,
    verbose=10,
    patience=10
    )

    return model, train_hist, val_hist