# tramwajowy.pl

Blog tramwajowy ("Sygnał do odjazdu podrywa nawet paralityka do biegu") na generatorze stron statycznych Hugo. Szablon odwzorowuje makietę (`mockup-tramwajowy.html`), a adresy wpisów są takie jak w WordPressie: `https://tramwajowy.pl/niecierpliwa.html`.

Projekt był testowany na Hugo 0.147.7 (domyślna wersja na Cloudflare Pages) oraz 0.170.1. Działa na obu, a zwykła wersja Hugo (nie "extended") też wystarczy. Przy nowszym Hugo mogą pojawić się ostrzeżenia o przestarzałych nazwach (`languageCode`, `site.Data`). Nie psują budowania strony.

## Co jest w środku

| Gdzie | Co |
|---|---|
| `hugo.toml` | konfiguracja: adresy, menu, linki do Facebooka i Instagrama, hasło |
| `content/posts/` | wpisy (jeden plik `.md` na wpis, nazwa pliku = adres wpisu) |
| `content/kontakt.md`, `content/polityka-cookies.md` | strony statyczne, **do uzupełnienia** (na razie "Strona w przygotowaniu") |
| `data/galeria.yaml` + `assets/galeria/` | galeria: lista zdjęć z podpisami (pliki w `assets/galeria/`) |
| `data/comments/` | przeniesione komentarze, jeden plik JSON na wpis |
| `static/wp-content/uploads/` | tu trafiają zdjęcia z WordPressa, pod tą samą ścieżką co dawniej |
| `static/_redirects` | przekierowania (kanał RSS `/feed` → `/index.xml`) |
| `layouts/`, `assets/css/main.css` | szablon i style z makiety |
| `tools/wp2hugo.py` | skrypt migracji z eksportu WordPressa |

## Migracja z WordPressa

1. W WordPressie: Narzędzia → Eksport → Wszystkie treści → pobierz plik `.xml`.
2. Z katalogu projektu:

   ```
   pip install markdownify
   python tools/wp2hugo.py eksport.xml --pages
   ```

   Skrypt zapisuje wpisy do `content/posts/`, zatwierdzone komentarze do `data/comments/`, a także nazwy kategorii i tagów. Adresy mailowe, adresy IP i strony autorów komentarzy nie są przenoszone. Szkice, prywatne wpisy, pingbacki i niezatwierdzone komentarze są pomijane. Przy opcji `--pages` zapisuje też strony statyczne (Kontakt, Polityka cookies) do `content/`. Z wpisów usuwa stare skrypty reklamowe Google. Skróty typu `[gallery]` nie są przenoszone, skrypt ostrzega, w których wpisach wystąpiły.
3. Skopiuj folder `wp-content/uploads` ze starego serwera do `static/wp-content/uploads/`. Dzięki temu zdjęcia we wpisach i stare linki do zdjęć działają bez zmian.
4. Sprawdź lokalnie: `hugo server`.

## Stan migracji (eksport z 29.11.2026)

Przeniesiono 987 wpisów, 853 komentarze, 3 kategorie, 162 tagi oraz strony Kontakt i Polityka cookies. Wszystkie stare adresy wpisów (`/nazwa.html`) zgadzają się z nowymi. Do sprawdzenia ręcznie:

- 4 wpisy używały skrótu `[gallery]`, którego skrypt nie przenosi: `brak-slow`, `tramwaje-nie-jezdzily`, `wypadek`, `z-tego-moze-byc-ciaza`.
- Zdjęcia: wpisy odwołują się do ok. 134 plików z `wp-content/uploads` (trzeba je skopiować ze starego serwera, patrz wyżej) oraz do ok. 370 zdjęć na zewnętrznych serwisach (imageshack, wp.pl, Flickr, Facebook). Część z nich może już nie istnieć, a linki z Facebooka wygasają.
- Tekst polityki cookies jest przeniesiony bez zmian i opisuje reklamy oraz statystyki, których nowy blog nie używa. Warto go skrócić.

## Konfiguracja

- **Linki do social mediów i hasło:** sekcja `[params]` w `hugo.toml`.
- **"Czytam i polecam":** domyślnie wyłączone. Odkomentuj blok `[[params.polecane]]` w `hugo.toml` i dopisz strony. Bez wpisów sekcja się nie wyświetla.
- **Galeria:** dodaj plik do `assets/galeria/` i wpis w `data/galeria.yaml`. Pierwsze 6 zdjęć pokazuje się też w panelu bocznym. Podpisy `Tory` i `Rozjazd` to tymczasowe nazwy, zmień je na właściwe.
- **Komentarze:** stare są wyświetlane pod wpisami jako zwykły tekst. Nowe komentarze są opcjonalne: w `[params.giscus]` wpisz dane repozytorium (https://giscus.app podpowie wartości), a formularz pojawi się pod wpisami. Bez tego komentowanie jest wyłączone, a stare komentarze nadal widać.

## Adresy i przekierowania

- Wpisy mają adresy `/<slug>.html`, strony kategorii `/category/<slug>/`, tagi `/tag/<slug>/`, kolejne strony listy `/page/2/`, czyli tak jak domyślnie w WordPressie.
- Cloudflare Pages zwykle udostępnia plik `/wpis.html` pod adresem `/wpis` i przekierowuje `/wpis.html` na `/wpis`. Stare linki więc działają, a adres kanoniczny w kodzie strony jest już podany bez `.html`.
- Stary kanał RSS (`/feed`) jest przekierowany na `/index.xml` w `static/_redirects`. Czytniki RSS stałych czytelników powinny działać bez zmian po ich stronie.
- Gdy jakiś adres się zmieni, dodaj do wpisu w nagłówku `aliases: ["/stary-adres.html"]`.

## Publikacja na Cloudflare Pages

Najwygodniej wrzucić projekt do repozytorium na GitHubie i połączyć je z Cloudflare Pages (Workers & Pages → Create → Pages → Connect to Git):

- Framework preset: Hugo
- Build command: `hugo --gc --minify`
- Build output directory: `public`
- Zmienna `HUGO_VERSION` nie jest potrzebna, bo projekt działa na domyślnej wersji Hugo na Cloudflare.

Potem w ustawieniach projektu dodaj domenę `tramwajowy.pl` (Custom domains). Każdy zapis zmian w repozytorium buduje i publikuje stronę automatycznie.

Limity darmowego planu (sprawdzone w dokumentacji Cloudflare): do 20 000 plików na stronę, do 25 MiB na plik, 500 buildów miesięcznie, bez limitu transferu.

## Praca na co dzień

Nowy wpis: `hugo new posts/nazwa-wpisu.md`, edycja pliku w `content/posts/` i zapis. Zdjęcia do wpisów kładź w `static/wp-content/uploads/` (lub innym folderze w `static/`) i wstawiaj jako `![opis](/wp-content/uploads/zdjecie.jpg)`.
