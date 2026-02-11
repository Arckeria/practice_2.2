import json
import os
import urllib.request
from datetime import datetime


class SimpleCurrencyMonitor:
    def __init__(self):
        self.url = "https://www.cbr-xml-daily.ru/daily_json.js"
        self.data = None
        self.save_file = "save.json"
        self.groups = {}

        self.load_groups()

    def get_currency_data(self):
        try:
            with urllib.request.urlopen(self.url) as response:
                content = response.read().decode('utf-8')
                self.data = json.loads(content)
                return True
        except Exception as e:
            print(f"Ошибка загрузки данных: {e}")
            return False

    def show_all_currencies(self):
        if not self.data:
            if not self.get_currency_data():
                print("Не удалось загрузить данные")
                return

        print("\n" + "=" * 70)
        print("ВСЕ ВАЛЮТЫ".center(70))
        print(f"Дата: {self.data.get('Date', 'неизвестно')}")
        print("=" * 70)
        print(f"{'Код':<6} {'Название':<35} {'Курс':<12} {'Номинал':<8}")
        print("-" * 70)

        print(f"{'RUB':<6} {'Российский рубль':<35} {'1.0000':<12} {'1':<8}")

        if 'Valute' in self.data:
            for code, info in sorted(self.data['Valute'].items()):
                name = info.get('Name', 'Неизвестно')
                value = info.get('Value', 0)
                nominal = info.get('Nominal', 1)
                print(f"{code:<6} {name[:35]:<35} {value:<12.4f} {nominal:<8}")

        print("=" * 70)

    def show_currency_by_code(self, code):
        if not self.data:
            if not self.get_currency_data():
                print("Не удалось загрузить данные")
                return

        code = code.upper()

        if code == "RUB":
            print("\n" + "=" * 50)
            print("Российский рубль (RUB)")
            print("=" * 50)
            print("Курс: 1.0000 за 1 RUB")
            print("Это базовая валюта")
            return

        if 'Valute' not in self.data or code not in self.data['Valute']:
            print(f"\nВалюта '{code}' не найдена!")
            print("Доступные коды:")
            if 'Valute' in self.data:
                print(", ".join(sorted(self.data['Valute'].keys())))
            return

        currency = self.data['Valute'][code]

        print("\n" + "=" * 50)
        print(f"{currency.get('Name', 'Неизвестно')} ({code})")
        print("=" * 50)
        print(f"Номинал: {currency.get('Nominal', 1)}")
        print(f"Курс: {currency.get('Value', 0):.4f}")
        print(f"Предыдущий курс: {currency.get('Previous', 0):.4f}")

        change = currency.get('Value', 0) - currency.get('Previous', 0)
        if change > 0:
            print(f"Изменение: +{change:.4f} (вырос)")
        elif change < 0:
            print(f"Изменение: {change:.4f} (упал)")
        else:
            print("Изменение: 0.0000 (без изменений)")

        print(f"ID: {currency.get('ID', 'Неизвестно')}")

    def create_group(self, group_name):
        group_name = group_name.strip()

        if not group_name:
            print("Название группы не может быть пустым")
            return False

        if group_name in self.groups:
            print(f"Группа '{group_name}' уже существует")
            return False

        self.groups[group_name] = []
        self.save_groups()
        print(f"Группа '{group_name}' создана")
        return True

    def show_all_groups(self):
        if not self.groups:
            print("\nНет созданных групп")
            return

        print("\n" + "=" * 60)
        print("ВСЕ ГРУППЫ ВАЛЮТ")
        print("=" * 60)

        for group_name, currencies in self.groups.items():
            print(f"\nГруппа: {group_name}")
            if currencies:
                print(f"  Валюты: {', '.join(currencies)}")
                print(f"  Количество: {len(currencies)}")
            else:
                print("  (пусто)")

        print("\n" + "=" * 60)

    def add_to_group(self, group_name, currency_code):
        if group_name not in self.groups:
            print(f"Группа '{group_name}' не найдена")
            return False

        currency_code = currency_code.upper()

        if currency_code == "RUB":
            pass
        elif not self.data:
            if not self.get_currency_data():
                print("Не удалось проверить валюту")
                return False

        if currency_code != "RUB" and ('Valute' not in self.data or currency_code not in self.data['Valute']):
            print(f"Валюта '{currency_code}' не найдена")
            if 'Valute' in self.data:
                print("Доступные коды:", ", ".join(sorted(self.data['Valute'].keys())))
            return False

        if currency_code in self.groups[group_name]:
            print(f"Валюта '{currency_code}' уже есть в группе")
            return False

        self.groups[group_name].append(currency_code)
        self.save_groups()
        print(f"Валюта '{currency_code}' добавлена в группу '{group_name}'")
        return True

    def remove_from_group(self, group_name, currency_code):
        if group_name not in self.groups:
            print(f"Группа '{group_name}' не найдена")
            return False

        currency_code = currency_code.upper()

        if currency_code not in self.groups[group_name]:
            print(f"Валюта '{currency_code}' не найдена в группе")
            return False

        self.groups[group_name].remove(currency_code)
        self.save_groups()
        print(f"Валюта '{currency_code}' удалена из группы '{group_name}'")
        return True

    def show_group(self, group_name):
        if group_name not in self.groups:
            print(f"Группа '{group_name}' не найдена")
            return

        if not self.data:
            if not self.get_currency_data():
                print("Не удалось загрузить данные")
                return

        currencies = self.groups[group_name]

        if not currencies:
            print(f"\nГруппа '{group_name}' пуста")
            return

        print("\n" + "=" * 60)
        print(f"ГРУППА: {group_name}")
        print("=" * 60)

        for code in currencies:
            if code == "RUB":
                print(f"RUB - Российский рубль: 1.0000")
            elif 'Valute' in self.data and code in self.data['Valute']:
                currency = self.data['Valute'][code]
                name = currency.get('Name', 'Неизвестно')
                value = currency.get('Value', 0)
                print(f"{code} - {name}: {value:.4f}")
            else:
                print(f"{code} - не найдена в текущих данных")

        print("=" * 60)

    def save_groups(self):
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(self.groups, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Ошибка сохранения: {e}")
            return False

    def load_groups(self):
        try:
            if os.path.exists(self.save_file):
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    self.groups = json.load(f)
                print(f"Группы загружены из {self.save_file}")
                return True
            else:
                print(f"Файл {self.save_file} не найден. Будет создан новый.")
                return False
        except Exception as e:
            print(f"Ошибка загрузки: {e}")
            self.groups = {}
            return False

    def run(self):
        print("=" * 60)
        print("МОНИТОРИНГ КУРСОВ ВАЛЮТ ЦБ РФ")
        print("=" * 60)
        print("Источник: https://www.cbr-xml-daily.ru/daily_json.js")
        print("=" * 60)

        print("\nЗагрузка данных...")
        if self.get_currency_data():
            print("Данные успешно загружены!")
        else:
            print("Не удалось загрузить данные. Проверьте интернет-соединение.")

        while True:
            print("\n" + "=" * 60)
            print("ГЛАВНОЕ МЕНЮ")
            print("=" * 60)
            print("1. Показать все валюты")
            print("2. Найти валюту по коду")
            print("3. Создать новую группу")
            print("4. Показать все группы")
            print("5. Добавить валюту в группу")
            print("6. Удалить валюту из группы")
            print("7. Показать валюты в группе")
            print("8. Удалить группу")
            print("9. Обновить данные")
            print("0. Выход")
            print("=" * 60)

            choice = input("\nВыберите действие (0-9): ").strip()

            if choice == "0":
                print("Выход из программы. До свидания!")
                break

            elif choice == "1":
                self.show_all_currencies()

            elif choice == "2":
                code = input("Введите код валюты: ").strip()
                if code:
                    self.show_currency_by_code(code)
                else:
                    print("Код не может быть пустым")

            elif choice == "3":
                name = input("Введите название новой группы: ").strip()
                if name:
                    self.create_group(name)
                else:
                    print("Название не может быть пустым")

            elif choice == "4":
                self.show_all_groups()

            elif choice == "5":
                group = input("Введите название группы: ").strip()
                if group:
                    code = input("Введите код валюты: ").strip()
                    if code:
                        self.add_to_group(group, code)
                    else:
                        print("Код не может быть пустым")
                else:
                    print("Название группы не может быть пустым")

            elif choice == "6":
                group = input("Введите название группы: ").strip()
                if group:
                    code = input("Введите код валюты для удаления: ").strip()
                    if code:
                        self.remove_from_group(group, code)
                    else:
                        print("Код не может быть пустым")
                else:
                    print("Название группы не может быть пустым")

            elif choice == "7":
                group = input("Введите название группы: ").strip()
                if group:
                    self.show_group(group)
                else:
                    print("Название группы не может быть пустым")

            elif choice == "8":
                group = input("Введите название группы для удаления: ").strip()
                if group:
                    if group in self.groups:
                        confirm = input(f"Удалить группу '{group}'? (да/нет): ").lower()
                        if confirm in ['да', 'yes', 'y', 'д']:
                            del self.groups[group]
                            self.save_groups()
                            print(f"Группа '{group}' удалена")
                        else:
                            print("Отменено")
                    else:
                        print(f"Группа '{group}' не найдена")
                else:
                    print("Название группы не может быть пустым")

            elif choice == "9":
                print("Обновление данных...")
                if self.get_currency_data():
                    print("Данные обновлены успешно!")
                else:
                    print("Не удалось обновить данные")

            else:
                print("Неверный выбор. Попробуйте снова.")

            input("\nНажмите Enter для продолжения...")


def main():
    monitor = SimpleCurrencyMonitor()
    monitor.run()


if __name__ == "__main__":
    main()