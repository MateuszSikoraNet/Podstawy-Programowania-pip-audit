# Podstawy Programowania - bezpieczeństwo zależności z pip-audit

Ćwiczenia dotyczące wyszukiwania podatności w zależnościach narzędziem
[pip-audit](https://github.com/pypa/pip-audit) i aktualizacji pakietów w [uv](https://docs.astral.sh/uv/)
z przedmiotu Podstawy Programowania.

## Jak utworzyć własne repozytorium z tego szablonu

Zanim rozpoczniesz rozwiązywanie zadań, musisz utworzyć własną kopię tego projektu na swoim koncie GitHub. Projekt ten jest przygotowany jako **szablon (template)**. Aby to zrobić, postępuj zgodnie z poniższymi krokami:

1. Upewnij się, że jesteś zalogowany na swoje konto GitHub.
2. Na stronie głównej tego repozytorium (nad listą plików, po prawej stronie) znajdź i kliknij zielony przycisk **"Use this template"**.
3. Z rozwijanego menu wybierz opcję **"Create a new repository"**.
4. W formularzu tworzenia nowego repozytorium:
   * **Owner:** Wybierz swoje konto studenta.
   * **Repository name:** Nazwij swoje repozytorium zgodnie z następującym szablonem `grupa-nralbumu-Nazwisko-Imie-pip-audit` (np. `INF-1-12-26-27Z-12345-Sikora-Mateusz-pip-audit`).
   * **Privacy:** Wybierz **Public** (publiczne).
5. Kliknij przycisk **"Create repository from template"** na dole strony.
6. GitHub wygeneruje dla Ciebie nowe repozytorium, zawierające wszystkie pliki z tego szablonu, ale z czystą historią commitów.
7. Otwórz terminal, sklonuj swoje **nowo utworzone** repozytorium na dysk (`git clone <link-do-twojego-repo>`) i przejdź do instrukcji poniżej.

## Jaki jest cel

W pliku `src/counter.py` jest krótki program: **licznik odwiedzin zapisany w pliku tekstowym**. Kilka programów
może zwiększać ten sam licznik w tym samym momencie, więc kod używa pakietu
[filelock](https://py-filelock.readthedocs.io/). Blokada pliku sprawia, że tylko jeden program naraz czyta
i zapisuje licznik, dzięki czemu żadna wizyta nie ginie.

**Kod działa poprawnie** - wszystkie testy przechodzą. Problem leży w zależności: projekt używa
`filelock` w wersji **4.2.12**, w której znaleziono **30 znanych podatności** (luk bezpieczeństwa).
Wszystkie zostały naprawione w wersji **4.3.0**.

Twoim zadaniem jest **zaktualizować pakiet `filelock` za pomocą uv** tak, aby `pip-audit` nie znajdował
żadnej podatności, a testy dalej przechodziły.

Zadanie jest zaliczone, gdy:

* `pip-audit` nie znajduje **żadnej** podatności w zależnościach z `uv.lock`,
* wszystkie testy przechodzą,
* **kodu w `src` ani testów nie zmieniasz** - zmieniasz tylko zależności (`pyproject.toml` i `uv.lock`),
  i to **za pomocą poleceń uv**, a nie ręcznie.

Potrzebujesz **aktualnej wersji uv**. Pythona 3.12, 3.13 lub 3.14 uv znajdzie na komputerze,
a jeśli go nie ma, **sam go pobierze**. CI działa na wszystkich trzech wersjach.

## Struktura repozytorium

| Plik | Co zawiera |
|---|---|
| `src/counter.py` | licznik odwiedzin używający `filelock` (**nie zmieniaj go**) |
| `tests/test_counter.py` | testy licznika (**nie zmieniaj ich**) |
| `pyproject.toml` | konfiguracja projektu: zależność `filelock==4.2.12` oraz `pip-audit` i `pytest` w grupie `dev` - **tu zmienia się wymaganie** |
| `uv.lock` | dokładne wersje wszystkich pakietów - **tu zmienia się zainstalowana wersja** |
| `.github/workflows/pip-audit.yml` | CI uruchamiające testy i `pip-audit` |

## Czym jest podatność i pip-audit

**Podatność** (ang. *vulnerability*) to błąd w programie, który atakujący może wykorzystać, np. żeby odczytać
lub nadpisać cudze pliki. Znane podatności dostają identyfikator **CVE** (np. `CVE-2026-144352`)
i trafiają do publicznych baz danych, np. [PyPI Advisory Database](https://github.com/pypa/advisory-database)
i [OSV](https://osv.dev/).

Twój kod może być bezbłędny, a program i tak będzie podatny, jeśli używa pakietu z luką. Dlatego trzeba
regularnie sprawdzać **zależności**.

`pip-audit` bierze listę pakietów z ich wersjami i sprawdza każdy w bazie podatności. Wynik wygląda tak:

```
Found 30 known vulnerabilities in 1 package
Name     Version ID              Fix Versions
-------- ------- --------------- ------------
filelock 4.2.12  CVE-2026-144352 4.3.0
filelock 4.2.12  CVE-2026-144336 4.3.0
...
```

| Kolumna | Znaczenie |
|---|---|
| `Name` | nazwa pakietu |
| `Version` | wersja, której używa projekt |
| `ID` | identyfikator podatności. Jej opis znajdziesz, wpisując go w wyszukiwarkę lub na https://osv.dev/ |
| `Fix Versions` | wersje, w których podatność naprawiono. Aktualizacja do **co najmniej** tej wersji usuwa lukę |

Dokumentacja:

* https://github.com/pypa/pip-audit
* https://docs.astral.sh/uv/concepts/projects/dependencies/
* https://docs.astral.sh/uv/concepts/projects/sync/#upgrading-locked-package-versions
* https://docs.astral.sh/uv/concepts/projects/export/

## Jak uv zapisuje wersje pakietów

uv zapisuje zależności w **dwóch** miejscach i warto rozumieć różnicę:

| Plik | Co zawiera | Przykład |
|---|---|---|
| `pyproject.toml` | **wymaganie**: jakie wersje są dopuszczalne | `filelock==4.2.12` (tylko ta), `filelock>=4.3.0` (ta lub nowsza) |
| `uv.lock` | **konkretna wersja** wybrana spośród dopuszczalnych, z sumami kontrolnymi plików | `version = "4.2.12"` |

`uv sync` instaluje dokładnie to, co jest w `uv.lock`, więc każdy (Ty, prowadzący, CI) ma te same wersje.

Na co uważać:

* **`uv lock --upgrade` tu nie pomoże.** Szuka najnowszej wersji **dopuszczalnej przez `pyproject.toml`**,
  a wymaganie `==4.2.12` dopuszcza tylko jedną. Spróbuj - wersja `filelock` w `uv.lock` się nie zmieni. Trzeba zmienić wymaganie.
* **Nie edytuj `uv.lock` ręcznie.** Zawiera sumy kontrolne pakietów. Zawsze zmieniaj go poleceniami uv.
* **Wymaganie powinno wykluczać podatne wersje.** Samo podniesienie wersji w `uv.lock` przy wymaganiu,
  które nadal dopuszcza `4.2.12`, pozwoli komuś w przyszłości wrócić do podatnej wersji.
  Najmniejsza bezpieczna wersja to ta z kolumny `Fix Versions`.
* **Aktualizacja może zepsuć program.** Nowa wersja pakietu może działać inaczej. Dlatego po aktualizacji
  zawsze uruchamiasz testy.

## Przygotowanie środowiska

Wszystkie komendy uruchamiaj **z głównego katalogu repozytorium**.

Zainstaluj uv (jednorazowo, globalnie dla użytkownika) zgodnie z instrukcją w dokumentacji:
https://docs.astral.sh/uv/getting-started/installation/

Sprawdź instalację:

```bash
uv --version                     # powinno pokazać uv 0.x.y
```

**Nie tworzysz** ręcznie `venv`. uv samo zakłada wirtualne środowisko projektu w katalogu `.venv`
i instaluje do niego `filelock` oraz `pip-audit` i `pytest` (grupa `dev` instaluje się domyślnie):

```bash
uv sync
```

Polecenia uruchamiasz w tym środowisku przez `uv run ...` (np. `uv run pytest`).
Środowisko leży w katalogu `.venv` (przydaje się do wskazania interpretera w IDE). Nie commitujesz go -
jest w `.gitignore`.

## Jak uruchomić pip-audit

`pip-audit` sprawdza listę pakietów w formacie `requirements.txt`. Najpierw wyeksportuj z `uv.lock` pakiety,
których potrzebuje program (bez narzędzi z grupy `dev`), a potem sprawdź je:

```bash
uv export --no-dev --no-emit-project --format requirements.txt --output-file requirements.txt
uv run pip-audit --strict --disable-pip --require-hashes -r requirements.txt
```

| Flaga | Znaczenie |
|---|---|
| `--no-dev` | pomija grupę `dev` (`pip-audit`, `pytest`) - sprawdzamy to, czego używa program |
| `--no-emit-project` | pomija sam projekt - to nie jest pakiet z PyPI |
| `--strict` | błąd, gdy któregoś pakietu nie da się sprawdzić |
| `--disable-pip`, `--require-hashes` | sprawdza dokładnie wersje z pliku, bez ponownego rozwiązywania zależności |

Na początku pracy `pip-audit` znajdzie **30 podatności** w `filelock 4.2.12`. Na końcu ma wypisać:

```
No known vulnerabilities found
```

Plik `requirements.txt` jest tymczasowy i jest w `.gitignore` - nie commitujesz go. Po każdej zmianie
zależności wyeksportuj go ponownie.

Przydatne polecenia uv:

```bash
uv tree                          # drzewo zależności z zainstalowanymi wersjami
uv tree --outdated               # dodatkowo pokazuje, które pakiety mają nowsze wersje
uv pip show filelock             # wersja filelock zainstalowana w .venv
```

## Jak uruchomić testy

```bash
uv run pytest -v
```

Flaga `-v` (verbose) wypisuje nazwy testów. Bez niej zobaczysz tylko kropki.
Testy przechodzą już na starcie i **mają przechodzić także po aktualizacji**.

## Tryb pracy krok po kroku

1. Zainstaluj środowisko: `uv sync`.
2. Uruchom testy: `uv run pytest -v`. Wszystkie są zielone.
3. Uruchom `pip-audit` (dwa polecenia wyżej) i przeczytaj raport: który pakiet, w jakiej wersji
   i od której wersji jest naprawiony. Sprawdź opis jednej z podatności na https://osv.dev/.
4. Sprawdź, gdzie jest zapisana wersja pakietu: `pyproject.toml` (wymaganie) i `uv.lock` (konkretna wersja).
5. Spróbuj `uv lock --upgrade` i sprawdź `git diff uv.lock`. Zastanów się, dlaczego wersja `filelock` się nie zmieniła.
6. Zmień wymaganie na wersję bez podatności **poleceniem uv**, które zaktualizuje jednocześnie
   `pyproject.toml`, `uv.lock` i `.venv` (podpowiedź: to samo polecenie, którym dodaje się zależność
   do projektu - https://docs.astral.sh/uv/concepts/projects/dependencies/#adding-dependencies).
7. Sprawdź w `git diff`, co się zmieniło w `pyproject.toml` i `uv.lock`.
8. Uruchom testy i `pip-audit` jeszcze raz. Testy mają być zielone, a podatności - zero.
9. Zrzuć pracę do Gita i wyślij na GitHub
   (np. `git add pyproject.toml uv.lock && git commit -m "Aktualizacja filelock - poprawki bezpieczeństwa" && git push`).

## CI

Każdy push odpala automatycznie workflow GitHub Actions
(`.github/workflows/pip-audit.yml`) osobno dla Pythona 3.12, 3.13 i 3.14. Workflow:

1. instaluje uv i wybraną wersję Pythona,
2. instaluje pakiety dokładnie w wersjach z `uv.lock` (`uv sync --locked`),
3. uruchamia testy (`pytest`),
4. eksportuje zależności programu z `uv.lock` do `requirements.txt`,
5. sprawdza je `pip-audit`.

Jeśli którykolwiek test nie przechodzi **albo** `pip-audit` znajdzie choć jedną podatność, CI jest czerwone.
`uv sync --locked` kończy się błędem, gdy `uv.lock` nie zgadza się z `pyproject.toml` - np. gdy zmienisz
wymaganie ręcznie i zapomnisz zaktualizować `uv.lock`.

Workflow uruchamia się też **raz w tygodniu sam z siebie**, bo nowe podatności są publikowane cały czas.
Projekt, który dziś jest bezpieczny, za miesiąc może już nie być - wtedy CI zrobi się czerwone
bez żadnej zmiany w kodzie i trzeba będzie znowu zaktualizować zależności.

Na starcie CI jest czerwone - to normalne. Zadanie jest skończone,
gdy **CI jest zielone na wszystkich trzech wersjach Pythona**.
