import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import argparse

class WebCrawler:
    def __init__(self, base_url, max_depth=2, output_file='crawl_results.txt'):
        self.base_url = base_url
        self.max_depth = max_depth
        self.visited = set()
        self.output_file = output_file
        self.domain = urlparse(base_url).netloc
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': 'Mozilla/5.0'})

    def is_valid_url(self, url):
        """Check if URL belongs to target domain and is not already visited"""
        parsed = urlparse(url)
        return parsed.netloc == self.domain and url not in self.visited

    def extract_links(self, url):
        """Extract all links from a page"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')
            
            links = set()
            for link in soup.find_all('a', href=True):
                absolute_url = urljoin(url, link['href'])
                if self.is_valid_url(absolute_url):
                    links.add(absolute_url)
            return links
        except Exception as e:
            print(f"Error crawling {url}: {str(e)}")
            return set()

    def crawl(self):
        """Main crawling function"""
        queue = [(self.base_url, 0)]
        
        with open(self.output_file, 'w') as f:
            while queue:
                url, depth = queue.pop(0)
                if depth > self.max_depth:
                    continue
                
                if url not in self.visited:
                    print(f"Crawling: {url} (Depth: {depth})")
                    self.visited.add(url)
                    f.write(f"{url}\n")
                    
                    if depth < self.max_depth:
                        links = self.extract_links(url)
                        for link in links:
                            queue.append((link, depth + 1))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Website Directory Crawler')
    parser.add_argument('url', help='Starting URL to crawl')
    parser.add_argument('-d', '--depth', type=int, default=2, 
                       help='Maximum crawl depth (default: 2)')
    parser.add_argument('-o', '--output', default='crawl_results.txt',
                       help='Output file name (default: crawl_results.txt)')
    
    args = parser.parse_args()
    
    crawler = WebCrawler(
        base_url=args.url,
        max_depth=args.depth,
        output_file=args.output
    )
    crawler.crawl()
    print(f"Crawl complete. Results saved to {args.output}")
