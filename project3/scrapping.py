import requests
from bs4 import BeautifulSoup
import time

def create_soup(url):
    res = requests.get(url)
    soup = BeautifulSoup(res.text, 'lxml')
    return soup


def weather(query):
    url =f'https://search.naver.com/search.naver?sm=tab_hty.top&where=nexearch&ssc=tab.nx.all&query={query}&ackey=7ulxv5vn'
    soup = create_soup(url)
    temp = soup.find('div', attrs={'class':'temperature_text'})
    if temp:
        temp = temp.getText()
    else :
        temp = ''
    return temp

def exchange():
    url ='https://search.naver.com/search.naver?where=nexearch&sm=top_hty&fbm=0&ie=utf8&query=%ED%99%98%EC%9C%A8&ackey=k0bth7h3'
    soup = create_soup(url)
    rate = soup.find('span', attrs={'class':'spt_con dw'}).find('strong')
    if rate:
        rate = rate.getText()
    else :
        rate = ''
    return rate

def stock(query):
    url = f'https://search.naver.com/search.naver?where=nexearch&sm=top_hty&fbm=0&ie=utf8&query={query}&ackey=fk78vzls'
    soup = create_soup(url)
    price = soup.find('div', attrs={'class':'spt_con dw'}).find('strong')
    if price:
        price = price.getText()
    else:
        price = ''
    return price

if __name__ == '__main__':
    price = stock('삼성주식')
    print(price)