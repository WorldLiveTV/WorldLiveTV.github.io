# Roadmap WorldLiveTV.github.io - Pagine degli add-on

> Stato al 30/12/2026: S1 pubblicata; S2 e S3 sviluppate e unite, da pubblicare: la S2 con il push di `CrAcK75.github.io`, la S3 insieme alle prossime beta dei due add-on. Nessuna fase resta da sviluppare.

## 1. Obiettivo

Chi apre le pagine di `repo` e `repo_dev` trova un menu che porta alla presentazione dei due add-on distribuiti, World Live TV 2 e Favourites Manager. Chi cura il sito lavora solo in `addon/`: le due index le scrive una Action, e sul PC non servono più gli zip.

La stessa struttura si porta poi su `CrAcK75.github.io`, il sito di XPlayer, che ha già menu e presentazione.

## 2. Punto di partenza

| Area | Cosa c'è oggi | Cosa manca |
|---|---|---|
| Index di `repo` e `repo_dev` | scritte a mano, con un menu: Home, l'altro repository, Telegram | voci degli add-on; `repo_dev` offre ancora `repository.wltv.dev-1.2.0.zip`, ma è pubblicata la 1.2.1 |
| Presentazioni | nessuna. Il modello è `repo/xplayer.html` di `CrAcK75.github.io` | World Live TV 2 e Favourites Manager |
| Home | sezione `#versione-2` | dice che World Live TV 2 "non è ancora scaricabile da questo sito", ma è in `repo_dev` |
| Pubblicazione | le Action dei due add-on salvano zip e `addons.xml` con un commit su `main`; non toccano le due index | una Action del sito che scriva le index |
| Copia locale | contiene anche tutti gli zip | sparse checkout |

## 3. Decisioni

| # | Tema | Decisione | Data |
|---|---|---|---|
| D1 | Dove stanno le pagine | in `addon/`, nella radice: presentazioni e modelli delle due index, con un'estensione che il browser non apre come pagina | 30/12/2026 |
| D2 | Chi scrive le index | una Action copia i modelli in `repo/index.html` e `repo_dev/index.html`. Le due pagine restano lì perché Kodi vi cerca lo zip del repository | 30/12/2026 |
| D3 | Zip sul PC | `repo/` e `repo_dev/` si escludono con lo sparse checkout, non con `.gitignore`: git lo ignora per i file già tracciati, e la Action salterebbe gli zip nuovi | 30/12/2026 |
| D4 | Branch | resta solo `main`, da cui GitHub Pages pubblica il sito. Il `develop` del sito è fermo al 24/12/2026 e non si usa | 30/12/2026 |
| D5 | crack75 | stessa struttura, in una fase successiva | 30/12/2026 |
| D6 | Push | li fa sempre l'utente | 30/12/2026 |
| D7 | Dati dello zip | nome, dimensione e data si leggono dall'ultimo commit di git, non dal disco: così l'anteprima funziona anche con lo sparse checkout. La data è il giorno, in Italia, del commit che ha pubblicato lo zip | 30/12/2026 |
| D8 | Prima scrittura delle index | la fa la Action al primo push, non lo sviluppo: è la prova dell'intero percorso | 30/12/2026 |
| D9 | Da dove si pubblica XPlayer (era A1) | da `CrAcK75.github.io.publish`, una seconda copia completa del sito usata solo dallo strumento di pubblicazione. È la proposta della roadmap, applicata nella S2 senza una conferma esplicita: per cambiarla basta `siteFolder` in `publish.json` | 30/12/2026 |

**Proposte**, approvate dall'utente con l'avvio della S3 il 30/12/2026:

