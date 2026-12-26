# Rep Assistant – kokpit sprzedaży dla przedstawicieli handlowych

[English](README.md) · **Polski**

Przedstawiciele handlowi codziennie dają rabaty, często bez wiedzy, czy zamówienie nadal przyniesie zysk.
Rep Assistant pokazuje, gdzie firma zarabia, a gdzie rabaty zjadają marżę. Mówi też, do kogo zadzwonić w tym tygodniu,
i **sprawdza rabat, zanim przedstawiciel go obieca**. Model uczenia maszynowego ocenia ryzyko straty na linii
zamówienia i podpowiada największy bezpieczny rabat.

Interfejs działa po angielsku, polsku i ukraińsku. Projektowałam go z myślą o tablecie, bo handlowcy pracują głównie w trasie.

![Przegląd](docs/screens/overview_pl_light.png)

| Nowe zamówienie z kontrolą rabatu na żywo | Tablet, pion |
|---|---|
| ![Nowe zamówienie](docs/screens/new-order_pl_light.png) | ![Tablet](docs/screens/new-order_en_light_tablet-portrait.png) |

## Co robi

| Strona | Dla przedstawiciela |
|---|---|
| **Przegląd** | Przychód, zysk, marża i odsetek linii ze stratą. Trzy wykresy odpowiadają na trzy pytania: czy rabaty się opłacają, gdzie tracimy pieniądze i kiedy klienci kupują. Każdy wykres ma jednozdaniowy wniosek i tabelę z danymi. |
| **Klienci** | Lista telefonów do klientów, którzy przestali zamawiać (6–24 miesiące), oraz najwięksi klienci z udziałem w przychodzie i zyskiem. |
| **Zamówienia** | Linie zamówień z filtrami i usuwanie zamówień dodanych przez siebie. |
| **Nowe zamówienie** | Formularz i kontrola rabatu obok siebie. Każda zmiana aktualizuje ryzyko straty, krzywą ryzyka według rabatu i największy bezpieczny rabat. Jednym dotknięciem można zastosować bezpieczny rabat. |

## Najważniejsze wnioski z danych

| Pytanie | Odpowiedź |
|---|---|
| Czy rabaty się opłacają? | Nie. Marża bez rabatu wynosi 29,5 %, do 20 % – 11,9 %, przy 21–40 % – −15,3 %, powyżej 40 % – −77,4 %. |
| Które podkategorie przynoszą stratę? | 3 z 17: stoły (−17,7 tys. $), regały (−3,5 tys. $) i materiały (−1,2 tys. $). |
| Kto jest największym klientem? | Top 10 daje tylko 6,7 % przychodu. Największy klient, Sean Miller, przynosi stratę. |
| Kiedy klienci kupują? | W listopadzie, grudniu i wrześniu. Najsłabszy miesiąc to luty. |
| Kto przestał kupować? | 99 z 793 klientów nie zamawia od ponad roku. |

## Model: czy ta linia zamówienia przyniesie stratę?

Co piąta linia zamówienia (18,7 %) przynosi stratę. Przedstawiciel powinien wiedzieć o tym przed transakcją, póki rabat można jeszcze zmienić.

- **Co przewiduje:** 1 – zysk będzie ujemny, 0 – nie będzie.
- **Na podstawie:** kategorii, podkategorii, kwoty i rabatu – czterech rzeczy, które przedstawiciel wpisuje w formularzu. Zysk nie jest wejściem, bo przed sprzedażą nikt go nie zna.
- **Model:** Random Forest (200 drzew, głębokość ≤ 12) w `Pipeline` scikit-learn z kodowaniem one-hot. Uczony na 80 % wierszy, 20 % odłożone do testu.

| Na odłożonych 20 % | Wychwycone straty (recall) | Trafne ostrzeżenia (precision) |
|---|---|---|
| Model, próg 0,5 | 95,7 % | 71,3 % |
| Reguła „rabat ≥ 30 %” | 72,5 % | 96,4 % |

Model wychwytuje więcej strat niż prosta reguła, zwłaszcza przy rabatach 15–20 %, gdzie reguła milczy.
Ceną jest więcej fałszywych alarmów, ale przeoczona strata kosztuje więcej niż dodatkowe sprawdzenie rabatu. ROC AUC wynosi 0,986.

**Bezpieczny rabat.** API ocenia ten sam produkt przy rabacie 0, 10, 15, 20, 30, 40 i 50 % i zwraca największy rabat bez ostrzeżenia.
Przykład: krzesło za 450 $ z rabatem 30 % ma ryzyko straty 97 %; bezpieczny rabat to 10 %.

**Ograniczenia.** Dane pochodzą z jednej amerykańskiej sieci, lata 2014–2017. Dla innych rynków i nowych produktów ocena
nie jest wiarygodna. Gdy zmieni się polityka cenowa, model trzeba nauczyć od nowa. Ryzyko to ocena, a nie dokładne
prawdopodobieństwo: rzadkie straty dostały w nauce większą wagę (`class_weight="balanced"`). Decyzję podejmuje człowiek.

## Jak to jest zbudowane

```
data/*.csv ─> prepare.py ─> db/superstore.db <─ api.py (FastAPI) <─ ui/client.py <─ streamlit_app.py + ui/
 surowe dane   czyszczenie    SQLite              REST + model        HTTP lub wbudowane   strony, motyw, EN/PL/UA
                                 └─> train_model.py ─> model/loss_model.joblib
```

Interfejs nigdy nie czyta bazy: każda liczba przychodzi z API. API może działać jako osobny serwer albo wewnątrz
procesu Streamlit, na potrzeby wersji demo online (`ui/client.py`). W trybie demo pierwsze uruchomienie tworzy bazę i uczy model.

Opis plików, API i danych: [README po angielsku](README.md#how-it-is-built). Decyzje projektowe: [DESIGN.md](DESIGN.md) (po ukraińsku).

## Uruchomienie

Python 3.11 lub nowszy. Pobierz `Sample - Superstore.csv` ze [zbioru na Kaggle](https://www.kaggle.com/datasets/vivek468/superstore-dataset-final) do folderu `data/` (nie ma go w repozytorium). Potem w Windows, z folderu projektu:

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m streamlit run streamlit_app.py
```

To wszystko: przy pierwszym uruchomieniu aplikacja buduje bazę i uczy model (około minuty).
Otwiera się pod adresem http://localhost:8501. Link może wybrać język: `?lang=pl` lub `?lang=uk`.

Testy (potrzebują bazy i modelu):

```powershell
python -m pytest -q
```

## Skąd ten projekt

To mój projekt końcowy w programie UNITAR *Digital Upskilling for Ukrainian Women*, ścieżka *AI Programming using Python*.
Szukanie modelu (EDA, sześć algorytmów, strojenie, analiza błędów) jest w
[zadaniu domowym 9](https://github.com/LaraDyala/unitar-ai-python/tree/main/lesson9). Ta wersja dodaje nowy interfejs
zaprojektowany pod tablet, trzy języki i wbudowane API do wersji demo online. Jak używałam AI: [AI_USAGE.md](AI_USAGE.md).
