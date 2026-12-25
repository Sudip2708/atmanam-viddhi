# Mapa zdrojové knihovny a plán studia
>
> **Pracovní verze 0.1 · 25. 12. 2026**
>
> Dokument mapuje knihovní strukturu repozitáře a navrhuje, jak postupovat při seznamování s texty. Inventář vychází z rekurzivního výpisu Git stromu aktuálního repozitáře. Počty souborů nejsou automaticky počty unikátních úplných knih: některé tituly mají více vydání, duplicitní kopie, rozdělené části nebo krátké katalogové záznamy.

## 1. Struktura repozitáře

Aktuální repozitář má čtyři hlavní pracovní oblasti:

- `chats/` — záznamy rozhovorů s jednotlivými AI a pracovními nástroji;
- `knihy/` — hlavní knihovna získaných textů, včetně veřejných zdrojů a osobní kolekce;
- `notebook/` — soubory připravené pro práci v Notebooku, včetně knih a přepisů;
- `root_chat/` — původní Mistralův projektový chat a podklady, které jsou v této větvi archivovány jako jeho pracovní kontext.

Tyto složky se částečně překrývají, ale nejsou zaměnitelné. Pro rekonstrukci historického postupu je důležitý `root_chat/`; pro širší studium primárních zdrojů je hlavním katalogem `knihy/`; `notebook/` ukazuje konkrétní výběr, který byl připraven pro práci v Notebooku.

## 2. Inventář podle aktuálního stromu

| Oblast | Markdown | Další textové soubory | Poznámka |
|---|---:|---:|---|
| `root_chat/` celkem | 124 | — | 15 částí chatu, zdrojové knihy a tematické uzly |
| `root_chat/books/SriAurobindo/` | 22 | — | 9 titulových celků v rozdělených částech |
| `root_chat/books/SriChinmoy/` | 85 | — | 11 knih + Moudrost: úvod, 72 témat a README |
| `root_chat/books/Sudip2708/` | 2 | — | dvě vlastní knížky |
| `notebook/books/SriAurobindo/` | 35 | — | širší výběr Aurobindových textů |
| `notebook/books/SriChinmoy/` | 11 | — | 11 knih |
| `notebook/books/Sudip2708/` | 2 | — | dvě vlastní knížky |
| `knihy/mother_and_sri_aurobindo/books/Sri Aurobindo/` | 87 | 87 JSON metadat | rozsáhlý korpus; obsahuje varianty a krátké záznamy |
| `knihy/sri_shinmoy_z_compu/` | 107 | 53 TXT | české a anglické texty, knihy, básně a další materiály |
| `knihy/sudip2708/` | 2 | — | dvě vlastní knížky |

**Pozor na počítání Moudrosti:** adresář obsahuje úvodní soubor `00_Úvod.md`, tematické soubory `01` až `72` a README. To je 72 tematických uzlů plus úvodní materiál. V historickém rozhovoru se někdy mluví o „73 kapitolách“, což zřejmě počítá úvod jako jednu z položek. Pro další práci budeme používat přesný seznam README a odlišovat počet témat od počtu souborů.

## 3. Co měl k dispozici Mistral

### 3.1 Sri Aurobindo

V `root_chat/books/SriAurobindo/` je 22 Markdown souborů, které představují tyto titulové celky:

- `The Life Divine` — tři části;
- `The Synthesis of Yoga` — tři části;
- `Savitri` — tři části;
- `The Human Cycle` — tři části;
- `The Secret of the Veda` — dvě části;
- `Letters on Yoga I–IV` — osm částí (každý ze čtyř svazků je rozdělen na a/b).

Hlavičky souborů ukazují, že jde o texty převzaté z online knihovního zdroje, s údaji o vydáních SABCL/CWSA, svazcích, stránkách a obsahu. Například `The Life Divine_a.md` uvádí SABCL, svazky 18–19, vydání 1970 a 1070 stran; `Savitri_a.md` uvádí CWSA, svazky 33–34 a 737 stran; `The Synthesis of Yoga_a.md` uvádí CWSA, svazky 23–24 a 918 stran.