| # | Tema | Proposta |
|---|---|---|
| P1 | Nomi | `addon/wltv2.html`, `addon/favourites-manager.html`, `addon/images/`, `addon/repo.index.template`, `addon/repo_dev.index.template` |
| P2 | Menu | Home, World Live TV 2, Favourites Manager, l'altro repository, Telegram; uguale nelle index e nelle presentazioni, dove i repository sono due. YouTube non c'è: è solo una dipendenza |
| P3 | Contenuto | le presentazioni descrivono le versioni in `develop` ed escono insieme alle prossime beta: l'interfaccia a tutto schermo di Favourites Manager e la colonna delle categorie di World Live TV 2 non sono nelle beta5 e beta15 |
| P4 | Schermate | quelle di Favourites Manager, oggi in inglese, si rifanno in italiano con dati inventati |
| P5 | Canale stabile | le presentazioni dicono che i due add-on sono per ora solo in beta, con il link a `repo_dev`. La frase si cambia a mano alla prima stabile |

## 4. Fasi

| Fase | Risultato | Dipende da | Stato | Riferimento |
|---|---|---|---|---|
| S1 | Le index nascono da `addon/` e gli zip spariscono dal PC | - | ✅ Pubblicata | branch `feature/generated-indexes` |
| S2 | Stessa struttura su `CrAcK75.github.io` | S1 pubblicata | 🟡 Da pubblicare | branch `feature/generated-indexes` nel sito, `feature/site-pages` in XPlayer, `feature/xplayer-publish-clone` in Plugin Publisher |
| S3 | Menu e presentazioni dei due add-on | S1 | 🟡 Da pubblicare con le prossime beta | branch `feature/addon-pages` |

S2 e S3 non dipendono l'una dall'altra.

### S1 — Le index nascono da `addon/` e gli zip spariscono dal PC

- **Voci**:
  - pull di `main` (mancano le pubblicazioni di beta5 e beta15), poi branch di lavoro;
  - `addon/repo.index.template` e `addon/repo_dev.index.template`, dalle index attuali. Nome, versione, dimensione e data dello zip diventano segnaposto;
  - script `tools/render_indexes.py`, solo libreria standard, con i test: trova lo zip più recente del repository nella cartella del canale e scrive `index.html`. Se lo zip manca, si ferma senza scrivere. Un'opzione crea in una cartella ignorata da git un'anteprima da aprire sul PC;
  - `.github/workflows/render-indexes.yml`: parte a mano, al push su `main` di `addon/**` o dello script, e quando cambia uno zip `repository.wltv*`. Fa un commit solo se una index è cambiata;
  - home: la sezione `#versione-2` dice che la beta si installa da `repo_dev`, con il link;
  - `README.md`: struttura del sito, anteprima, sparse checkout e come disattivarlo per pubblicare a mano;
  - in `plugin.video.wltv`, `docs/RILASCIO.md`: togliere l'istruzione di aggiornare a mano le due index.
