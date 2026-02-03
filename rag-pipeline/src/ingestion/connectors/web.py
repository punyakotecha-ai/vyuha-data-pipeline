class WebConnector:
    def __init__(self, url: str):
        self.url = url

    def scrape_page(self):
        import requests
        from bs4 import BeautifulSoup

        response = requests.get(self.url)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            return soup.get_text()
        else:
            raise Exception(f"Failed to retrieve page: {response.status_code}")