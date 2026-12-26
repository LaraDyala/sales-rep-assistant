# ui/i18n.py – INTERFACE LANGUAGES: English (default), Polish, Ukrainian.
# Every text on screen comes from STRINGS through t("key"). Data values (categories, regions…)
# stay in English in the database and are translated only for display, with label().
import streamlit as st

LANGUAGES = {"en": "EN", "pl": "PL", "uk": "UA"}       # code -> label on the switcher
DEFAULT_LANGUAGE = "en"

STRINGS = {
    # ---------- app shell ----------
    "app.name": {"en": "Rep Assistant", "pl": "Rep Assistant", "uk": "Rep Assistant"},
    "app.tagline": {
        "en": "Sales cockpit for field reps",
        "pl": "Kokpit sprzedaży dla przedstawicieli",
        "uk": "Панель продажів для торгових представників",
    },
    "nav.overview": {"en": "Overview", "pl": "Przegląd", "uk": "Огляд"},
    "nav.customers": {"en": "Customers", "pl": "Klienci", "uk": "Клієнти"},
    "nav.orders": {"en": "Orders", "pl": "Zamówienia", "uk": "Замовлення"},
    "nav.new_order": {"en": "New order", "pl": "Nowe zamówienie", "uk": "Нове замовлення"},
    "sidebar.language": {"en": "Language", "pl": "Język", "uk": "Мова"},
    "sidebar.data": {
        "en": "Data: Kaggle Superstore, 2014\u2060–\u20602017",
        "pl": "Dane: Kaggle Superstore, 2014\u2060–\u20602017",
        "uk": "Дані: Kaggle Superstore, 2014\u2060–\u20602017",
    },
    "sidebar.mode_http": {"en": "Connected to API server", "pl": "Połączono z serwerem API", "uk": "Підключено до сервера API"},
    "sidebar.mode_embedded": {"en": "Demo mode · built-in API", "pl": "Tryb demo · wbudowane API", "uk": "Демо-режим · вбудоване API"},
    "sidebar.preparing": {
        "en": "Preparing data and training the model – first start takes about a minute…",
        "pl": "Przygotowuję dane i trenuję model – pierwsze uruchomienie trwa około minuty…",
        "uk": "Готую дані й навчаю модель – перший запуск триває близько хвилини…",
    },
    "error.api_down": {
        "en": "The API is not responding at {url}.",
        "pl": "API nie odpowiada pod adresem {url}.",
        "uk": "API не відповідає за адресою {url}.",
    },
    "error.api_down_hint": {
        "en": "Start it in a separate terminal: `python -m fastapi dev api.py` – then refresh the page.",
        "pl": "Uruchom je w osobnym terminalu: `python -m fastapi dev api.py` – i odśwież stronę.",
        "uk": "Запустіть в окремому терміналі: `python -m fastapi dev api.py` – і оновіть сторінку.",
    },
    "error.api_status": {
        "en": "The API answered {code}: {detail}",
        "pl": "API odpowiedziało {code}: {detail}",
        "uk": "API відповіло {code}: {detail}",
    },
    "error.field": {"en": "{field}: {msg}", "pl": "{field}: {msg}", "uk": "{field}: {msg}"},

    # ---------- overview ----------
    "overview.eyebrow": {"en": "Superstore · 2014–2017", "pl": "Superstore · 2014–2017", "uk": "Superstore · 2014–2017"},
    "overview.title": {"en": "Sales overview", "pl": "Przegląd sprzedaży", "uk": "Огляд продажів"},
    "overview.lead": {
        "en": "Where the business makes money, where discounts eat the margin, and when customers buy.",
        "pl": "Gdzie firma zarabia, gdzie rabaty zjadają marżę i kiedy klienci kupują.",
        "uk": "Де бізнес заробляє, де знижки з'їдають маржу і коли клієнти купують.",
    },
    "kpi.sales": {"en": "Revenue", "pl": "Przychód", "uk": "Виручка"},
    "kpi.profit": {"en": "Profit", "pl": "Zysk", "uk": "Прибуток"},
    "kpi.margin": {"en": "Margin", "pl": "Marża", "uk": "Маржа"},
    "kpi.loss_share": {"en": "Loss-making lines", "pl": "Linie ze stratą", "uk": "Збиткові рядки"},
    "kpi.loss_share_help": {
        "en": "Share of order lines with negative profit. Every fifth line loses money.",
        "pl": "Odsetek linii zamówień z ujemnym zyskiem. Co piąta linia przynosi stratę.",
        "uk": "Частка рядків замовлень з від'ємним прибутком. Кожен п'ятий рядок у мінусі.",
    },
    "kpi.lines": {
        "en": "{lines} order lines · {customers} customers",
        "pl": "{lines} linii zamówień · {customers} klientów",
        "uk": "{lines} рядків замовлень · {customers} клієнтів",
    },
    "chart.discounts.title": {"en": "Do discounts pay off?", "pl": "Czy rabaty się opłacają?", "uk": "Чи окупаються знижки?"},
    "chart.discounts.sub": {"en": "Margin by discount level", "pl": "Marża według poziomu rabatu", "uk": "Маржа за рівнем знижки"},
    "chart.discounts.insight": {
        "en": "Discounts above 20% turn sales into a loss; above 40% the margin falls to {worst}.",
        "pl": "Rabat powyżej 20 % zamienia sprzedaż w stratę, powyżej 40 % marża spada do {worst}.",
        "uk": "Знижка понад 20 % робить продаж збитковим, понад 40 % маржа падає до {worst}.",
    },
    "chart.losses.title": {"en": "Where we lose money", "pl": "Gdzie tracimy pieniądze", "uk": "Де ми втрачаємо гроші"},
    "chart.losses.sub": {"en": "Sub-categories with negative total profit", "pl": "Podkategorie z ujemnym łącznym zyskiem", "uk": "Підкатегорії з від'ємним сумарним прибутком"},
    "chart.losses.insight": {
        "en": "Only {n} of 17 sub-categories lose money, {top} the most.",
        "pl": "Tylko {n} z 17 podkategorii przynosi stratę, najwięcej {top}.",
        "uk": "Лише {n} із 17 підкатегорій збиткові, найбільше – {top}.",
    },
    "chart.months.title": {"en": "When customers buy", "pl": "Kiedy klienci kupują", "uk": "Коли клієнти купують"},
    "chart.months.sub": {"en": "Revenue by calendar month, all years", "pl": "Przychód według miesiąca, wszystkie lata", "uk": "Виручка за місяцями, усі роки"},
    "chart.months.insight": {
        "en": "Peak season is September, November and December. February is the quietest month – plan visits early in the autumn.",
        "pl": "Szczyt sezonu to wrzesień, listopad i grudzień. Luty jest najspokojniejszy – zaplanuj wizyty wczesną jesienią.",
        "uk": "Пік сезону – вересень, листопад і грудень. Лютий найспокійніший – плануйте візити на початку осені.",
    },
    "chart.insight": {"en": "Insight", "pl": "Wniosek", "uk": "Висновок"},
    "chart.margin_axis": {"en": "Margin, %", "pl": "Marża, %", "uk": "Маржа, %"},
    "chart.profit_axis": {"en": "Profit", "pl": "Zysk", "uk": "Прибуток"},
    "chart.sales_axis": {"en": "Revenue", "pl": "Przychód", "uk": "Виручка"},
    "chart.show_table": {"en": "Show data", "pl": "Pokaż dane", "uk": "Показати дані"},

    # ---------- customers ----------
    "customers.eyebrow": {"en": "Plan your week", "pl": "Zaplanuj tydzień", "uk": "Сплануйте тиждень"},
    "orders.eyebrow": {"en": "Order book", "pl": "Rejestr zamówień", "uk": "Журнал замовлень"},
    "new.eyebrow": {"en": "Discount check", "pl": "Kontrola rabatu", "uk": "Перевірка знижки"},
    "customers.title": {"en": "Customers", "pl": "Klienci", "uk": "Клієнти"},
    "customers.lead": {
        "en": "Who to call this week and who matters most.",
        "pl": "Do kogo zadzwonić w tym tygodniu i kto jest najważniejszy.",
        "uk": "Кому подзвонити цього тижня і хто найважливіший.",
    },
    "customers.call_list": {"en": "Call list", "pl": "Lista telefonów", "uk": "Список дзвінків"},
    "customers.call_list_sub": {
        "en": "Customers without an order for longer than the selected period",
        "pl": "Klienci bez zamówienia dłużej niż wybrany okres",
        "uk": "Клієнти без замовлень довше за вибраний період",
    },
    "customers.period": {"en": "No orders for", "pl": "Brak zamówień od", "uk": "Без замовлень"},
    "customers.months": {"en": "{n} months", "pl": "{n} mies.", "uk": "{n} міс."},
    "customers.count": {"en": "Customers to call", "pl": "Klienci do kontaktu", "uk": "Клієнти для дзвінка"},
    "customers.none": {
        "en": "Nobody has been quiet that long. Try a shorter period.",
        "pl": "Nikt nie milczy tak długo. Wybierz krótszy okres.",
        "uk": "Ніхто не мовчить так довго. Оберіть коротший період.",
    },
    "customers.top": {"en": "Top customers", "pl": "Najwięksi klienci", "uk": "Найбільші клієнти"},
    "customers.top_sub": {"en": "By revenue, with profit", "pl": "Według przychodu, z zyskiem", "uk": "За виручкою, з прибутком"},
    "customers.top_n": {"en": "Show", "pl": "Pokaż", "uk": "Показати"},
    "customers.top_insight": {
        "en": "The top 10 bring only {share} of revenue – the business does not depend on a few accounts. Watch for big customers with negative profit: that is the discount effect.",
        "pl": "Top 10 daje tylko {share} przychodu – firma nie zależy od kilku kont. Uważaj na dużych klientów z ujemnym zyskiem: to efekt rabatów.",
        "uk": "Топ-10 дають лише {share} виручки – бізнес не залежить від кількох клієнтів. Зверніть увагу на великих клієнтів зі збитком: це ефект знижок.",
    },

    # ---------- orders ----------
    "orders.title": {"en": "Orders", "pl": "Zamówienia", "uk": "Замовлення"},
    "orders.lead": {"en": "Browse and filter order lines.", "pl": "Przeglądaj i filtruj linie zamówień.", "uk": "Переглядайте й фільтруйте рядки замовлень."},
    "orders.all": {"en": "All", "pl": "Wszystkie", "uk": "Усі"},
    "orders.source_kaggle": {"en": "Dataset", "pl": "Zbiór danych", "uk": "Датасет"},
    "orders.source_user": {"en": "Added by me", "pl": "Dodane przeze mnie", "uk": "Додані мною"},
    "orders.rows": {"en": "Rows", "pl": "Wiersze", "uk": "Рядків"},
    "orders.empty": {
        "en": "No orders match these filters. Try widening them.",
        "pl": "Brak zamówień dla tych filtrów. Spróbuj je poszerzyć.",
        "uk": "За цими фільтрами замовлень немає. Спробуйте їх розширити.",
    },
    "orders.manage": {"en": "Delete an order I added", "pl": "Usuń dodane przeze mnie zamówienie", "uk": "Видалити додане мною замовлення"},
    "orders.manage_hint": {
        "en": "Dataset rows are history and cannot be deleted.",
        "pl": "Wierszy ze zbioru danych nie można usuwać – to historia.",
        "uk": "Рядки датасету – це історія, їх не видаляють.",
    },
    "orders.delete": {"en": "Delete", "pl": "Usuń", "uk": "Видалити"},
    "orders.deleted": {"en": "Order {order} deleted", "pl": "Usunięto zamówienie {order}", "uk": "Замовлення {order} видалено"},
    "orders.delete_failed": {"en": "Could not delete: {detail}", "pl": "Nie udało się usunąć: {detail}", "uk": "Не вдалося видалити: {detail}"},

    # ---------- new order ----------
    "new.title": {"en": "New order", "pl": "Nowe zamówienie", "uk": "Нове замовлення"},
    "new.lead": {
        "en": "Check the discount before you promise it to the customer.",
        "pl": "Sprawdź rabat, zanim obiecasz go klientowi.",
        "uk": "Перевірте знижку, перш ніж пообіцяти її клієнту.",
    },
    "new.section_customer": {"en": "Customer", "pl": "Klient", "uk": "Клієнт"},
    "new.section_product": {"en": "Product and price", "pl": "Produkt i cena", "uk": "Товар і ціна"},
    "new.customer": {"en": "Customer", "pl": "Klient", "uk": "Клієнт"},
    "new.date": {"en": "Order date", "pl": "Data zamówienia", "uk": "Дата замовлення"},
    "new.region": {"en": "Region", "pl": "Region", "uk": "Регіон"},
    "new.category": {"en": "Category", "pl": "Kategoria", "uk": "Категорія"},
    "new.sub_category": {"en": "Sub-category", "pl": "Podkategoria", "uk": "Підкатегорія"},
    "new.sales": {"en": "Amount, $", "pl": "Kwota, $", "uk": "Сума, $"},
    "new.quantity": {"en": "Quantity", "pl": "Ilość", "uk": "Кількість"},
    "new.discount": {"en": "Discount, %", "pl": "Rabat, %", "uk": "Знижка, %"},
    "new.profit": {"en": "Profit, $ (optional)", "pl": "Zysk, $ (opcjonalnie)", "uk": "Прибуток, $ (необов'язково)"},
    "new.profit_help": {
        "en": "Leave empty if you do not know it yet – the margin will not be calculated.",
        "pl": "Zostaw puste, jeśli jeszcze go nie znasz – marża nie zostanie policzona.",
        "uk": "Залиште порожнім, якщо ще не знаєте – маржа не рахуватиметься.",
    },
    "new.save": {"en": "Save order", "pl": "Zapisz zamówienie", "uk": "Зберегти замовлення"},
    "new.saved": {
        "en": "Order {order} saved for {customer}. It is already in the analytics.",
        "pl": "Zamówienie {order} zapisane dla {customer}. Jest już w analityce.",
        "uk": "Замовлення {order} збережено для {customer}. Воно вже в аналітиці.",
    },
    "new.check_title": {"en": "Discount check", "pl": "Kontrola rabatu", "uk": "Перевірка знижки"},
    "new.check_sub": {
        "en": "Updates as you change the order",
        "pl": "Aktualizuje się przy każdej zmianie",
        "uk": "Оновлюється з кожною зміною",
    },
    "new.check_empty": {
        "en": "Enter an amount above 0 to see the loss risk.",
        "pl": "Wpisz kwotę większą od 0, aby zobaczyć ryzyko straty.",
        "uk": "Введіть суму більшу за 0, щоб побачити ризик збитку.",
    },
    "risk.high": {"en": "Likely loss", "pl": "Prawdopodobna strata", "uk": "Імовірний збиток"},
    "risk.ok": {"en": "Looks profitable", "pl": "Wygląda na zyskowne", "uk": "Схоже на прибуткове"},
    "risk.score": {"en": "Loss risk", "pl": "Ryzyko straty", "uk": "Ризик збитку"},
    "risk.threshold": {"en": "warning from {value}", "pl": "ostrzeżenie od {value}", "uk": "попередження від {value}"},
    "risk.safe": {"en": "Largest safe discount: {value}", "pl": "Największy bezpieczny rabat: {value}", "uk": "Найбільша безпечна знижка: {value}"},
    "risk.no_safe": {
        "en": "No discount is safe for this product at this price.",
        "pl": "Dla tego produktu i ceny żaden rabat nie jest bezpieczny.",
        "uk": "Для цього товару за цієї ціни жодна знижка не безпечна.",
    },
    "risk.apply": {"en": "Apply {value} discount", "pl": "Zastosuj rabat {value}", "uk": "Застосувати знижку {value}"},
    "risk.curve": {"en": "Risk by discount", "pl": "Ryzyko według rabatu", "uk": "Ризик за знижкою"},
    "risk.curve_threshold": {"en": "Warning threshold", "pl": "Próg ostrzeżenia", "uk": "Поріг попередження"},
    "risk.curve_current": {"en": "Your discount", "pl": "Twój rabat", "uk": "Ваша знижка"},
    "risk.footnote": {
        "en": "In testing the model caught {recall} of loss-making lines. It is a hint – you make the call.",
        "pl": "W testach model wychwycił {recall} linii ze stratą. To podpowiedź – decyzja należy do Ciebie.",
        "uk": "На перевірці модель упіймала {recall} збиткових рядків. Це підказка – рішення ухвалюєте ви.",
    },

    # ---------- table columns ----------
    "col.customer": {"en": "Customer", "pl": "Klient", "uk": "Клієнт"},
    "col.segment": {"en": "Segment", "pl": "Segment", "uk": "Сегмент"},
    "col.last_order": {"en": "Last order", "pl": "Ostatnie zamówienie", "uk": "Останнє замовлення"},
    "col.days": {"en": "Days without orders", "pl": "Dni bez zamówień", "uk": "Днів без замовлень"},
    "col.sales": {"en": "Revenue", "pl": "Przychód", "uk": "Виручка"},
    "col.share": {"en": "Share of revenue", "pl": "Udział w przychodzie", "uk": "Частка виручки"},
    "col.profit": {"en": "Profit", "pl": "Zysk", "uk": "Прибуток"},
    "col.orders": {"en": "Orders", "pl": "Zamówienia", "uk": "Замовлень"},
    "col.date": {"en": "Date", "pl": "Data", "uk": "Дата"},
    "col.order_id": {"en": "Order", "pl": "Zamówienie", "uk": "Замовлення"},
    "col.region": {"en": "Region", "pl": "Region", "uk": "Регіон"},
    "col.category": {"en": "Category", "pl": "Kategoria", "uk": "Категорія"},
    "col.sub_category": {"en": "Sub-category", "pl": "Podkategoria", "uk": "Підкатегорія"},
    "col.quantity": {"en": "Qty", "pl": "Ilość", "uk": "К-сть"},
    "col.discount": {"en": "Discount", "pl": "Rabat", "uk": "Знижка"},
    "col.margin": {"en": "Margin", "pl": "Marża", "uk": "Маржа"},
    "col.source": {"en": "Source", "pl": "Źródło", "uk": "Джерело"},

    # ---------- data values shown in the UI ----------
    "band.none": {"en": "No discount", "pl": "Bez rabatu", "uk": "Без знижки"},
    "band.0-20": {"en": "Up to 20%", "pl": "Do 20 %", "uk": "До 20 %"},
    "band.21-40": {"en": "21–40%", "pl": "21–40 %", "uk": "21–40 %"},
    "band.40+": {"en": "Over 40%", "pl": "Powyżej 40 %", "uk": "Понад 40 %"},
    "cat.Furniture": {"en": "Furniture", "pl": "Meble", "uk": "Меблі"},
    "cat.Office Supplies": {"en": "Office Supplies", "pl": "Artykuły biurowe", "uk": "Канцтовари"},
    "cat.Technology": {"en": "Technology", "pl": "Technologia", "uk": "Техніка"},
    "sub.Bookcases": {"en": "Bookcases", "pl": "Regały", "uk": "Книжкові шафи"},
    "sub.Chairs": {"en": "Chairs", "pl": "Krzesła", "uk": "Крісла"},
    "sub.Furnishings": {"en": "Furnishings", "pl": "Wyposażenie", "uk": "Предмети інтер'єру"},
    "sub.Tables": {"en": "Tables", "pl": "Stoły", "uk": "Столи"},
    "sub.Appliances": {"en": "Appliances", "pl": "Urządzenia", "uk": "Побутова техніка"},
    "sub.Art": {"en": "Art", "pl": "Artykuły plastyczne", "uk": "Товари для творчості"},
    "sub.Binders": {"en": "Binders", "pl": "Segregatory", "uk": "Папки-реєстратори"},
    "sub.Envelopes": {"en": "Envelopes", "pl": "Koperty", "uk": "Конверти"},
    "sub.Fasteners": {"en": "Fasteners", "pl": "Spinacze i zszywki", "uk": "Скріпки й скоби"},
    "sub.Labels": {"en": "Labels", "pl": "Etykiety", "uk": "Етикетки"},
    "sub.Paper": {"en": "Paper", "pl": "Papier", "uk": "Папір"},
    "sub.Storage": {"en": "Storage", "pl": "Przechowywanie", "uk": "Зберігання"},
    "sub.Supplies": {"en": "Supplies", "pl": "Materiały", "uk": "Приладдя"},
    "sub.Accessories": {"en": "Accessories", "pl": "Akcesoria", "uk": "Аксесуари"},
    "sub.Copiers": {"en": "Copiers", "pl": "Kopiarki", "uk": "Копіювальні апарати"},
    "sub.Machines": {"en": "Machines", "pl": "Maszyny biurowe", "uk": "Офісна техніка"},
    "sub.Phones": {"en": "Phones", "pl": "Telefony", "uk": "Телефони"},
    "region.Central": {"en": "Central", "pl": "Centrum", "uk": "Центр"},
    "region.East": {"en": "East", "pl": "Wschód", "uk": "Схід"},
    "region.South": {"en": "South", "pl": "Południe", "uk": "Південь"},
    "region.West": {"en": "West", "pl": "Zachód", "uk": "Захід"},
    "segment.Consumer": {"en": "Consumer", "pl": "Klient indywidualny", "uk": "Приватний клієнт"},
    "segment.Corporate": {"en": "Corporate", "pl": "Firma", "uk": "Компанія"},
    "segment.Home Office": {"en": "Home Office", "pl": "Biuro domowe", "uk": "Домашній офіс"},
    "source.kaggle": {"en": "Dataset", "pl": "Zbiór danych", "uk": "Датасет"},
    "source.user": {"en": "Added by me", "pl": "Dodane przeze mnie", "uk": "Додане мною"},
    "field.customer_id": {"en": "Customer", "pl": "Klient", "uk": "Клієнт"},
    "field.order_date": {"en": "Order date", "pl": "Data zamówienia", "uk": "Дата замовлення"},
    "field.region": {"en": "Region", "pl": "Region", "uk": "Регіон"},
    "field.category": {"en": "Category", "pl": "Kategoria", "uk": "Категорія"},
    "field.sub_category": {"en": "Sub-category", "pl": "Podkategoria", "uk": "Підкатегорія"},
    "field.sales": {"en": "Amount", "pl": "Kwota", "uk": "Сума"},
    "field.quantity": {"en": "Quantity", "pl": "Ilość", "uk": "Кількість"},
    "field.discount": {"en": "Discount", "pl": "Rabat", "uk": "Знижка"},
    "field.profit": {"en": "Profit", "pl": "Zysk", "uk": "Прибуток"},
}

MONTHS = {
    "en": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    "pl": ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"],
    "uk": ["січ", "лют", "бер", "кві", "тра", "чер", "лип", "сер", "вер", "жов", "лис", "гру"],
}


def lang():
    """Current language code; English until the user picks another one."""
    return st.session_state.get("lang", DEFAULT_LANGUAGE)


def t(key, **values):
    """Text for the current language. Unknown key -> the key itself, so a gap is visible, not a crash."""
    texts = STRINGS.get(key)
    if texts is None:
        return key
    text = texts.get(lang(), texts[DEFAULT_LANGUAGE])
    return text.format(**values) if values else text


def label(kind, value):
    """Display name of a data value: label("cat", "Furniture") -> "Meble" in Polish."""
    key = f"{kind}.{value}"
    return t(key) if key in STRINGS else value


def month_name(number):
    """'11' -> 'Nov' / 'lis' / 'лис'."""
    return MONTHS[lang()][int(number) - 1]