- **Dopo il push dell'utente**: controllare che la Action riesca e che il sito online mostri le index nuove, poi l'utente attiva lo sparse checkout in PowerShell con `git sparse-checkout set --no-cone '/*' '!/repo/' '!/repo_dev/'`.
- **Fatto quando**: `https://worldlivetv.github.io/repo_dev/` offre `repository.wltv.dev-1.2.1.zip` senza che nessuno abbia modificato la index a mano, Kodi vede lo zip nelle due sorgenti, e sul PC `repo` e `repo_dev` non ci sono con `git status` pulito.
- **Note tecniche**:
  - Kodi legge la pagina come elenco di file: il link allo zip ha solo `href`, relativo e uguale al testo, dentro una riga di tabella. Nei commenti non si scrive mai un tag di link.
  - Non serve elencare `addons.xml`, come fa crack75: `SITE_URL` ha maiuscole diverse dall'indirizzo scritto dagli utenti proprio per evitare quel problema.
  - Un commit fatto con `GITHUB_TOKEN` non fa ripartire GitHub Pages (documentazione di GitHub). La Action deve quindi chiedere la pubblicazione con `POST /repos/{owner}/{repo}/pages/builds`. Non è documentato quale permesso serva: provare `pages: write`; se non basta, fare il push con una deploy key, che crea l'utente.
  - Gli add-on pubblicano con una deploy key: verificare che quel push faccia partire la Action del sito. Se non succede, va avviata dai loro workflow.
  - Una pubblicazione può arrivare mentre la Action lavora: prima del push si riallinea a `main` e riprova.
  - Lo sparse checkout è stato provato su una copia: commit e pull non toccano i 58 file esclusi e `git sparse-checkout disable` li riporta. In Git Bash il comando altera i percorsi e non esclude nulla.
  - Mai eliminare o rinominare i file della 1.x in `repo/` (regola 17 dell'`AGENTS.md` di `plugin.video.wltv`).
- **Esito (30/12/2026)**: script, test, Action, home e documenti fatti; in `plugin.video.wltv` aggiornati `docs/RILASCIO.md` e `README.md` (branch `docs/site-generated-indexes`). I comandi della Action che scrivono e fanno il push sono stati provati su un remoto locale, anche con una pubblicazione concorrente. **Da provare dopo il push**: il permesso per `pages/builds`, l'avvio dopo il push di un add-on con la deploy key, lo zip visto da Kodi, lo sparse checkout sulla copia vera. **Limite noto**: la Action del sito riprova il push, quelle degli add-on no; se le due lavorano nello stesso momento, il push dell'add-on può essere rifiutato e il suo job va ripetuto.
- **Dopo il push (30/12/2026)**: la Action ha scritto le due index e il sito le mostra; `repo_dev` offre `repository.wltv.dev-1.2.1.zip` e lo sparse checkout è attivo con `git status` pulito. Resta da vedere l'avvio della Action dopo il push di un add-on con la deploy key, alla prossima pubblicazione di un pacchetto `repository.wltv*`.
- **In parallelo**: no.

### S2 — Stessa struttura su `CrAcK75.github.io`

- **Voci**:
  - in `CrAcK75.github.io`: `addon/xplayer.html` con le immagini, i modelli delle due index, lo script e la Action della S1. `repo/xplayer.html` diventa un rimando alla pagina nuova;
  - in `plugin.video.xplayer`: `tools/publish_addon.py` smette di scrivere index e presentazione; `kodi-repository/index.html`, `xplayer.html` e `xplayer/` si spostano nel sito; test, `README.md`, `AGENTS.md` (regola 37) e la decisione D21 della sua `roadmap.md` aggiornati;
  - pubblicazione di XPlayer secondo D9; se cambia la cartella, `siteFolder` nella configurazione di `plugin.publisher`;
  - sparse checkout nella copia locale del sito.
- **Fatto quando**: si pubblica una versione di XPlayer senza riportare `repo` e `repo_dev` nella cartella di lavoro del sito, e online le due index e la presentazione sono corrette.
- **Note tecniche**:
  - Le pagine di crack75 hanno parti che dipendono dal canale e dalla presenza di XPlayer (`only repo`, `only published`...): lo script deve gestirle.
  - Qui le index devono continuare a elencare `addons.xml` e `addons.xml.md5`.
  - Lo strumento legge i file già pubblicati, quindi non può lavorare in una copia con lo sparse checkout attivo.
- **In parallelo**: no.
- **Esito (30/12/2026)**: fatto nei tre progetti. Provato su copie temporanee, con i comandi veri della Action: una beta e una stabile pubblicate dalla copia completa, pagine e MD5 corretti, `repo` e `repo_dev` mai tornati nella copia di lavoro.
- **Decisioni prese nello sviluppo**:
  - un solo modello, `addon/index.template`, con le parti `only repo`, `only repo_dev`, `only published` e `only unpublished`; zip, nome del repository e presenza di XPlayer si leggono dall'`addons.xml` del canale;
  - il rimando `repo/xplayer.html` lo scrive lo script, come le index;
  - la presentazione è una pagina fissa: se XPlayer ha o no una versione stabile lo dice la pagina di `repo`, che si aggiorna da sola;
  - lo strumento di XPlayer si ferma se nella copia del sito mancano `repo` o `repo_dev`;
  - le istruzioni usano i nomi italiani ufficiali di Kodi, e la pagina beta spiega di scegliere "Qualsiasi repository" per la beta di YouTube, come nella S3.
- **Prima del push**: nella copia di lavoro del sito c'è la pubblicazione di XPlayer `1.0.0~beta3` senza commit. Va salvata tutta, `repo/xplayer.html` compreso, e pubblicata con lo stesso push: la Action sostituisce poi quella pagina con il rimando.
- **Dopo il push dell'utente**: controllare che la Action riesca e che le pagine online siano giuste; poi `git pull` e sparse checkout nella copia di lavoro e clone di `CrAcK75.github.io.publish`, con i comandi del `README.md` di quel sito.

### S3 — Menu e presentazioni dei due add-on

- **Voci**:
  - `addon/wltv2.html`: mosaico, "Rivedi la TV", "Film e serie", ricerca in tutte le fonti, liste e guida TV, preferiti, impostazione che accende l'interfaccia a tutto schermo, installazione. Dice per quali fonti serve l'account;
  - `addon/favourites-manager.html`: cartelle e sottocartelle, aggiunta dal menu contestuale, film e serie con locandina, widget, cestino, backup e sincronizzazione, interfaccia a tutto schermo, installazione;
  - stile di `css/site.css`, struttura di `xplayer.html`, leggibili da telefono;
  - immagini in `addon/images/`: `screen1.png`, `screen2.png` e `screen3.png` di World Live TV 2 da `develop`, già pronte; quelle di Favourites Manager nuove, in italiano;
  - menu nei due modelli delle index e nelle due pagine; link alle presentazioni dalla home.
- **Fatto quando**: dalle index di `repo` e `repo_dev` si aprono le due presentazioni e da lì si torna ai repository, da PC e da telefono; Kodi continua a mostrare lo zip nelle due sorgenti; ogni funzione descritta c'è nella beta pubblicata.
- **Note tecniche**:
  - Kodi si avvia in una finestra, con un profilo isolato e dati inventati; quello dell'utente va chiuso prima, quindi va chiesto. A finestra ferma si cattura la finestra di Windows: lo screenshot di Kodi può essere un fotogramma vecchio.
  - Le voci del menu puntano a `../addon/...`: il testo è diverso dall'indirizzo, quindi Kodi non le prende per file.
  - Il merge si può fare prima; il push aspetta le prossime beta dei due add-on, che decide l'utente.
- **In parallelo**: le due presentazioni, dopo aver fissato stile e menu.
- **Esito (30/12/2026)**: presentazioni, immagini, menu e link dalla home fatti; `tests/test_pages.py` controlla indirizzi locali, menu e testo alternativo delle immagini. Pagine provate sul PC e a 375 pixel; in un Kodi isolato `Installa da file zip` mostra un solo zip in ognuna delle due sorgenti.
- **Decisioni prese nello sviluppo**:
  - le istruzioni usano i nomi italiani ufficiali di Kodi ("Sorgenti sconosciute", "Gestore file");
  - la pagina di `repo_dev` spiega di impostare `Aggiorna add-on ufficiali da` su `Qualsiasi repository`: World Live TV 2 richiede una versione di YouTube che non è nel repository ufficiale e con l'impostazione normale Kodi rifiuta l'installazione;
  - le presentazioni rimandano a `repo_dev` per i passi completi, così sono scritti in un posto solo.
- **Prima del push**: controllare che le beta pubblicate contengano le funzioni descritte, in particolare l'interfaccia a tutto schermo di Favourites Manager e la colonna delle categorie di World Live TV 2. **Dopo**: aprire le pagine online da PC e da telefono.

## 5. Decisioni aperte

Nessuna.

## 6. Rinviato o escluso

- **Branch separato per il sito pubblicato (`gh-pages`)**: escluso, con lo sparse checkout non serve.
- **Storia di git più leggera**: gli zip vecchi restano nella storia del repository; toglierli richiede di riscriverla.
- **Presentazione della 1.x**: la descrive già la home.
