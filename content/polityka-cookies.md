---
title: "Polityka cookies"
---

Ostatnia aktualizacja: 28 grudnia 2026

Tramwajowy.pl to prywatny blog. Poniżej opisuję, jakie dane zapisują się w Twojej przeglądarce i które usługi zewnętrzne działają na stronie.

**1. Dane niezbędne (bez zgody)**

Strona zapisuje w przeglądarce kilka drobnych ustawień, żeby działać tak, jak sobie tego życzysz:

- Twoją decyzję o zgodzie na statystyki.
- Przystanek i kierunek wybrany w wyświetlaczu odjazdów Luas.

Te ustawienia zostają tylko w Twojej przeglądarce i nigdzie ich nie wysyłam.

**2. Statystyki: Google Analytics (tylko za zgodą)**

Jeśli klikniesz „Zgadzam się", włączy się Google Analytics. Pokazuje mi, ile osób czyta bloga i które wpisy ich interesują. Google zapisuje wtedy w Twojej przeglądarce pliki cookie (nazwy zaczynają się od `_ga`) i otrzymuje dane o odwiedzinach, m.in. skrócony adres IP i rodzaj urządzenia. Dane przetwarza Google Ireland Limited, a część może trafiać do Stanów Zjednoczonych.

Jeśli klikniesz „Nie, dziękuję" albo nie klikniesz nic, Google Analytics nie jest ładowany.

Decyzję możesz zmienić w każdej chwili:

<p><button type="button" id="cc-reset">Zmień decyzję o statystykach</button></p>

<script>
  document.getElementById('cc-reset').addEventListener('click', function () {
    try { localStorage.removeItem('cookieConsent'); } catch (e) {}
    document.cookie.split(';').forEach(function (c) {
      var n = c.split('=')[0].trim();
      if (n.indexOf('_ga') === 0) {
        document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/';
        document.cookie = n + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/; domain=.' + location.hostname.replace(/^www\./, '');
      }
    });
    location.reload();
  });
</script>

**3. Komentarze: Disfora**

Komentarze pod wpisami obsługuje zewnętrzna usługa Disfora (disfora.com). Jeśli napiszesz komentarz, Disfora przetwarza jego treść, podany pseudonim oraz dane techniczne (np. adres IP). Komentarze oczekują na moje zatwierdzenie. Disfora może też zapisywać w przeglądarce dane potrzebne do działania komentarzy, np. gdy się zalogujesz. Szczegóły znajdziesz w polityce prywatności Disfory.

**4. Odjazdy Luas**

Wyświetlacz odjazdów pobiera dane z publicznego interfejsu Luas (Transport Infrastructure Ireland) przez moją małą usługę na Cloudflare. Przy każdym odświeżeniu do tej usługi trafia adres IP, ale nie zapisuję go ani nie używam.

**5. Hosting**

Stronę udostępnia Cloudflare. Jak każdy serwer, zapisuje on w logach technicznych adresy IP odwiedzających, m.in. w celu ochrony przed atakami. Blog nie ma reklam, a linki do Facebooka i Instagrama to zwykłe odnośniki. Nic z tych serwisów nie ładuje się na stronie, dopóki w nie nie klikniesz.

**6. Jak zarządzać plikami cookie**

Pliki cookie możesz w każdej chwili usunąć lub zablokować w ustawieniach przeglądarki. Pamiętaj, że po usunięciu danych strony zapytam Cię o zgodę ponownie.

**7. Kontakt**

Pytania dotyczące prywatności możesz przesłać przez stronę [Kontakt](/kontakt/).

**8. Google Analytics w panelu redakcyjnym**

Po wyrażeniu zgody przez właściciela konta Google prywatny panel redakcyjny pobiera zbiorcze raporty o ruchu na Tramwajowy.pl. Dostęp służy wyłącznie do odczytu. Raporty są widoczne po zalogowaniu do panelu. Serwer przechowuje poświadczenie Google w prywatnym katalogu i używa go do odświeżania dostępu. Zgodę można cofnąć w [ustawieniach konta Google](https://myaccount.google.com/connections). W sprawie usunięcia zapisanych poświadczeń można napisać na `tramwajowy@gmail.com`.
