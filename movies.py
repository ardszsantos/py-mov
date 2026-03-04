import requests
import time
import csv
import random
import concurrent.futures
from bs4 import BeautifulSoup

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'
}

MAX_THREADS = 10


def extract_movie_details(movie_link):
    time.sleep(random.uniform(0.05, 0.25))

    response = requests.get(movie_link, headers=headers)
    movie_soup = BeautifulSoup(response.content, 'html.parser')

    title = None
    year = None
    rating = None
    votes = None
    genres = None

    # Title
    title_tag = movie_soup.find('h1')
    if title_tag:
        title = title_tag.get_text(strip=True)

    # Year
    year_tag = movie_soup.find('span', class_='sc-8c396aa2-2')
    if year_tag:
        year = year_tag.get_text(strip=True)

    # Rating
    rating_tag = movie_soup.find('div', attrs={'data-testid': 'hero-rating-bar__aggregate-rating__score'})
    if rating_tag:
        rating = rating_tag.get_text(strip=True)

        # Votes (usually near rating)
        parent = rating_tag.find_parent()
        if parent:
            votes_tag = parent.find_next('div')
            if votes_tag:
                votes = votes_tag.get_text(strip=True)

    # Genres (first 2 only)
    genre_tags = movie_soup.find_all('span', class_='ipc-chip__text')
    if genre_tags:
        genres = ', '.join([g.get_text() for g in genre_tags[:2]])

    if all([title, rating]):
        return [title, year, rating, votes, genres]

    return None


def extract_movies(soup):
    movies_section = soup.find('div', attrs={'data-testid': 'chart-layout-main-column'})
    movies_list = movies_section.find('ul')
    movie_items = movies_list.find_all('li')

    movie_links = []
    for movie in movie_items:
        link = movie.find('a')['href']
        clean_link = link.split('?')[0]
        movie_links.append('https://www.imdb.com' + clean_link)

    results = []

    threads = min(MAX_THREADS, len(movie_links))
    with concurrent.futures.ThreadPoolExecutor(max_workers=threads) as executor:
        for result in executor.map(extract_movie_details, movie_links):
            if result:
                results.append(result)

    return results


def main():
    start_time = time.time()

    url = 'https://www.imdb.com/chart/moviemeter/'
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.content, 'html.parser')

    movies_data = extract_movies(soup)

    with open('movies.csv', mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(['Title', 'Year', 'Rating', 'Votes', 'Genres'])
        writer.writerows(movies_data)

    print('Total movies saved:', len(movies_data))
    print('Total time taken:', time.time() - start_time)


if __name__ == '__main__':
    main()