import json

import requests
import pandas as pd


def get_data_in_key_words(key_word, page):
    cookies = {
        'x_wbaas_token': '1.1000.cb5af25873df4b08a63fefd58d846be7.MHwxNDUuMjU1LjguMjIxfE1vemlsbGEvNS4wIChXaW5kb3dzIE5UIDEwLjA7IFdpbjY0OyB4NjQpIEFwcGxlV2ViS2l0LzUzNy4zNiAoS0hUTUwsIGxpa2UgR2Vja28pIENocm9tZS8xNDQuMC4wLjAgWWFCcm93c2VyLzI2LjMuMC4wIFNhZmFyaS81MzcuMzZ8MTc3NTAzMDcxOXxyZXVzYWJsZXwyfGV5Sm9ZWE5vSWpvaUluMD18MHwzfDE3NzQ0MjU5MTl8MQ==.MEYCIQDuTVvdDuHsG5Wa2M8a5PE2AnZSeXssZAvnuaeEKNR+9gIhAPQYb2aHUKHfH2D8tjblkygbN6YadoKPZjTggjM6774W',
        '_wbauid': '1701686491773821123',
        '_cp': '1',
        '_wbauid': '6356897551773894469',
    }

    headers = {
        'accept': '*/*',
        'accept-language': 'ru,en;q=0.9',
        'deviceid': 'site_1bfb81005a8d4ea0acffdf8b446672a8',
        'priority': 'u=1, i',
        'referer': 'https://www.wildberries.ru/catalog/0/search.aspx?search=%D0%BF%D0%B0%D0%BB%D1%8C%D1%82%D0%BE%20%D0%B8%D0%B7%20%D0%BD%D0%B0%D1%82%D1%83%D1%80%D0%B0%D0%BB%D1%8C%D0%BD%D0%BE%D0%B9%20%D1%88%D0%B5%D1%80%D1%81%D1%82%D0%B8',
        'sec-ch-ua': '"Not(A:Brand";v="8", "Chromium";v="144", "YaBrowser";v="26.3", "Yowser";v="2.5"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 YaBrowser/26.3.0.0 Safari/537.36',
        'x-queryid': 'qid170168649177382112320260319114425',
        'x-requested-with': 'XMLHttpRequest',
        'x-spa-version': '14.2.1',
        'x-userid': '0',
        # 'cookie': 'x_wbaas_token=1.1000.cb5af25873df4b08a63fefd58d846be7.MHwxNDUuMjU1LjguMjIxfE1vemlsbGEvNS4wIChXaW5kb3dzIE5UIDEwLjA7IFdpbjY0OyB4NjQpIEFwcGxlV2ViS2l0LzUzNy4zNiAoS0hUTUwsIGxpa2UgR2Vja28pIENocm9tZS8xNDQuMC4wLjAgWWFCcm93c2VyLzI2LjMuMC4wIFNhZmFyaS81MzcuMzZ8MTc3NTAzMDcxOXxyZXVzYWJsZXwyfGV5Sm9ZWE5vSWpvaUluMD18MHwzfDE3NzQ0MjU5MTl8MQ==.MEYCIQDuTVvdDuHsG5Wa2M8a5PE2AnZSeXssZAvnuaeEKNR+9gIhAPQYb2aHUKHfH2D8tjblkygbN6YadoKPZjTggjM6774W; _wbauid=1701686491773821123; _cp=1; _wbauid=6356897551773894469',
    }

    params = {
        'ab_testing': 'false',
        'appType': '1',
        'curr': 'rub',
        'dest': '12358496',
        'hide_vflags': '4294967296',
        'inheritFilters': 'false',
        'lang': 'ru',
        'query': 'пальто из натуральной шерсти',
        'resultset': 'catalog',
        'sort': 'popular',
        'spp': '30',
        'suppressSpellcheck': 'false',
    }

    response = requests.get(
        'https://www.wildberries.ru/__internal/u-search/exactmatch/ru/common/v18/search',
        params=params,
        cookies=cookies,
        headers=headers,
        timeout=10
    )
    response.raise_for_status()
    return response.json()


def get_product_card(article):
    vol = article[:-5]
    part = article[:-3]
    url = f'https://kzn-basket-cdn-03bl.geobasket.ru/vol{vol}/part{part}/{article}/info/ru/card.json'
    response = requests.get(url)
    # print(response.url)

    if response.status_code == 200:
        card_info = response.json()
        return card_info


def get_url_images(article):
    url_images = []
    vol = article[:-5]
    part = article[:-3]

    for num in range(1, 50):
        url = f"https://kzn-basket-cdn-03bl.geobasket.ru/vol{vol}/part{part}/{article}/images/big/{num}.webp"
        response = requests.get(url)
        if response.status_code != 200:
            break
        url_images.append(url)

    return ', '.join(url_images)


def parse_product(product):
    price = product.get("sizes", [{}])[0].get("price", {}).get("product", 0) / 100
    card_product = get_product_card(str(product.get("id")))
    item = {
        "Ссылка на товар": f"https://www.wildberries.ru/catalog/{product.get('id')}/detail.aspx",
        "Артикул": product.get("id"),
        "Название": product.get("name"),
        "Цена": price,
        "Описание": card_product.get("description") if card_product else '-',
        "Ссылки на изображения через запятую": get_url_images(str(product.get("id"))),
        "Все характеристики с сохранением их структуры": {opt['name']: opt['value'] for opt in card_product["options"]}
        if card_product else '-',
        "Название селлера": product.get("supplier"),
        "Ссылка на селлера": f"https://www.wildberries.ru/seller/{product.get('supplierId')}",
        "Размеры товара через запятую": ', '.join(item.get('name') for item in product.get("sizes", [{}])),
        "Остатки по товару (число)": "",
        "Рейтинг": product.get("reviewRating", 0),
        "Количество отзывов": product.get("feedbacks", 0)
    }

    return item


def save_excel_file(items):
    df = pd.DataFrame(items)
    df.to_excel("palto_wb.xlsx", index=False)
    print(f"Сохранено {len(items)} товаров")


def parse_data(products_json):
    products = []
    # products_json = response.get("products", [])
    # response = products_json
    if products_json is not None and len(products_json) > 0:
        for i, product in enumerate(products_json):
            print(f'Продукт - {i} старт')
            products.append(parse_product(product))
            print(f'Продукт - {i} финиш')

    return products


def load_json():
    with open("E:\PyCharm_project\Test_task_wb_parsing\key_words_1\data.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    return data


def main():
    page = 1
    all_products = []
    while True:
        response_key_words = get_data_in_key_words("пальто из натуральной шерсти", page)
        new_products = response_key_words.get("products", [])
        all_products.extend(new_products)
        print(f'page = {page}, count product = {len(new_products)}')
        page += 1
        if page > 10 or len(new_products) < 100:
            break
    # print(all_products[:3])
    data = parse_data(all_products)
    save_excel_file(data)


if __name__ == '__main__':
    main()