To znamená, že v archivu jsou **rozsáhlé primární texty**, nikoli pouze stručné anotace. Samotná existence těchto souborů však nedokazuje, že Mistral skutečně přečetl každý z nich celý nebo že z nich čerpal při každém konkrétním závěru.

Historický chat dokládá, že první Aurobindovu mapu Mistral výslovně představil jako rešerši veřejných zdrojů a uvedl online knihovny. V dalších odpovědích pracoval s konkrétními odkazy na *The Life Divine* (například oddíl o „sedmi vazbách ignorance“), ale z přepisu samotného nelze spolehlivě určit rozsah skutečného čtení jednotlivých knih. Proto zatím nebudeme tvrdit ani „Mistral četl celé knihy“, ani „Mistral četl pouze souhrny“.

**Pracovní závěr:** Mistralova první mapa Aurobinda je třeba chápat jako užitečnou počáteční syntézu založenou na jeho tehdejší rešerši a odkazech, nikoli jako ověřený výklad vzniklý systematickým čtením celého primárního korpusu. Nyní máme možnost ji ověřit přímo.

### 3.2 Sri Chinmoy

V `root_chat/books/SriChinmoy/` je 11 hlavních knižních textů a rozdělená Moudrost. Mezi hlavní knihy patří:

- *Duše a proces reinkarnace*;
- *Jóga a duchovní život*;
- *Kundalini — Matka Síla*;
- *Křídla radosti*;
- *Smrt a znovuzrození*;
- *Tělo, pevnost člověka*;
- *Tiché učení*;
- *Védy, Upanišady a Bhagavadgíta*;
- *Vrcholky Boha — Samadhi a Siddhi*;
- *Zahrada duše*;
- *Moudrost*.

Chatové záznamy opakovaně uvádějí, že uživatel knihu nahrál a Mistral poté hlásil její přečtení, někdy po blocích. To je silnější historická stopa než u Aurobindových děl, ale i zde je třeba odlišovat Mistralovo vlastní tvrzení o přečtení od nezávislého ověření úplnosti a přesnosti jeho interpretace.

### 3.3 Vlastní texty

V `root_chat/books/Sudip2708/` jsou dvě knihy:

- `prozivani_prijemna.md`;
- `112.md`.

Mistralův chat potvrzuje jejich postupné nahrání a rozbor. Jejich obsah patří do vrstvy **V — Vlastní perspektiva**, ne do zdrojů Sri Aurobinda nebo Sri Chinmoye.

## 4. Co navíc obsahuje hlavní knihovna

### 4.1 Sri Aurobindo

Adresář `knihy/mother_and_sri_aurobindo/books/Sri Aurobindo/` obsahuje 87 Markdown souborů a odpovídající JSON metadata. Jde o podstatně širší soubor než původní výběr v `root_chat/books/`.

Katalog obsahuje mimo jiné:

- *The Life Divine*;
- *The Synthesis of Yoga*;
- *Letters on Yoga* (různá členění a vydání);
- *Savitri*;
- *The Human Cycle*;
- *The Secret of the Veda*;
- *The Upanishads*, *Isha Upanishad*, *Kena and Other Upanishads*;
- *Essays on the Gita*;
- *The Psychic Being*;
- *The Supramental Manifestation*;
- *Record of Yoga*;
- *The Mother*;
- *The Future Poetry*;
- *The Foundations of Indian Culture*;
- *On Education*;
- *On Himself*;
- *The Hidden Forces of Life*;
- a řadu dalších sbírek, esejů, dopisů, básní a historických textů.

Katalog obsahuje i opakované či alternativně pojmenované verze (například některé tituly s příponou `__...`) a velmi krátké soubory. Před použitím je proto nutné kontrolovat metadata, rozsah textu, vydání a případné duplicity. Počet 87 souborů není počet 87 unikátních plných knih.

JSON metadata jsou důležitá: u jednotlivých titulů uvádějí autora, název, vydání, svazky, počet stran, rok, zdrojovou URL a počet znaků/slov. Například *The Life Divine* je v této knihovně verze CWSA, svazky 21–22, vydání 2005, 1117 stran a přibližně 424 000 slov. *The Synthesis of Yoga* je CWSA, svazky 23–24, vydání 1999, 918 stran a přibližně 344 000 slov.

