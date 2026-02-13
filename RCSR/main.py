import requests
from fake_useragent import UserAgent

def extract_publication_data(groups, min_year):
    publications_by_title = {}
    publications_list = []

    for group in groups:
        for work in group.get('works', []):
            try:
                publication_year = int(
                    work.get('publicationDate', {}).get('year')
                )
            except (AttributeError, TypeError):
                continue

            if publication_year <= min_year:
                continue

            work_title = work.get('title', {}).get('value')
            if not work_title:
                continue

            publication_entry = publications_by_title.setdefault(
                work_title,
                {'year': publication_year}
            )

            for external_identifier in work.get('workExternalIdentifiers', []):
                identifier_type = external_identifier.get(
                    'externalIdentifierType', {}
                ).get('value')

                identifier_value = external_identifier.get(
                    'externalIdentifierId', {}
                ).get('value')

                if identifier_type in ('doi', 'eid') and identifier_value:
                    identifier_values = publication_entry.setdefault(
                        identifier_type, []
                    )
                    if identifier_value not in identifier_values:
                        identifier_values.append(identifier_value)

    for title, publication_data in publications_by_title.items():
        publications_list.append({
            'year': publication_data['year'],
            'title': title,
            'doi': publication_data.get('doi', []),
            'eid': publication_data.get('eid', [])
        })

    return publications_list

def get_min_year_from_user():
    while True:
        user_input = input("Введите минимальный год публикации: ").strip()
        if user_input.isdigit():
            return int(user_input)
        print("Год должен быть числом. Попробуйте снова.")

if __name__ == '__main__':
    ua = UserAgent()
    headers = {
        "User-Agent": ua.random,
        "Accept": "application/json"
    }
    url = 'https://orcid.org/0000-0002-8520-7267/allWorks.json?sort=date&sortAsc=false'

    response = requests.get(url=url, headers=headers, timeout=10)
    response.raise_for_status()

    min_year = get_min_year_from_user()
    groups = response.json()
    publications = extract_publication_data(groups['groups'], min_year)
    print(*publications, sep='\n')


