import json
import urllib.request
import urllib.parse


def github_request(endpoint):
    url = f"https://api.github.com/{endpoint}"
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'MyApp'})
        response = urllib.request.urlopen(req)
        return json.loads(response.read().decode('utf-8'))
    except:
        return None


def main():
    print("GitHub API Client")
    print("-" * 40)

    while True:
        print("\nМеню:")
        print("1. Информация о пользователе")
        print("2. Репозитории пользователя")
        print("3. Поиск репозиториев")
        print("0. Выход")

        choice = input("\nВыберите: ").strip()

        if choice == "0":
            print("Выход")
            break

        elif choice == "1":
            username = input("Введите имя пользователя: ").strip()
            if username:
                data = github_request(f"users/{username}")
                if data:
                    print(f"\nИмя: {data.get('name', 'Не указано')}")
                    print(f"Логин: {data.get('login', '')}")
                    print(f"Ссылка: {data.get('html_url', '')}")
                    print(f"Репозитории: {data.get('public_repos', 0)}")
                    print(f"Подписчики: {data.get('followers', 0)}")
                    print(f"Подписки: {data.get('following', 0)}")
                    print(f"Создан: {data.get('created_at', '')[:10]}")
                else:
                    print("Пользователь не найден")

        elif choice == "2":
            username = input("Введите имя пользователя: ").strip()
            if username:
                data = github_request(f"users/{username}/repos")
                if data:
                    print(f"\nРепозитории пользователя {username}:")
                    print("-" * 80)

                    for repo in data[:20]:
                        name = repo.get('name', '')
                        lang = repo.get('language', 'Не указан')
                        stars = repo.get('stargazers_count', 0)
                        private = "Приватный" if repo.get('private') else "Публичный"
                        print(f"{name[:30]:<30} {lang[:15]:<15} ⭐{stars:<5} {private}")

                    if len(data) > 20:
                        print(f"... и ещё {len(data) - 20} репозиториев")
                else:
                    print("Не удалось получить репозитории")

        elif choice == "3":
            query = input("Введите поисковый запрос: ").strip()
            if query:
                encoded = urllib.parse.quote(query)
                data = github_request(f"search/repositories?q={encoded}&per_page=20")

                if data and 'items' in data:
                    items = data['items']
                    total = data.get('total_count', 0)

                    print(f"\nНайдено репозиториев: {total}")
                    print("-" * 80)

                    for repo in items[:15]:
                        name = repo.get('full_name', '')
                        lang = repo.get('language', 'Не указан')
                        stars = repo.get('stargazers_count', 0)
                        desc = repo.get('description', 'Нет описания')
                        if len(desc) > 50:
                            desc = desc[:47] + "..."
                        print(f"{name[:35]:<35} {lang[:15]:<15} ⭐{stars:<5}")
                        print(f"  {desc}")
                        print()
                else:
                    print("Поиск не дал результатов")

        else:
            print("Неверный выбор")


if __name__ == "__main__":
    main()