import pandas as pd
import requests

# from ..key_words_1 import Parser_task_1 as p


def get_data_json():
    cookies = {
        'x_wbaas_token': '1.1000.a25a06962b4e4db28e4014bf8c950ea7.MTV8MjE3Ljc5LjE4NC43M3xNb3ppbGxhLzUuMCAoV2luZG93cyBOVCAxMC4wOyBXaW42NDsgeDY0KSBBcHBsZVdlYktpdC81MzcuMzYgKEtIVE1MLCBsaWtlIEdlY2tvKSBDaHJvbWUvMTQ2LjAuMC4wIFNhZmFyaS81MzcuMzYgRWRnLzE0Ni4wLjAuMHwxNzc1MTEwNDg5fHJldXNhYmxlfDJ8ZXlKb1lYTm9Jam9pSW4wPXwwfDN8MTc3NDUwNTY4OXwx.MEQCICF117ih5imneQjQVU4yagj4iUHk16AZbOBfdYi+u3mPAiAYfSDTrkQxu+VKGqQqjo8merT5EvJ4vONrR7wYfUmIbA==',
        '_wbauid': '4204631221773925398',
    }

    headers = {
        'accept': '*/*',
        'accept-language': 'ru,en;q=0.9,en-GB;q=0.8,en-US;q=0.7',
        'deviceid': 'site_bb259b0106984da09b04214cefd7c3d8',
        'priority': 'u=1, i',
        'referer': 'https://www.wildberries.ru/',
        'sec-ch-ua': '"Chromium";v="146", "Not-A.Brand";v="24", "Microsoft Edge";v="146"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        'sec-fetch-dest': 'empty',
        'sec-fetch-mode': 'cors',
        'sec-fetch-site': 'same-origin',
        'type': 'main',
        'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36 Edg/146.0.0.0',
        'x-requested-with': 'XMLHttpRequest',
        'x-spa-version': '14.2.1',
        'x-userid': '0',
        # 'cookie': 'x_wbaas_token=1.1000.a25a06962b4e4db28e4014bf8c950ea7.MTV8MjE3Ljc5LjE4NC43M3xNb3ppbGxhLzUuMCAoV2luZG93cyBOVCAxMC4wOyBXaW42NDsgeDY0KSBBcHBsZVdlYktpdC81MzcuMzYgKEtIVE1MLCBsaWtlIEdlY2tvKSBDaHJvbWUvMTQ2LjAuMC4wIFNhZmFyaS81MzcuMzYgRWRnLzE0Ni4wLjAuMHwxNzc1MTEwNDg5fHJldXNhYmxlfDJ8ZXlKb1lYTm9Jam9pSW4wPXwwfDN8MTc3NDUwNTY4OXwx.MEQCICF117ih5imneQjQVU4yagj4iUHk16AZbOBfdYi+u3mPAiAYfSDTrkQxu+VKGqQqjo8merT5EvJ4vONrR7wYfUmIbA==; _wbauid=4204631221773925398',
    }

    params = {
        'ab_testing': 'false',
        'appType': '1',
        'curr': 'rub',
        'dest': '12358496',
        'hide_vflags': '4294967296',
        'lang': 'ru',
        'page': '1',
        'query': '0',
        'resultset': 'catalog',
        'spp': '30',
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


def get_price(item):
    if item.get('sizes') and len(item['sizes']) > 0:
        return item['sizes'][0].get('price', {}).get('product', 0) / 100
    return 0


def filter_by_rating(item, rating=4.5):
    return item.get('reviewRating', 0) > rating


def filter_by_price(item, price=10000):
    return get_price(item) < price


def filter_by_country(item_card, country='Россия'):
    try:
        return [c for c in item_card.get('options') if c['value'].lower() == country.lower()]
    except TypeError:
        print(item_card)
    return False


def get_product_card(article):
    vol = article[:-5]
    part = article[:-3]
    url = f'https://kzn-basket-cdn-03bl.geobasket.ru/vol{vol}/part{part}/{article}/info/ru/card.json'
    response = requests.get(url)
    # print(response.url)

    if response.status_code == 200:
        card_info = response.json()
        return card_info
    return None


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

    if not card_product:
        print(f'Не найдена карточка id = {product.get("id")}')

    print(f'id = {product.get("id")}')
    if not filter_by_rating(product) or not filter_by_price(product) or not filter_by_country(card_product):
        return None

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
    df.to_excel("filter_catalog_wb.xlsx", index=False)
    print(f"Сохранено {len(items)} товаров")


def main():
    products = []
    all_catalog_products = get_data_json().get("products", [])
    if all_catalog_products is not None and len(all_catalog_products) > 0:
        for i, product in enumerate(all_catalog_products):
            parse_item = parse_product(product)
            if parse_item is not None:
                products.append(parse_item)
                print(f'Продукт - {i} добавлен')
    save_excel_file(products)


if __name__ == '__main__':
    main()
