from flask import Flask, render_template, request
import pandas as pd
from routes import multi, visual, LSTM, CNN_LSTM
app = Flask(__name__, template_folder='temp', static_folder='static')
app.register_blueprint(multi.bp)
app.register_blueprint(visual.bp)
app.register_blueprint(LSTM.bp)
app.register_blueprint(CNN_LSTM.bp)

@app.route('/')
def index():
    import requests
    from bs4 import BeautifulSoup

    def create_soup(url):
        res = requests.get(url)
        soup = BeautifulSoup(res.text, 'lxml')
        return soup

    def weather():
        url =f'https://search.naver.com/search.naver?where=nexearch&sm=top_hty&fbm=0&ie=utf8&query=%EB%AF%B8%EC%84%B8%EB%A8%BC%EC%A7%80&ackey=ku0hgby1'
        soup = create_soup(url)
        temp = soup.find('span', attrs={'class':'value'}).find('em')
        if temp:
            temp = temp.getText()
        else :
            temp = ''
        return temp
    
    a = weather()
    return render_template('index.html', pageName='home.html', data=a, title='미세먼지예측')

@app.route('/data1')
def data1():
    page = int(request.args['page'])
    size = int(request.args['size'])
    s = (page-1) *size #0, 5, 10
    e = (page*size) #5, 10, 15
    df = pd.read_csv('data/일자별 서울시 평균 대기환경 정보 2020-2024년.csv')
    total = len(df)
    df = df[s:e]
    table = df.to_html(classes='table table-striped table-hover', index=False)
    data = {'table':table, 'total':total}
    return data


if __name__=='__main__':
    app.run(port=5000, debug=True)