# Dotaz:

Hokej. Začal jsem dělat nějakej. Projekt v Mistral, s tím, že jsem měl za to, že Mistral je ve free verzi umožňuje i on sám si to teda myslel, umožňuje ukládání do dat do sdílené složky mezi vlákny, teda že bych mohl pak jako napříč vlákny pracovat nad těma samýma datama. A zjistil jsem teda, že to neumí, že to nedělá, nebo takhle, že to asi dělá jenom v placené verzi, protože ve free verzi, kdykoli jsem mu nahrál nějaký soubory, aby je přidal do toho, tak vlastně se přemazávaly těmi nově nahranými ty původní. A zajímalo by mě teda, jestli je to někde takhle jakoby v tom návodu pro Mistral uvedeno, že je to vlastně jenom jakoby placená záležitost, nebo jestli jsem měl jenom něco někde nastavil. Špatně.

# Perplexity:

Shared files across chats isn't a paid-only feature, so the docs don't back that idea. Your overwriting problem is probably a different cause.

**Co docs říkají**
- Projekty jsou dostupné ve všech plánech, včetně free. Soubory nahrané do projektu (tlačítko Upload files) mohou používat všechna vlákna v něm a nemusíš je nahrávat znovu. [docs.mistral](https://docs.mistral.ai/vibe/work/web/projects)
- Placená verze se liší hlavně limity. Pro nabízí až 1 000 projektů a až 15 GB úložiště dokumentů. Ve free jsou knihovny jen „Limited“ a Mistral k nim neuvádí čísla. [preview--mistral-website.netlify](https://preview--mistral-website.netlify.app/pricing)
- Jeden zdroj uvádí pro free jen dvě složky projektů. Je to ale neoficiální web, takže to neber jako jisté. [theaitoolaudit](https://www.theaitoolaudit.com/2025/12/mistral-le-chat-plans-explained.html)

**Proč se ti soubory pravděpodobně přemazávaly**
- Soubor, který nahraješ přímo do konverzace, platí jen pro ten jeden chat. Dokumenty tedy nepřežijí mezi vlákny. [docs.mistral](https://docs.mistral.ai/llms/vibe/llms-full.txt)
- Pokud jsi soubory poslal do chatu a nenahrál je přes **Upload files** v samotném projektu, chovalo se to přesně takhle.
- Trvalou variantou jsou **Libraries**. Jsou to trvalé databáze tvých dokumentů, které přetrvají mezi sezeními a které můžeš připojit k více chatům. [docs.mistral](https://docs.mistral.ai/llms/vibe/llms-full.txt)
- Mistral navíc u projektů výslovně neslibuje, že si nové vlákno pamatuje všechno, co se řešilo v předchozích. Sdílí se soubory a instrukce, ne obsah dřívějších konverzací. [vibeleaderboard](https://www.vibeleaderboard.ai/intel/2647fd38-6fe4-442a-922f-04391ddb932e)

**Čeho si dát pozor**
- Nahraješ-li soubor se stejným názvem, nahradí podle všeho ten starý. K tomu jsem ale v dokumentaci nenašel nic jistého. Zkus nové soubory pojmenovat jinak.
- Soubory v projektu se dají číst, ale dokumentace nezaručuje, že je model může upravovat a ukládat zpět. Pro „pracovní“ data, která se mají měnit napříč vlákny, to tedy nemusí stačit ani v placené verzi. [canmyagentuse](https://canmyagentuse.com/features/workspace-files)

Ověř si tedy, jestli jsi soubory nahrával v nastavení projektu (Upload files), nebo přes + v chatu. Pokud šlo o projekt a soubory se i tak přepisovaly, pravděpodobně narážíš na limit free verze nebo na přepis podle stejného názvu.

# Dotaz:

Super, a situace je teda taková, že mám projekt na GitHubu, protože jsem zjistil, že mistra se vlastně na GitHub dostane. A tam mám jednu složku, která se jmenuje root chat, v které jsou soubory a podsložky, a celý ten obsah této složky bych potřeboval, abych měl přístupný na nějakém tady tom sdíleném úložišti Mistralu, tak aby vlastně jednotlivá vlákna mohla do ní přistupovat a číst z ní data. A teda zajímá mě, jak se to teda správně tohle dělá, protože já jsem normálně se to snažil dělat všechno přes ten Vibe chat. Protože on sám mi tvrdil, že by to měl umět, ale je možný, že právě takhle to nejde. A teda by mě zajímalo, jak se to má udělat správně, a pak jaká je ve free verzi limit na objem dat, jestli je to třeba počet souborů nebo velikost celková souborů. Už jsem zjistil teda, že jeden soubor nesmí mít přes 1 MB, a zajímalo by mě teda, jestli je tam nějaký i limit pro tu free verzi na počet souborů a případně celkovou velikost nebo něco takového.

# Perplexity:

Nejspíš nemusíš složku kopírovat do úložiště Mistralu. Nechej vlákna číst přímo z GitHubu přes konektor, a to je podle všeho dostupné i ve free verzi.

## Jak to udělat

1. Vytvoř v Mistralu projekt a v postranním panelu otevři Connectors. Najdi GitHub, připoj ho a autorizuj. Jeden zdroj uvádí, že konektor funguje i s privátními repozitáři a je dostupný ve všech plánech včetně free. [github](https://github.com/pedromfsilva7/Trainingdata-PS)
2. V instrukcích projektu napiš, že zdrojem dat je repozitář a složka `root chat`, a pojmenuj hlavní soubory.
3. Do repozitáře můžeš přidat soubor `AGENTS.md`, který popíše strukturu a pravidla. Na Redditu to doporučuje uživatel, který řešil stejný problém. [reddit](https://www.reddit.com/r/MistralAI/comments/1wtws1z/knowledge_library_from_github/)

Každé vlákno v projektu pak čte aktuální obsah repozitáře. Nic se nepřepisuje, protože zdrojem pravdy je GitHub. Funguje to i jako zápis. Konektory obvykle umí soubory i měnit (například `create_or_update_file`), ale to platí pro konkrétní server. [mewcp](https://mewcp.com/mcp/github/connect/mistral-vibe)

Pokud oficiální konektor GitHubu nenajdeš, jde přidat vlastní MCP konektor (Connectors → + Add Connector → Custom MCP Connector). Používají se k tomu služby třetích stran, například Flowplane. [flowplane](https://flowplane.eu/connectors/github/mistral/)

## Alternativa: Libraries

Pokud chceš data fyzicky uložená v Mistralu, vytvoř Library a nahraj tam soubory. Library je trvalá a dá se připojit k více chatům.  Nahrávat se musí ručně po souborech (až 100 najednou), takže strukturu podsložek tím nezachováš. Do Library se kopírují soubory, nesynchronizuje se s GitHubem. Při změnách v repozitáři by ses tak musel ručně přenahrávat. [docs.mistral](https://docs.mistral.ai/vibe/work/web/libraries)

## Limity free verze

- Pro Libraries a nahrávání dokumentů uvádí Mistral u free jen „Limited“ a číslo nezveřejnil. U Pro je to až 15 GB a u Team 30 GB na uživatele. [mistral](https://mistral.ai/pricing/)
- Dokumentace Libraries udává 100 souborů najednou a 100 MB na soubor. Počet knihoven není omezený. [docs.mistral](https://docs.mistral.ai/vibe/work/web/libraries)
- Zpracování dokumentů čerpá měsíční kapacitu podle jejich velikosti. Ta je sdílená mezi všemi knihovnami.  Celkový limit free tak není dán počtem souborů ani gigabajty, ale touto neveřejnou měsíční kapacitou. [docs.mistral](https://docs.mistral.ai/vibe/work/web/libraries)
- Tvůj limit 1 MB na soubor je tedy nejspíš omezení free verze. V dokumentaci jsem ho nenašel, protože ta uvádí 100 MB.

Přesné číslo celkového objemu ve free verzi tedy Mistral nezveřejňuje. Přes GitHub konektor se ale limity na nahrávání většinou obejdou.

# Dotaz:

Takže z toho chápu, že ideální cesta je, ehm. Přes GitHub umožnit vlastně, aby mohl mistr z něho číst a to znamená ale, že tohleto nepořeším asi přes swipe chat, jako chatové okno, ale že normálně si otevřu Mistral a tam si to všechno nastavím. Popis mi dohledat nějaký způsob, jak toto všechno postavit, teda potřeboval bych propojit repo. S tím chatem, tak aby měl přístup k jednotlivým souborům a mohl z něj číst. Akorát on stejně si bude vždycky, když bude chtít číst nějaký ten soubor, on ho nečte z GitHubu, on si ho stejně musí k sobě stahovat, ne? Si myslím. Takže nevím, jestli není to lepší teda jako rovnou to bylo všechno už na Mistralu stažený a teda v tom jeho prostoru. Udělej mi 2 návody, prosím tě, jeden, jeden, kterej by šel cestou propojení přes GitHub, a druhej, kterej by vytvářel soubory souborovou strukturu jakoby uvnitř Mistralu. Abych mohl si oba dva prohlídnout a s tím experimentovat.

# Perplexity:

Máš pravdu: i s GitHub konektorem si model soubor při čtení stáhne (nebo ho získá přes API) a vloží ho do kontextu. U Library se soubory předem zpracují a prohledávají, a to bez ohledu na to, kde leží. Rozdíl je tedy hlavně v tom, kdo hlídá aktuálnost dat. U GitHubu je to vždy aktuální stav repozitáře. U Library je to stav, který jsi nahrál.

Oba návody jsou níž. Dělají se ve webovém rozhraní Mistralu (chat.mistral.ai), ne v okně chatu.

## Návod A: Propojení přes GitHub

1. V postranním panelu otevři **Connectors**, najdi kartu **GitHub App** a klikni na Connect. Dokončíš přihlášení přes OAuth. [docs.mistral](https://docs.mistral.ai/vibe/work/web/connectors)
2. Při autorizaci omez přístup jen na repozitář, který potřebuješ. Konektor umí prohledávat repozitáře, číst issues a spravovat pull requesty. [docs.mistral](https://docs.mistral.ai/vibe/work/web/connectors)
3. Vytvoř **Projekt** (Projects v postranním panelu). V instrukcích projektu napiš název repozitáře a složku `root chat`, popiš strukturu a řekni, že se má vždy číst z GitHubu. 
4. V každém novém vlákně klikni na **+** nebo napiš `/`, vyber **Tools** a zapni GitHub. Jinak ho Mistral použije jen „když to bude relevantní“. [docs.mistral](https://docs.mistral.ai/vibe/work/web/connectors)
5. Doporuč si do `root chat` přidat soubor `INDEX.md` nebo `AGENTS.md` s mapou souborů. Model pak ví, co kam patří, a nemusí složky procházet naslepo. 
6. Otestuj to dotazem typu: „Přečti `root chat/…/soubor.md` z repozitáře a shrň ho.“

**Výhody:** žádné nahrávání, vždy aktuální stav, zachovaná struktura podsložek a nejspíš i žádné omezení 1 MB.
**Nevýhody:** model musí soubory číst jeden po druhém, takže je to pomalejší a čerpá to zprávy. Při dotazu přes celou složku se může stát, že něco přeskočí.

## Návod B: Soubory přímo v Mistralu (Library)

1. V postranním panelu otevři **Libraries** a klikni na **New Library**. Dej jí výstižný název, např. `root-chat`. 
2. Klikni na **Upload** nebo soubory přetáhni. Najednou jde nahrát až 100 souborů, v dokumentaci je limit 100 MB na soubor. Ve free verzi můžeš narazit na nižší limit, jak jsi zjistil (1 MB). 
3. Podsložky Library nezachová. Z GitHubu si proto stáhni repozitář jako ZIP a rozbal ho. Pokud chceš zachovat strukturu, vytvoř víc knihoven (např. jednu na podsložku) nebo přidej cestu do názvu souboru (`podslozka__soubor.md`).
4. V chatu klikni na **+**, zvol **Libraries** a vyber knihovnu. Můžeš připojit i víc knihoven najednou. 
5. Pro jeden konkrétní dokument zvol **+ → Upload Files**, vyber knihovnu a konkrétní soubor. 
6. Do projektu můžeš knihovnu přidat jako výchozí zdroj, abys ji nemusel připojovat v každém vlákně. Podle oznámení Mistralu má projekt výchozí knihovnu dokumentů a umí vzít i obsah z existujících Libraries. 

**Výhody:** rychlé vyhledávání napříč všemi dokumenty a odpovědi s odkazy na zdroj. 
**Nevýhody:** změny musíš přenahrávat ručně. Zpracování čerpá měsíční kapacitu, která je u free verze neveřejná.  Soubory jsou jen ke čtení a model je nemůže upravovat.

## Co zkusit jako první

Začni návodem A a ověř, jestli model spolehlivě čte soubory z `root chat`. Pokud bude přeskakovat nebo bude pomalý, přidej k tomu Library jen s hlavními soubory, které potřebuješ pořád po ruce.

# Dotaz:

Super, díky moc. A teda k tomuto projektu, nebo vůbec to, že to dělám ve Mistralu, tak k tomu jsem došel tak, že vlastně já pro práci používám hlavně, ehm, Claude, Gemini a ChatGPT. A jako na programování. A tedy trochu mě mrzelo, že nemám žádný využití pro Mistral, a tak jsem hledal nějaký využití a našel jsem si takový jakoby mimopracovní projekt, kde vlastně se snažíme na základě knížek od Sri Aurobinda a Sri Chinmoye vytvořit určitou vnitřní mapu vědomí. Samozřejmě je to takový pro zábavu projekt, ale, ale má, má, má v sobě určitou hloubku, protože se opírá o vlastně dat těchhle dvou. Těchhle dvou jogínů. A jejich vlastně přímých, přímých textů, který po sobě zanechali. A tedy Mistral mi přišel jako dobrá volba právě proto, že mi přišlo, že nabízí tuhle schopnost mít jako někde mezi chaty vlastně uložená data, ke kterým by z jednotlivých chatů se mohlo přizpůsobovat a nemusel bych mu je nahrávat znova a znova. A tedy zajímá mě teďkon, jestli, je ještě nějaká jiná AI, která by mi to ve free verzi taky nabízela, s tím, že k tomu čtení těch souborů není zase moc, je to třeba nějakejch, já nevím, 20 knížek, plus vlastně ta všechna předchozí práce, co už jsme na tom s Mistralem udělali, což je. Obsahově jako třeba jedna knížka z těch 20. A teda to, co potřebuju, je mít někde těch 20 knížek uložených, abych k nim měl přístup, a to mám teďkon teda na tom GitHubu, ale jsou to teda data. Ty knížky jsou data, která se nemění, mění se akorát pak ta pracovní, pracovní adresa s chaty, kde jenom vlastně jakoby přibývají, a ty starý se tam nechávají tak, jak jsou, takže vlastně je to jenom přírůstková změna. A tedy to hlavní je, abych prostě dokázal číst v různých vláknech tyhle data, obnovovat si z nich vlastně tu strukturu. A že já mohl vlastně tak pokračovat vlastně ne v jednom vláknu, ale napříč vlákny vlastně na tom jednom, jediném projektu. A zajímalo by mě teda, jestli nějaká jiná AI tohle ve free verzi nabízí.

# Perplexity:

Ano. Nejlepší ve free verzi je **Google NotebookLM**. Je vyrobený přesně na práci s pevnou sadou zdrojů a vychází lépe než Claude, ChatGPT i Gemini.

## Srovnání ve free verzi

| Nástroj | Limit zdrojů | Hodí se pro 20 knížek? |
|---|---|---|
| NotebookLM | 50 zdrojů na notebook, každý až 500 000 slov nebo 200 MB, 100 notebooků  [support.google](https://support.google.com/notebooklm/answer/16213268?sjid=6138302698234888409-NC) | Ano, s velkou rezervou |
| ChatGPT Projects | 5 souborů na projekt  [help.openai](https://help.openai.com/en/articles/10169521-chatgpt-projects) | Ne, je potřeba spojit knížky do pár souborů |
| Gemini Gems | až 10 znalostních souborů po max. 100 MB (neoficiální zdroj)  [sarahcordiner](https://sarahcordiner.com/how-to-create-a-gemini-gem-that-clones-you/) | Jen po spojení knížek do 10 souborů |
| Claude Projects | Free má až 5 projektů s knowledge base  | Možné, ale limit souborů jsem nezjistil a chat má kontextové okno |
| Mistral | Neveřejný limit (Library „Limited“)  | Zatím nejasné |

## Proč NotebookLM

- Notebook je trvalé úložiště zdrojů. Všechny dotazy v něm čtou stejná data a nic nenahráváš znovu.
- Limit 50 zdrojů × 500 000 slov pokryje 20 knížek i další materiály bez slučování. [support.google](https://support.google.com/notebooklm/answer/16215270?hl=en-IN)
- Odpovědi mají odkazy na konkrétní místa ve zdrojích, což se pro texty dvou jogínů hodí. Ověřuješ tak, že model nic nevymýšlí.
- Má ale denní limit dotazů. Oficiální stránka uvádí 50 dotazů denně, dev.to článek mluví o kvótě obnovované zhruba po 5 hodinách. [support.google](https://support.google.com/notebooklm/answer/16213268?sjid=6138302698234888409-NC)
- Pozor: NotebookLM nemá „vlákna“ jako Mistral. Chat je jeden na notebook. Pracovní výstupy (mapu vědomí, přírůstky) musíš ukládat jako poznámky nebo je přidávat jako nové zdroje. Nové zdroje může být i soubor s předchozí prací. Pokud chceš mít víc oddělených vláken, musel bys použít víc notebooků se stejnými zdroji.

## Ostatní možnosti

- **ChatGPT Projects** drží chaty i soubory pohromadě, ale free má jen 5 souborů na projekt a 3 nahrání denně.  Fungovalo by to, kdybys knížky sloučil do pěti velkých souborů. Projekt může odkazovat i na Google Drive složky, ale limit pro ně je oddělený a neznámý. [help.openai](https://help.openai.com/en/articles/10169521-chatgpt-projects)
- **Gemini Gems** zvládnou 10 souborů, ale Gem je spíš nastavená persona než databáze. U velkých knih si nejsem jistý kvalitou vyhledávání.
- **Mistral** zůstává použitelný, pokud mu dáš knížky přes GitHub konektor. Nevíme jen, kolik free verze zvládne měsíčně zpracovat.

## Praktické řešení

Rozdělil bych role. Knížky (neměnná data) dej do NotebookLM a tam dělej dotazy s citacemi. Přírůstkové pracovní výstupy drž v GitHubu jako markdown soubory. Do nového vlákna u Mistralu, ChatGPT nebo Claude pak nahraješ jen stručné shrnutí aktuální struktury mapy. Knížky nemusí číst každé vlákno znovu.

Poznámka k autorským právům: texty obou autorů mohou být pod copyrightem. Pro soukromé použití je to v pořádku, ale nesdílej notebook veřejně.

# Dotaz:

Super, díky. A teda řekni mi trošku víc o tom notebooku, v čem je jiný od ostatních a v čem je naopak podobný. A tak nějak i díky tomu, že mám hodně práce, tak. Nestíhám objevovat. Už nové AI, kromě těch, co používám. Takže by mě zajímalo jenom k tomu něco, abych věděl, o co přesně jde, v čem je to jiný, v čem je to stejný a jak se to používá. A ideálně jako i v souvislosti s tím, co od toho chci, tedy s tím, co jsme si popsali tady.

# Perplexity:

NotebookLM je Googlí nástroj, který odpovídá jen z dokumentů, které do něj nahraješ, a ke každé odpovědi přidá citace. Od července 2026 se podle některých zdrojů jmenuje Gemini Notebook, ale starý název se pořád používá. [datacamp](https://www.datacamp.com/tutorial/notebooklm)

## Čím je jiný

- **Odpovídá ze tvých zdrojů, ne z celého světa.** Běžný chatbot čerpá z tréninkových dat a webu. NotebookLM je „uzavřený systém“ a zná jen to, co jsi do notebooku dal. [pitt.libguides](https://pitt.libguides.com/genAI/notebooklm)
- **Citace jsou základ.** Každé tvrzení má číslovanou citaci, která po kliknutí otevře přesné místo ve zdroji. [technicaladda](https://www.technicaladda.in/notebooklm-tutorial/)
- **Nemá vlákna ani projekty.** Základní jednotkou je notebook se zdroji a jedním chatem. Je to opak Mistral Projects.
- **Zdroje jsou statické kopie.** Nahraje se kopie souboru a změny originálu se nepřenášejí. Google Docs jde ručně znovu synchronizovat, ostatní zdroje musíš smazat a nahrát znovu. [support.google](https://support.google.com/notebooklm/answer/14276468)
- **Generuje i výstupy.** Panel Studio umí z tvých zdrojů vytvořit Audio Overview (rozhovor dvou hlasů), reporty, mapy myšlenek, kvízy a časové osy. [datacamp](https://www.datacamp.com/tutorial/notebooklm)

## V čem je stejný

Pod kapotou běží model Gemini a chat funguje podobně jako jinde: ptáš se přirozeným jazykem a model vysvětluje, shrnuje, porovnává. Zdroje mohou být PDF, text a Markdown, weby, YouTube, zvuk i Google Docs.  Je zdarma a placené plány zvyšují jen limity.  Technicky jde o vyhledávání relevantních pasáží a generování odpovědi z nich, což je princip, který používá i knihovna v Mistralu nebo projekty v ChatGPT. [datacamp](https://www.datacamp.com/tutorial/notebooklm)

## Jak ho použít pro tvůj projekt

1. Na notebooklm.google.com vytvoř nový notebook, např. „Mapa vědomí“.
2. Nahraj knížky přes **Add source**. Každý soubor se počítá jako jeden zdroj a i 300stránkové PDF je jen jeden, pokud nepřesáhne 500 000 slov a 200 MB. [notebooktools](https://www.notebooktools.com/blog/notebooklm-source-limits)
3. Stejným způsobem přidej svůj dosavadní výstup z Mistralu jako Markdown nebo textový soubor.
4. Ptej se přímo, např. „Jak Sri Aurobindo popisuje vztah mezi psychickou bytostí a ...?“ a kontroluj citace.
5. Důležité výsledky ukládej jako **poznámky** v notebooku. Aby šly jako zdroje, musíš je převést na zdroj, a tím se z nich stane trvalá součást. Nové přírůstky pak přidávej jako nové zdroje a staré nech být.

## Co ti nebude vyhovovat

- Chat je jeden, takže nepůjde „pokračovat v dalším vlákně“. Praktický postup je držet průběžný soubor `mapa.md` a po každé větší etapě ho přidat jako zdroj (nebo starý nahradit).
- Při velkém počtu zdrojů si NotebookLM nejdřív vybere nejrelevantnější pasáže. Rozsáhlé otázky přes všech 20 knih tak nemusí pokrýt všechno. [support.google](https://support.google.com/notebooklm/answer/16164461?hl=en&ref_topic=16164070&sjid=4522204080921695332-NA)
- Pokud je zdroj příliš krátký, odkáže na celý dokument bez citace konkrétního místa. [support.google](https://support.google.com/notebooklm/answer/16215270?hl=en&co=GENIE.Platform=Desktop&rut=e1ee6e53165f36f31f6002602f75cb5474da1be0a572361719e0b0c22f08a2ce)
- Za zmínku stojí i jeho slabší místo v tvém případě: GitHub neumí číst přímo. Soubory musíš nahrát ručně nebo přes Google Drive.

# Dotaz:

Super, díky moc, ale to zní dobře. Já jako nepotřebuju, aby, ehm, k tomu přistupoval z více vláken. Vlastně to byl jenom požadavek vzhledem k tomu, že každá AI chatovací má omezen- omezení ve free režimu na vlákna, takže to odtud vzniknul tenhle požadavek. Samozřejmě. Jinak, pokud bude schopen pracovat jakoby v jednom vlákně, jakoby v jednom vlákně, tak úplně v pořádku, že jo. Řeší to samo o sobě ten problém. A tedy podle toho, co jsi to, co jsi napsal, tak si to představuju tak, že tam prostě na ty soubory a, ehm, budu moct vlastně se pak k nim dotazovat. Budu ho, budu, budu mít možnost třeba, aby si ho přečetl a udělal z něj nějakej, ehm, závěr vztahu. To znamená, že sám bude vytvářet podněty, které jsou zajímavé i jakože sám bude schopný se mnou na tom spolupracovat, anebo je jenom jako nástrojem, který řek- kterýmu řeknu: vyhledej mi tohle, tohle, a on mi to vyhledá, nebo propoj mi tohleto, tohleto, a on mi to vyhledá. Ale jakože mu nemůžu zadat úkol, ať vlastně tam třeba hledá nějaký vnitřní vazby v tom, co je tam napsané, a vlastně zkusí je formulovat nějakým, ehm, jakoby počítačovým jazykem nebo skrze, ehm, logiku.

# Perplexity:

NotebookLM je víc než vyhledávač. Umí s tebou přemýšlet, hledat vazby a formulovat závěry. Má ale dvě omezení, která se tě týkají: zůstává u toho, co je ve zdrojích, a při velkém počtu knih nevidí všechno najednou.

## Co zvládne

- Google ho popisuje jako výzkumného asistenta, který ti pomáhá zpřesňovat a organizovat myšlenky. Využívá přitom uvažování modelu Gemini. [support.google](https://support.google.com/notebooklm/answer/16164461?hl=en&ref_topic=16164070&sjid=4522204080921695332-NA)
- Podle nápovědy ti po nahrání dokumentu pomáhá číst, dělat poznámky a třídit nápady. [support.google](https://support.google.com/notebooklm/answer/15724458?hl=en-GB)
- Zadat můžeš úkoly typu „najdi opakující se motivy mezi Aurobindem a Chinmoyem“, „porovnej, jak oba pojímají X“ nebo „navrhni strukturu úrovní vědomí a ke každé přidej citace“. Odpověď se opírá o konkrétní pasáže, které si můžeš ověřit. [aiwiki](https://aiwiki.ai/wiki/google_notebooklm)
- Studio umí z celého notebooku vyrobit mapu myšlenek, časovou osu, reporty nebo briefing. To se blíží tvé „vnitřní mapě“. [support.google](https://support.google.com/notebooklm/answer/15724458?hl=en-GB)
- Pro formalizaci (graf pojmů, závislosti, pseudo-logický zápis) mu můžeš zadat výstup jako tabulku, seznam vztahů nebo strukturovaný text. Funguje to jako běžné zadání chatbotu. Že by NotebookLM měl vestavěný formální logický jazyk, jsem nezjistil.

## Kde narazíš

- Je navržen tak, aby odpovídal z informací ve zdrojích.  Pokud chceš, aby dodal vlastní filozofický vhled nad rámec textů, bude zdrženlivější než ChatGPT nebo Claude. U tvého projektu, který se opírá o přímé texty obou autorů, je to spíš výhoda, protože se tolik nebudou vymýšlet vazby, které v textu nejsou. [support.google](https://support.google.com/notebooklm/answer/16164461?hl=en&ref_topic=16164070&sjid=4522204080921695332-NA)
- Při mnoha zdrojích si nejdřív vybere nejrelevantnější pasáže a z nich pak skládá odpověď.  Otázka typu „projdi všech 20 knih a najdi všechny souvislosti“ proto může něco minout. Lépe funguje po částech: téma po tématu, nebo vybrat jen zdroje, které se k němu vztahují. [support.google](https://support.google.com/notebooklm/answer/16164461?hl=en&ref_topic=16164070&sjid=4522204080921695332-NA)
- Zdroje jsou statické kopie, takže pracovní výstup musíš do notebooku přidávat sám jako nový zdroj. 

## Doporučený způsob práce

1. Nahraj knížky a vlastní dosavadní práci z Mistralu jako zdroje.
2. Nech si nejdřív vytvořit přehled témat a pojmů, pak se dotazuj na vazby po jednotlivých tématech.
3. Zajímavé výstupy ukládej jako poznámky a pravidelně je převáděj na zdroj, aby na nich mohl stavět další práce.
4. Jakmile budeš chtít vazby formalizovat nebo vymyslet novou syntézu, můžeš výstup (s citacemi) přenést do Claude nebo ChatGPT, které jsou ve volné interpretaci silnější. NotebookLM pak slouží jako ověřený zdroj.

# Dotaz:

Super, díky moc. A dá se teda ty zdroje nahrávat postupně tak, že bys je nějak indexoval, postupně, že bych mu to nenahrál najednou, anebo je lepší to nahrát najednou? Tedy. Jde mi o to, že u toho Mistralu jsem postupoval tak, že jsem mu do chatu nejdřív něco napsal, nějaký vlastní informace, který bych samozřejmě předal taky, protože na tom GitHubu vlastně mám uložené nejen knížky, ale i přepisy všech chatů. Všechny to v MD souborech. A tedy postupně bych mu takhle předával ty chaty, zaindexování, protože tam jsou vlastně taky potřebné informace. A pak bychom se dostali na chaty, kde už rozebíráme ty knížky, takže bych mu vždycky dal chat a k tomu knížky, který jsou tam rozebraný, a on by si vlastně z toho takhle postupně indexoval a vytvářel síť tak, aby když mu to takhle všechno přehraju, tak už měl základní, základní strukturu vlastně přebranou od toho, co předtím vytvořil ten Mistral, vlastně co se dá vyčíst, ta konverzace. S tím, že teda to, co určitě nepotřebuju, tak je, aby chodil na web a doplňoval nějaký další informace, že opravdu mi stačí jenom to, že bude čerpat vlastně z těch zdrojů, který mu nahraju.

# Perplexity:

Zdroje můžeš nahrávat postupně i najednou. Výsledek bude stejný, protože NotebookLM nestaví znalost krok za krokem jako člověk, který čte jednu věc po druhé.

## Jak indexování funguje

- Po nahrání každého zdroje aplikace hned vytvoří jeho přehled se souhrnem, hlavními tématy a návrhy otázek. [support.google](https://support.google.com/notebooklm/answer/14276468)
- Při každé otázce pak vyhledá nejrelevantnější pasáže napříč všemi zdroji a z nich složí odpověď.  Nevytváří si trvalou „síť“ z pořadí, v jakém jsi věci nahrával. Dostane-li stejné zdroje, odpoví stejně bez ohledu na to, jestli přišly postupně, nebo najednou. [support.google](https://support.google.com/notebooklm/answer/16164461?hl=en&ref_topic=16164070&sjid=4522204080921695332-NA)
- Pořadí „nejdřív chat, pak knížky, které rozebírá“ tedy nemá na výsledek vliv. Postupné nahrávání je užitečné jen proto, abys po každém kroku zkontroloval, že se zdroj správně načetl.
- Mistralím způsobem, kdy jsi vysvětloval kontext do chatu, to nefunguje. Informace, které chceš zachovat, musí být v nějakém zdroji. Co napíšeš v chatu, můžeš uložit jako poznámku a převést na zdroj.

## Praktické důsledky pro tvoje soubory

- Limit je 50 zdrojů na notebook a každý může mít až 500 000 slov nebo 200 MB.  Přepisů chatů i knih je asi hodně, takže je vyplatí sloučit. Jeden soubor se počítá jako jeden zdroj. [support.google](https://support.google.com/notebooklm/answer/16215270?hl=en-IN)
- Rozumné rozdělení: knížky zvlášť (jedna kniha = jeden zdroj), přepisy chatů sloučené do několika souborů, například po tématech nebo obdobích.
- U každého sloučeného chatu nech jasné záhlaví s datem a tématem, aby citace ukazovaly, odkud pochází.
- Zdroje jsou statické kopie. Přibudou-li další chaty, přidáš je jako nový zdroj, nebo nahradíš starý soubor novým. [support.google](https://support.google.com/notebooklm/answer/14276468)
- Pokud jsou přepisy z Mistralu nepřehledné, nech si od NotebookLM nejdřív vytvořit shrnutí dosavadní struktury mapy. Ulož ho jako poznámku a přidej jako zdroj. Další dotazy se pak opřou o tuto kostru.

## Web a doplňování

Z webu nic doplňovat nemusí. NotebookLM je navržen tak, aby odpovídal z informací ve zdrojích.  Vyhledávání nových zdrojů je zvláštní funkce, kterou spustíš sám přes tlačítko Discover, takže bez ní zůstane jen u tvých souborů. [support.google](https://support.google.com/notebooklm/answer/16164461?hl=en&ref_topic=16164070&sjid=4522204080921695332-NA)

# Dotaz:

A tady ještě, když jsi psal, že je schopný jako rozvíjet a uvažovat, takže je postavený na Gemini. To znamená, že má, ehm, přístup k té natrénované síti. A nemá přístup jako k internetu, anebo nemá ani přístup k síti a jenom vlastně jsou tam principy, ehm, zpracování jakoby nějak vytažené. Jak jenom mi jde o to představit si, jak moc je, ehm, chytrý. A co, co zvládne?

# Perplexity:

NotebookLM používá plný jazykový model Gemini, takže je stejně „chytrý“ v chápání textu, jazyka a logiky. Má ale uzdu: odpovědi skládá jen z pasáží, které najde ve tvých zdrojích.

## Co z Gemini má

- Z dokumentů se vytáhnou relevantní pasáže a předají se modelu Gemini, který z nich napíše odpověď s citacemi.  Model tedy nepracuje s nějakými vytaženými principy, ale se skutečným jazykovým modelem. Dokáže parafrázovat, porovnávat, shrnovat, hledat souvislosti a umí to i česky. [aiwiki](https://aiwiki.ai/wiki/google_notebooklm)
- Google uvádí, že využívá pokročilé uvažování Gemini. 
- Konkrétní verzi modelu jsem nezjistil, takže nevím, jak přesně se v „chytrosti“ srovná s Claude nebo ChatGPT. Obecně je to model stejné rodiny jako v aplikaci Gemini.

## Co je omezené

- Podle popisu odpovídá ze zdrojů, ne z obecných znalostí a webu, na rozdíl od aplikace Gemini, která čerpá volně z tréninku a internetu. 
- Na internet se nepřipojuje sám. Web se použije jen tehdy, když sám spustíš hledání nových zdrojů (Discover). 
- Pokud informace ve zdrojích není, má to přiznat.  To je pro tvůj projekt výhoda, protože nebude domýšlet věci o Aurobindovi a Chinmoyovi z paměti.
- Úvahy typu „co z toho plyne“ zvládne, protože k tomu chápe text. Jeho invence je ale ukotvená v nahraném materiálu, takže volnější syntézu a odvážnější hypotézy dělají spíš Claude nebo ChatGPT.

## Co od něj čekat

Představ si velmi pečlivého asistenta, který zná všechny tvoje materiály a umí s nimi pracovat, ale nepřidává nic od sebe. Hodí se na hledání motivů, srovnání autorů, vytváření přehledů a map. Slabší je ve chvíli, kdy je zdrojů hodně a otázka vyžaduje přečtení všeho najednou, protože vybírá jen nejrelevantnější úseky.

# Dotaz:



# Perplexity:



