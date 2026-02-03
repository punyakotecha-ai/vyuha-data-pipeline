class RSSConnector:
    def __init__(self, feed_url: str):
        self.feed_url = feed_url

    def fetch_feed(self):
        import feedparser
        feed = feedparser.parse(self.feed_url)
        return feed.entries