# Albumilataaja

Suomenkielinen Windows 10/11 x64 -sovellus musiikin lataamiseen YouTube- ja Spotify-linkeistä. Sovellus sisältää tarvittavat taustatyökalut. Pythonia tai komentorivityökaluja ei tarvitse asentaa erikseen.

**[Lataa uusin versio](https://github.com/Walleyfire/Albumilataaja/releases/latest)** · **[Ilmoita ongelmasta](https://github.com/Walleyfire/Albumilataaja/issues)**

## Asennus

1. Avaa **Lataa uusin versio** ja julkaisun **Assets**-lista.
2. Lataa **Albumilataaja-Setup.exe** ja käynnistä se.
3. Seuraa asentajan ohjeita. Voit luoda työpöydän pikakuvakkeen.
4. Käynnistä Albumilataaja työpöydältä tai Käynnistä-valikosta.

Asennus tehdään omaan käyttäjäprofiiliin ilman järjestelmänvalvojan oikeuksia. Oletuskansio on `%LOCALAPPDATA%\Programs\Albumilataaja`. Sovellusta ja asentajaa ei ole allekirjoitettu koodin allekirjoitusvarmenteella.

**Portable:** lataa **Albumilataaja-portable.zip**, pura koko paketti omaan kansioon ja avaa **Albumilataaja.exe**. Säilytä **tools**-kansio exe-tiedoston vieressä. Pelkkä exe-tiedoston kopioiminen ei riitä. Portable-versiokin päivittyy asentajan kautta nykyiseen kansioonsa.

## Lataaminen linkeistä

1. Valitse lähteeksi **YouTube** tai **Spotify**.
2. Liitä yksi tai useampi kyseisen palvelun https-linkki kenttään, **yksi linkki riville**.
3. Valitse **Tallennuskansio**, **Muoto**, **Kansiomuoto** ja **Latauksia kerralla**.
4. Paina **Lataa linkit**.
5. Seuraa kappaleita **Lataukset**-taulukosta.

Tyhjät rivit ja täsmälleen samat toistuvat linkit ohitetaan. Virheellisen linkin rivinumero ilmoitetaan ennen latauksen aloitusta.

- **YouTube:** yksittäiset videot sekä albumi- ja muut soittolistat. Myös YouTube Music -linkit käyvät.
- **Spotify:** artistin, albumin, soittolistan tai kappaleen linkit. Artistilinkillä julkaisut haetaan automaattisesti ja jonotetaan uusimmasta vanhimpaan, myös singlet ja EP:t.

**SpotDL käyttää Spotifya kappaletietoihin ja etsii äänen YouTubesta. Se ei lataa Spotifyn alkuperäisiä äänitiedostoja.** Vastaava kappale voi jäädä löytymättä tai löytyä eri versiona. Spotify-kirjautumista ja yksityisiä soittolistoja ei tueta.

## Kappalekohtainen lataustaulukko

Taulukossa näkyvät **kappale ja artisti**, **albumi**, **lähde**, **tila** sekä oikeassa reunassa **virhe**. Kunkin tiedoston tila päivittyy erikseen, myös rinnakkaislatauksissa.

Tilat ovat **Jonossa**, **Etsitään ääntä**, **Ladataan**, **Muunnetaan**, **Valmis**, **Ohitettu**, **Virhe** ja **Keskeytetty**. YouTube-latauksen prosentti näkyy tiedoston rivillä. Spotifyssa näytetään haun, latauksen ja muunnoksen vaiheet. Valmis rivi korostuu vihreänä. Virheen teksti näkyy punaisena oman tiedostonsa oikealla puolella.

**Kaksoisnapsauta riviä** nähdäksesi koko virhetekstin ja valmistuneen tiedoston polun. Listaa vieritetään hiiren rullalla. Taulukko tyhjenee seuraavan latausjonon alkaessa; musiikkitiedostot säilyvät.

**Näytä loki** avaa tarkemman tekstilokin taulukon alapuolelle. **Piilota loki** sulkee sen. Loki kertyy myös piilotettuna, ja näkyvyysasetus muistetaan seuraavalla käynnistyksellä.

## Useita tiedostoja yhtä aikaa

Valitse **Latauksia kerralla → 1, 2, 3, 4, 5, 15 tai 20** ennen latauksen aloitusta. Oletus on **2**, ja valinta tallentuu asetuksiin. **1** lataa peräkkäin. Suurempi arvo lataa useita kappaleita rinnakkain, myös yhden albumin tai soittolistan sisältä sekä usean linkin jonossa.

Raja koskee koko jonoa eikä kertaudu albumien määrällä. YouTube lukee ensin kappalelistat. Kappaleet voivat valmistua eri järjestyksessä. Kaikki kansiomuodot ovat käytettävissä myös rinnakkaislatauksissa.

Latauspalkki seuraa **koko jonoa**. Sen alla näkyvät käsiteltyjen tiedostojen tai julkaisujen määrä, kokonaisprosentti ja likimääräinen jäljellä oleva aika. Arvio perustuu toteutuneeseen etenemiseen, tarkentuu työn edetessä ja sisältää myös jäljellä olevat muunnokset. Alussa näytetään **lasketaan aika-arviota**. Eri kokoiset kappaleet ja verkkoyhteys vaikuttavat arvioon.

**Keskeytä** pysäyttää kaikki käynnissä olevat lataukset ja estää odottavien käynnistymisen. Valmiit tiedostot ja niiden lataushistoria säilyvät. Käynnistä sama lataus myöhemmin uudelleen samalla tallennuskansiolla, kansiomuodolla ja tiedostomuodolla: jo valmistuneet kappaleet ohitetaan. Keskeneräinen kappale voidaan ladata uudelleen.

Kirjautumis- tai varmistuspyyntö pysäyttää koko jonon. Jos palvelu alkaa rajoittaa latauksia, pienennä samanaikaisten latausten määrää.

Pysähtyneen jonon voi jatkaa samassa sovellusistunnossa: **Tuo istunto selaimesta** uudelleen tai valitse uusi **YouTube-evästeet**-tiedosto ja paina **Jatka jonoa**. Jatkaminen palauttaa alkuperäiset linkit, lähteen, tallennuskansion, tiedostomuodon, kansiomuodon ja rinnakkaisten latausten määrän. Jo valmistuneet kappaleet ohitetaan lataushistorian avulla; kesken jääneet kappaleet aloitetaan uudelleen. Tämä toimii sekä YouTube- että Spotify-lähteellä. Painike tulee näkyviin kirjautumispyynnön tai vanhentuneiden evästeiden varoituksen pysäytettyä jonon. Uuden latausjonon aloittaminen korvaa aiemman jatkettavan jonon. Jatkettava jono palautuu vain samassa sovellusistunnossa.

YouTube-jono tallentaa paikalliseen tarkistuspistetiedostoon alkuperäisen kappalelistan ja tiedon valmiista kappaleista. Jatkaminen ei hae soittolistaa uudelleen eikä lataa valmiita kappaleita; kappalerivit ja koko jonon valmistuneiden määrä säilyvät. Tarkistuspisteeseen ei tallenneta evästeitä. Tiedosto poistetaan jonon valmistuttua tai uuden jonon korvatessa sen.

## Kansiomuodot

Kaikki vaihtoehdot toimivat molemmilla latauslähteillä:

```text
Albumi, Vuosi:
Musiikki/
└── Artisti/
    └── Albumin nimi, 2026/
        ├── Artisti - Kappale.flac
        └── Artisti - Toinen kappale.flac

Vuosi - Albumi:
Musiikki/
└── Artisti/
    ├── 2026 - Uusin albumi/
    ├── 2024 - Edellinen albumi/
    └── 2020 - Vanhempi albumi/

Suoraan tallennuskansioon (uuden asennuksen oletus):
Musiikki/
├── Alan Walker - Faded.flac
└── Ava Max - Ghost.flac
```

Valitse **Kansiomuoto → 50 kappaleen kansiot**, kun haluat tallennuskansion alle numeroidut kansiot:

```text
Musiikki/
├── 001/  (enintään 50 musiikkitiedostoa)
├── 002/  (seuraavat 50)
└── 003/  (loput)
```

Vaihtoehto toimii YouTube- ja Spotify-lähteillä sekä kaikilla tiedostomuodoilla. Uudet lataukset täyttävät ensin ensimmäisen vajaan numeroidun kansion. Musiikkitiedostot lasketaan yhteen tiedostomuodosta riippumatta; kansikuvat, lokit ja väliaikaistiedostot eivät kuluta paikkoja. Jaottelu tehdään tiedostojen valmistumisjärjestyksessä, joten rinnakkaislatauksessa kansiot eivät välttämättä seuraa soittolistan alkuperäistä järjestystä. Vain valmiit tiedostot vievät paikan. Jatkaminen käyttää samaa kansiomuotoa ja huomioi jo tallennetut tiedostot. Aiemmin ladattuja tiedostoja ei siirretä; suoran tallennuksen lataushistoriaa käytetään myös tässä tilassa, joten jo ladattuja kappaleita ei ladata uudelleen vain kansiomuodon vaihdon vuoksi. Kansion 50 tiedoston raja on suojattu myös rinnakkaisten latausten ja useiden sovellusprosessien välillä.

Valitse **Kansiomuoto → Genre / 50 kappaletta**, kun haluat jaon ensin genren mukaan ja sitten 50 kappaleen kansioihin:

```text
Musiikki/
├── Rock/
│   ├── 001/  (enintään 50 kappaletta)
│   └── 002/  (seuraavat kappaleet)
├── Pop/
│   └── 001/
└── Tuntematon genre/
    └── 001/
```

Kansio valitaan **ensimmäisen genren** mukaan. Kaikki saatavilla olevat genret säilyvät silti tiedoston metatiedoissa, eikä kappaleesta tehdä kopioita eri genreihin. Jokaisella genrellä on oma numerointi ja 50 tiedoston raja; vajaat kansiot täytetään ensin. Jos genreä ei löydy, käytetään **Tuntematon genre** -kansiota. Spotify hyödyntää myös yllä kuvattua iTunesin genre-hakua. YouTubessa genre voi puuttua videon metatiedoista. Windowsin kansiopolkuun sopimattomat merkit korvataan alaviivalla: esimerkiksi metatiedon **R&B/Soul** kansio on **R&B_Soul**, mutta itse genre-tagi säilyy ennallaan. Valinta toimii rinnakkaislatauksissa ja jonon jatkamisessa. Muutos koskee vain uusia latauksia; aiempia tiedostoja ei siirretä.

Valitse **Suoraan tallennuskansioon**, kun haluat kappaleet valitsemaasi kansioon ilman artisti- tai albumialikansioita. Esimerkiksi tallennuskansio `D:\Musiikki` tarkoittaa, että kappaleet tulevat suoraan siihen.

Uudet musiikkitiedostot nimetään **Artisti - Kappale.flac** -muotoon (tai valitun tiedostomuodon päätteellä). Alun kappalenumerot sekä YouTube- ja Spotify-tunnisteet jätetään pois. Nimistä poistetaan esitystapamerkinnät, kuten **Official Video**, **Official Audio** ja **HD**. Remix-, live- ja remaster-version nimi säilytetään, jotta eri versiot erottuvat toisistaan.

Tiedoston metatietoihin tallennetaan **kappaleen nimi**, **artistit** ja saatavilla oleva **genre**. Albumi-, vuosi-, kappalenumero-, lähdeosoite-, palvelutunniste- ja muut käyttäjätagit sekä kansikuvat poistetaan uusista latauksista. Spotifyn nimi- ja artistitiedot tulevat kappaletiedoista. YouTubessa hyödynnetään musiikkitietoja ja videon **Artisti - Kappale** -nimeä; julkaisukanavaa ei käytetä artistina silloin, kun artisti selviää otsikosta. Äänen sisältöä ei muuteta metatietojen siistimisessä.

Genre tallennetaan FLAC- ja Opus-tiedoston `genre`-kenttään, MP3-tiedoston `TCON`-kenttään tai M4A-tiedoston `©gen`-kenttään. Spotify käyttää ensin spotDL:n palauttamia genrejä; ne voivat perustua albumiin tai artistiin. Jos tieto on tyhjä, sovellus hakee genren iTunesin musiikkiluettelosta kappaleen nimellä ja artistilla. Haku tarkistaa nimen, artistin ja keston sekä suosii samaa albumia. Eri live-, remix- tai instrumentaaliversiota ei hyväksytä pelkän samankaltaisen nimen perusteella. Saman kappaleen eri julkaisujen genret voidaan yhdistää, jos täsmälleen samaa albumia ei löydy. YouTubessa käytetään vain erillistä genre-tietoa, jos lataustyökalu saa sen videon metatiedoista. Yleistä **Music**-videoluokkaa, kuvauksen hashtageja tai soittolistan nimeä ei tulkita genreksi. Jos genreä ei ole saatavilla, genre-kenttä jätetään pois ja lataus jatkuu normaalisti. Useat genret säilytetään ja toistuvat arvot poistetaan. Muutos koskee vain uusia latauksia. iTunes-haku käyttää vain metatietoja: äänen latauslähde ei vaihdu eikä Apple Music -kirjautumista tarvita. Kappaleen nimi ja artisti lähetetään Applen hakupalvelulle. Hakujen välillä odotetaan vähintään 3,2 sekuntia palvelun pyyntömäärärajan vuoksi; haut eivät estä muiden kappaleiden lataamista valitun rinnakkaisuusrajan puitteissa. Genret välimuistitetaan paikallisesti 30 päiväksi ja tuloksettomat haut vuorokaudeksi. Palveluhäiriö ei estä äänen lataamista. Tarkemmassa latauslokissa näytetään löytynyt genre ja lähde tai ilmoitus puuttuvasta tiedosta.

Musiikki viimeistellään väliaikaisessa kansiossa ja siirretään tallennuskansioon vasta valmiina. Jos samanniminen tiedosto on jo olemassa, uusi saa esimerkiksi nimen **Artisti - Kappale (2).flac**. Aiemman tiedoston päälle ei kirjoiteta.

**Muutos koskee vain uusia latauksia. Aiemmin ladattuja tiedostoja tai niiden metatietoja ei muuteta.** Lataushistoria säilyy, ja jo ladatut kappaleet ohitetaan kuten ennenkin. Tunnisteita käytetään vain sovelluksen sisäisessä lataushistoriassa.

Kansiomuodon vaihtaminen koskee seuraavia latauksia. Aiemmin ladattuja tiedostoja ei siirretä. YouTube-linkkien albumikansiot perustuvat saatavilla oleviin kanava-, soittolista- ja julkaisutietoihin. **Avaa kansio** näyttää valitun tallennuskansion.

Joulumusiikki saa ensisijaiseksi genreksi **Joulumusiikki**, jolloin genrejaossa käytetään kansioita **Joulumusiikki/001**, **Joulumusiikki/002** jne. Tunnistus perustuu kappaleen oikeaan nimeen, albumin nimeen tai genreihin (esim. Christmas, Xmas, joulu), sekä rajattuun tunnettujen joululaulujen nimilistaan. Muut genret säilyvät metatiedoissa. Pelkkää yleistä **Holiday**-genreä, artistin nimeä tai soittolistan otsikkoa ei tulkita joulumusiikiksi. Puutteellisista metatiedoista kaikkia joulukappaleita ei välttämättä tunnisteta.

## Tiedostomuoto

Valittavana ovat **FLAC**, **Opus**, **MP3** ja **M4A**. Muoto tallennetaan asetuksiin, ja eri muodoilla on omat lataushistoriansa.

**YouTuben ääni on jo häviöllisesti pakattu. FLAC-muunnos ei palauta menetettyä äänenlaatua.** Sama koskee SpotDL:ää, kun ääni tulee YouTubesta. Käytä sisältöä, jonka lataamiseen sinulla on oikeus.

## Työkalujen päivitykset

1. Paina yläreunasta **Työkalujen päivitykset**.
2. Sovellus tarkistaa viralliset GitHub-julkaisut ja näyttää asennetun sekä saatavilla olevan version.
3. Valitse päivitettävät työkalut ja paina **Päivitä valitut**. Asennus on mahdollista latausten ollessa pysähdyksissä.
4. Odota valmistumisilmoitusta. Pelkät työkalupäivitykset eivät vaadi uudelleenkäynnistystä. Jos valitsit myös **Albumilataajan**, sovellus päivitetään työkalujen jälkeen ja käynnistetään uudelleen.

**yt-dlp**, **Deno** ja **FFmpeg / ffprobe** voidaan päivittää suoraan sovelluksesta. FFmpeg käyttää nimettyä virallista Windows x64 GPL -autobuild-julkaisua. **SpotDL:n** uusin julkaisu tarkistetaan myös, mutta sen mukautettu lataustyökalu päivitetään **Albumilataajan sovelluspäivityksen mukana**. Näin Spotify-puolen yhteinen äänenlataaja ja muut korjaukset säilyvät. Albumilataaja näkyy saman päivityslistan omalla rivillä.

Paketit ladataan vain työkalujen omista virallisista GitHub-repositorioista. Niiden GitHubin ilmoittama SHA-256 tarkistetaan ja uudet ohjelmat käynnistetään versiotestiä varten ennen asennusta. Ilman tarkistussummaa päivitystä ei asenneta. Jos jokin valittu päivitys epäonnistuu, aiemmat työkalut palautetaan. **Keskeytä** voi perua latausvaiheen ennen asennusta.

Albumilataajan asentaja säilyttää erikseen päivitetyn **yt-dlp:n**, **Denon** ja **FFmpegin / ffproben**, jos asennettu versio on paketin mukana tulevaa versiota uudempi. Myös versiotiedot säilyvät oikein sovelluspäivityksen ja uudelleenasennuksen jälkeen. Vanhempi tai puuttuva työkalu asennetaan paketista; FFmpeg ja ffprobe käsitellään aina parina. Sovelluksen omat lataustyökalut päivitetään normaalisti. Työkalupäivitin estää vanhentuneen päivitysvalinnan käyttämisen uudempaan asennettuun versioon. Portable-paketin käsin purkaminen olemassa olevien tiedostojen päälle korvaa tiedostot purkuohjelman sääntöjen mukaan; käytä asentajaa, jos haluat tämän versionvertailun.

## Albumilataajan päivitykset

1. Avaa **Työkalujen päivitykset**. Sovelluspäivitykset tarkistetaan vain tämän ikkunan kautta; käynnistyksessä ei tehdä automaattista tarkistusta.
2. **Albumilataaja**-rivi näyttää asennetun version, saatavilla olevan version ja päivityksen tilan. Valitse rivi ja paina **Päivitä valitut**. Voit jättää sovelluksen päivittämättä poistamalla sen valinnan ja päivittää vain työkalut.
3. Asentajan SHA-256 varmistetaan julkaisun **SHA256SUMS.txt**-tiedostosta ennen avaamista.
4. Hyväksytty päivitys asentuu samaan sovelluskansioon, näyttää asennuksen etenemisen ja käynnistää sovelluksen uudelleen. Musiikkikansio ja asetukset säilyvät.

Päivitys sisältää myös testatut taustatyökalut. Päivityksen jälkeinen käynnistys käyttää omaa uutta Python-ajonaikaista kansiota; tämä korjaa vanhojen versioiden **Failed to load Python DLL** -virheen. Jos vanha versio näyttää virheen ennen päivittämistä, avaa uusin asentaja käsin.

## YouTube-istunto ja kirjautumispyynnöt

**Sign in to confirm you're not a bot** on YouTuben kirjautumis- tai varmistuspyyntö. Pelkkä **No title found** tai SABR-varoitus ei yksin tarkoita latauksen epäonnistumista.

1. Avaa YouTube itse selaimessa ja tee sen pyytämä varmistus itse.
2. Paina **Tuo istunto selaimesta**, valitse **Opera** (oletus) tai käyttämäsi selain ja paina **Tuo istunto**. Myös Opera GX, Firefox, Chrome, Edge, Brave ja Vivaldi ovat valittavissa. Profiilikansion voi jättää tyhjäksi; tarvittaessa valitse halutun profiilin kansio itse. Opera GX käyttää omaa oletuskansiotaan.
3. Jos selaimen salaus tai lukittu tietokanta estää tuonnin, sulje selain itse ja kokeile uudelleen. Vaihtoehtoisesti vie YouTuben evästeet Netscape-muotoiseen `cookies.txt`-tiedostoon ja valitse se **YouTube-evästeet**-painikkeella. Katso yt-dlp:n [evästeohje](https://github.com/yt-dlp/yt-dlp/wiki/FAQ#how-do-i-pass-cookies-to-yt-dlp) ja [YouTube-kohtainen vientiohje](https://github.com/yt-dlp/yt-dlp/wiki/Extractors#exporting-youtube-cookies). Valittu istunto koskee sekä YouTube-latauksia että SpotDL:n käyttämää YouTube-ääntä.
4. Paina **Jatka jonoa**, jos kirjautumispyyntö pysäytti jonon tässä sovellusistunnossa. Valmiit kappaleet ohitetaan. Muussa tapauksessa käynnistä lataus linkeistä uudelleen.

Selaimen profiilia luetaan vain **Tuo istunto** -painalluksesta, ei käynnistyksessä eikä latauksia aloitettaessa. Paikallinen yt-dlp-apuri lukee valitun selaimen evästetietokannan kopion ja suodattaa siitä vain `youtube.com`-verkkotunnuksen ja sen aliverkkotunnusten voimassa olevat evästeet. Muiden sivustojen evästeitä ei tallenneta tuoduksi istunnoksi. Selaimen tietokantaa ei muuteta. Tuonti ei tarvitse YouTube API -avainta.

Tuotu istunto tallennetaan `%LOCALAPPDATA%\Albumilataaja\youtube-session.dpapi`-tiedostoon Windowsin DPAPI-salauksella nykyiselle käyttäjälle. Asetuksissa ovat vain istunnon polku ja selaimen nimi. Latausta varten sovellus avaa istunnosta väliaikaisen evästetiedoston, ja jokainen latausprosessi käyttää siitä omaa kopiota. Väliaikaiset tiedostot siivotaan toiminnon tai sovelluksen päättyessä; poikkeava kaatuminen voi jättää niitä Windowsin väliaikaiskansioon. **Poista valinta** poistaa käytössä olevan tuodun istunnon ja sen väliaikaisen kopion. Itse valittua alkuperäistä `cookies.txt`-tiedostoa ei koskaan muokata tai poisteta.

Selainten Windows-salaus, kuten sovellukseen sidottu salaus, voi estää suoran tuonnin. Sovellus ei muuta selaimen suojausasetuksia. Istunto on tilannekuva: jos YouTube vanhentaa evästeet, tuo istunto uudelleen ja paina **Jatka jonoa**. Tuonti ei takaa kirjautumispyyntöjen tai latausrajoitusten poistumista.

**Älä lähetä evästetiedostoa chattiin, GitHubiin tai muille:** se voi sisältää tilillesi pääsyn mahdollistavia tietoja. Evästeet voivat vanhentua eivätkä takaa onnistumista. YouTube voi rajoittaa pyyntöjä myös muista syistä. Käytä kirjautumista vain tarvittaessa.

## Ongelmatilanteet

| Ongelma | Ratkaisu |
|---|---|
| Kappaleen virhe | Lue rivin oikea virhesarake ja kaksoisnapsauta riviä. Tarvittaessa avaa **Näytä loki**. |
| Spotify AudioProviderError | Tarkista työkalupäivitykset ja rivin tarkempi YouTube-virhe. Spotify käyttää samaa yt-dlp-ohjelmaa kuin YouTube-tila. |
| Kirjautumispyyntö | Tee varmistus itse YouTubessa ja katso yllä oleva evästeohje. |
| Virheellinen linkki | Korjaa ilmoitettu rivi. Käytä valitun latauslähteen https-linkkejä. |
| Puuttuva työkalu | Asenna sovellus uudelleen tai pura portable-paketti kokonaan. |
| Työkalupäivitys epäonnistuu | Aiemmat työkalut säilyvät. Tarkista yhteys ja tiedostojen kirjoitusoikeus, odota latausten valmistumista ja yritä uudelleen. |
| Päivitystarkistus epäonnistuu | Tarkista verkkoyhteys ja kokeile myöhemmin. Asentajan voi ladata myös GitHub Releasesista. |
| Albumikansiot uusimmat ensin | Valitse **Vuosi - Albumi** ja Resurssienhallinnan lajittelu **Nimi, laskeva**. |

Ongelmailmoituksessa kerro sovelluksen versio, lähde, vaiheet ja tarvittava osa lokista. Älä lähetä salasanoja, evästeitä tai kirjautumistietoja.

## Asetukset ja poistaminen

Asetukset ovat tiedostossa `%LOCALAPPDATA%\Albumilataaja\settings.json`. Latausmoottoreilla voi olla omia välimuisteja käyttäjäprofiilissa. Työkalujen versiot tallennetaan sovelluksen `tools/tools-versions.json`-tiedostoon.

Poista asennus Windowsin **Asetukset → Sovellukset → Asennetut sovellukset → Albumilataaja → Poista asennus** -toiminnolla. Musiikkikansio ja käyttäjän asetukset säilyvät. Portable-version voi poistaa poistamalla puretun sovelluskansion; säilytä musiikki erillisessä kansiossa.

## Kehitys ja julkaiseminen

Lähdekoodi on `lahdekoodi/`-kansiossa. Rakentaminen vaatii Windowsin, Python 3.14:n ja Inno Setup 6/7:n. Aja projektin juuresta PowerShellissä:

```powershell
./lahdekoodi/build.ps1
# Tarvittaessa kääntäjän polku:
./lahdekoodi/build.ps1 -Iscc 'C:\Program Files (x86)\Inno Setup 6\ISCC.exe'
```

Skripti asentaa Python-riippuvuudet, ajaa testit, lataa lukitut taustatyökalut ja tarkistaa niiden SHA-256:t. Se rakentaa taustatyökalut, sovelluksen, asentajan, portable-paketin ja tarkistussummat `dist/`-kansioon. Rakennuksessa käytetyt työkalut ovat tiedostossa `lahdekoodi/tools-lock.json`. Kolmansien osapuolten lisenssit ja lähteet on kuvattu tiedostossa [THIRD_PARTY.md](THIRD_PARTY.md).

Uutta versiota varten päivitä `VERSION` tiedostossa `lahdekoodi/app.py` ja julkaise vastaava Git-tagi, esimerkiksi seuraavana korjauspäivityksenä `v1.4.10`. GitHub Actions testaa ja paketoi sovelluksen sekä julkaisee asentajan, portable-paketin ja tarkistussummat. Pysyvä AppId mahdollistaa päivityksen nykyisen asennuksen paikalle.