### 4.2 Sri Chinmoy

Adresář `knihy/sri_shinmoy_z_compu/` obsahuje rozsáhlou českou a anglickou sbírku: knihy, texty, básně, otázky a odpovědi a další materiály. Kromě knih známých z Mistralova chatu zde jsou například *Bůh je*, *Mistr a žák*, *Ego a pochybnost*, *Řeka čistoty vítězí*, *Světlo umění*, *Význam úsměvu*, *Za sto let* a další.

Tento adresář je širší než jedenáct knih připravených v `root_chat` a `notebook`. Nemusíme jej ale celý zpracovávat hned. Nejprve budeme pracovat s knihami, které mají přímou vazbu na již vytvořené uzly a otázky.

### 4.3 Notebook

`notebook/books/` obsahuje 35 Aurobindových knih, 11 Chinmoyových knih a dvě uživatelovy knihy. Je to užitečná stopa výběru, který byl připraven pro Notebook a který může posloužit jako prioritní podmnožina. Nejde však o úplný obsah hlavní knihovny.

## 5. Doporučený způsob studia Aurobinda

Nedoporučuji začínat lineárním čtením všech 87 souborů ani se pokoušet „přečíst Aurobinda od začátku do konce“. To by bylo časově náročné a pro náš účel zbytečné. Vhodnější je **vrstvený postup: orientace v celku → výběr reprezentativních primárních textů → tematické čtení → ověřování jednotlivých tvrzení**.

### Fáze A — bibliografická kontrola

Pro každý kandidátní titul zaznamenat:

- přesný název a autora;
- edici, svazek a rok;
- počet stran a slov;
- zdrojovou URL;
- zda je text úplný, rozdělený, výňatek nebo jen anotace;
- zda existuje druhá kopie či jiná edice;
- případné problémy s OCR, kódováním nebo chybějícími částmi.

Tím se vyhneme situaci, kdy dvě různé edice považujeme za jeden a tentýž text nebo kdy krátký soubor omylem pokládáme za celou knihu.

### Fáze B — reprezentativní jádro

Jako první bych vybral čtyři hlavní zdrojové pilíře:

1. **The Life Divine** — hlavní filozofická a metafyzická stavba: Reality, Sachchidananda, involuce/evoluce, ignorance, Supermind, individuální a kosmické vědomí.
2. **The Synthesis of Yoga** — vztah poznání, práce, lásky a proměny; propojení filozofické mapy s praxí.
3. **Letters on Yoga** — vysvětlení pojmů v konkrétních otázkách a odpovědích; vhodné pro rozlišování termínů, které se v sekundárních výkladech snadno slévají.
4. **Savitri** — básnická a symbolická podoba učení; číst jako samostatný literární a duchovní zdroj, ne jako náhradu filozofického výkladu.

Jako druhou vlnu bych zařadil:

- **The Human Cycle** — evoluce vědomí v kolektivním a společenském životě;
- **The Secret of the Veda** a **The Upanishads** — védské a upanišadické pozadí a možnost rozlišit, co Aurobindo přebírá a co nově interpretuje;
- **The Psychic Being / Emergence of the Psychic** — cíleně pro přesné rozlišení duše, psychické bytosti a evoluční kontinuity;
- **The Supramental Manifestation** — pro pozdější a přesnější rozpracování otázky transformace a supramentálního projevení.

Ostatní knihy zůstanou v katalogu jako dohledatelné podpůrné zdroje. K jejich čtení se vrátíme tehdy, když vznikne konkrétní otázka, kterou reprezentativní jádro nepokryje.

### Fáze C — tematické čtení, nikoli bezcílné čtení od první do poslední stránky

Nejprve si vytvoříme seznam témat, která už projekt používá:

- Sachchidananda;
- involuce a evoluce;
- Matter / Life / Mind a vyšší úrovně;
- Supermind a Overmind;
- ignorance a ego;
- psychic being a soul;
- individuální a univerzální vědomí;
- intuice a způsoby poznání;
- láska, oddanost, odevzdání a práce;
- smrt, kontinuita a znovuzrození;
- proměna hmoty a těla.

