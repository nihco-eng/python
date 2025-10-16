def current():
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
    return a
    

a= current()
print(a)