U každého tématu nejprve najdeme obsahové odkazy a relevantní kapitoly, potom přečteme celé potřebné oddíly v kontextu. Když argument závisí na širší stavbě knihy, rozšíříme čtení na okolní kapitoly nebo celý díl. Nikdy nebudeme stavět výklad na izolované větě, pokud její smysl závisí na argumentu, který jí předchází nebo následuje.

### Fáze D — výstup z každého studijního bloku

Každý blok by měl vrátit krátký, ale dohledatelný dokument:

1. **Z — Zdroj:** přesné pasáže, název díla, vydání, svazek, kapitola a stránka / stabilní lokátor;
2. **I — Interpretace:** vysvětlení pojmu v kontextu daného autora;
3. **S — Syntéza:** vztahy k dalším Aurobindovým textům a případně Chinmoyovi;
4. **V — Vlastní perspektiva:** samostatně oddělené uživatelovy myšlenky;
5. **A — Aplikace:** případné použití v mapě nebo v hypotetickém modelu AI;
6. **H — Hypotéza a limity:** co zůstává metafyzickou interpretací, co je nejasné a jaké jsou alternativy.

Každý závěr musí umožnit návrat k původnímu místu v knize. Citace bez přesného kontextu nebudeme považovat za dostatečné ukotvení.

## 6. Máme pro Aurobinda založit samostatné vlákno?

**Ano, samostatné vlákno dává smysl, ale nemělo by být izolovaným projektem.** Mělo by fungovat jako specializovaná studovna primárních textů Sri Aurobinda, jejíž výstupy se ukládají do společného repozitáře a odkazují na hlavní projektovou mapu.

Doporučené zadání pro toto vlákno:

> Pracujeme na projektu Atmanam Viddhi. Tvým úkolem je pomoci systematicky studovat primární texty Sri Aurobinda, ověřovat pojmy a závěry, které se objevily v dřívějších rozhovorech s Mistralem, a vytvářet přesně zdrojované studijní dokumenty. Nejde o rychlé shrnutí knih ani o potvrzování předem dané metafyzické hypotézy. U každého tvrzení rozlišuj autorův výrok, kontext, interpretaci, syntézu, osobní perspektivu a otevřenou hypotézu. Vždy uváděj konkrétní dílo, edici, svazek, kapitolu a stránku nebo jiný stabilní lokátor. Čti tematicky, ale zachovávej širší kontext argumentu. Pokud zdroj něco nepodporuje nebo je nejednoznačný, řekni to. Výstup má být přenositelný do repozitáře jako samostatný Markdown dokument.

Toto vlákno by mělo začít *The Life Divine*, ale nikoli pokusem o jednorázové shrnutí celé knihy. První úkol by byl vytvořit její obsahovou mapu a navrhnout pořadí tematických studijních bloků.

## 7. Navržené pořadí dalších kroků

1. **Uložit a používat tento inventář** jako mapu toho, co máme.
2. **Vybrat reprezentativní Aurobindovo jádro**: *The Life Divine*, *The Synthesis of Yoga*, *Letters on Yoga*, *Savitri*.
3. **Založit samostatné studijní vlákno Aurobindo** s výše uvedeným zadáním.
4. **Vytvořit obsahovou mapu knihy The Life Divine** z dostupného plného textu a metadat.
5. **Vybrat první tematický blok** podle toho, co potřebujeme ověřit v již vytvořené mapě vědomí.
6. **Ukládat každý výstup do repozitáře** a do hlavní projektové mapy přidávat jen ověřené odkazy a stav.
7. **Až bude Aurobindova základní terminologie stabilnější,** začít systematicky porovnávat konkrétní principy s Chinmoyovými knihami a uživatelovými texty.

## 8. Závěrečné doporučení

Nejlepší není přečíst co nejvíce knih, ale získat co nejpřesnější mapu významů s jasnou cestou zpět ke zdroji. Jedna dobře ověřená kapitola může být pro projekt cennější než deset rychlých souhrnů.

Aurobindovy rozsáhlé knihy tedy nejsou překážkou. Jsou velkým korpusem, který můžeme procházet po tematických cestách. Mistralova první mapa nám poskytuje orientační trasu; primární texty nám umožní ověřit, které cesty skutečně vedou tam, kam jsme si mysleli.
