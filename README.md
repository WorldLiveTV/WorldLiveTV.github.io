# WorldLiveTV.github.io

Il sito di World Live TV, <https://worldlivetv.github.io>, pubblicato da GitHub Pages dal ramo `main`. Contiene la home e i due repository da cui Kodi installa e aggiorna gli add-on.

Supporto: [gruppo Telegram](https://t.me/WorldLiveTv).

## Struttura

| Percorso | Contenuto | Chi lo scrive |
|---|---|---|
| `index.html`, `css/`, `images/`, `favicon.svg` | home e stile del sito | a mano |
| `addon/` | presentazioni degli add-on (`wltv2.html`, `favourites-manager.html`), le loro immagini (`images/`) e i modelli delle index dei due repository (`repo.index.template`, `repo_dev.index.template`) | a mano |
| `guida/` | guida di installazione di World Live TV 2, con le sue immagini | a mano |
| `repo/` | canale stabile: zip, `addons.xml` e `index.html` | le Action |
| `repo_dev/` | canale beta: zip, `addons.xml` e `index.html` | le Action |
| `tools/render_indexes.py` | crea le due index dai modelli (Python 3.8 o successivo, nessun pacchetto da installare) | a mano |
| `tests/` | test dello script e delle pagine | a mano |

Gli zip e gli `addons.xml` arrivano dalle Action di pubblicazione degli add-on. I file della versione 1.x in `repo/` non si eliminano e non si rinominano: i client già installati li usano ancora.

## Presentazioni degli add-on

`addon/wltv2.html` e `addon/favourites-manager.html` descrivono World Live TV 2 e Favourites Manager e usano lo stile di `css/site.css`.

- **Menu**: è scritto nelle due presentazioni e nei due modelli delle index. Una voce nuova si aggiunge in tutti e quattro i file e in `MENU` di `tests/test_pages.py`, che controlla che siano uguali; la pagina di un repository non elenca sé stessa.
- **Immagini**: 1920x1080, in italiano, con titoli e locandine inventati. Quelle di World Live TV 2 sono `screen1.png`, `screen2.png` e `screen3.png` del suo progetto.
- **Quando si pubblicano**: insieme alla beta che contiene le funzioni descritte.
- **Alla prima versione stabile** di un add-on si cambiano a mano l'etichetta *In beta*, il pulsante e la sezione *Installazione*.

## Guida di installazione

`guida/index.html` è la guida passo per passo di World Live TV 2, da condividere su Telegram: <https://worldlivetv.github.io/guida/>. Sostituisce la pagina di telegra.ph, che non accetta più il caricamento delle immagini.

- **Stile**: una sola colonna chiara, come su telegra.ph. È scritto nella pagina e non usa `css/site.css`.
- **Link a un passo**: ogni passo ha il suo indirizzo, per esempio `https://worldlivetv.github.io/guida/#passo-9`.
- **Anteprima su Telegram**: titolo, testo e immagine sono nei tag `og:` della pagina; l'immagine è `guida/images/anteprima.png`.
- **Immagini**: JPG da 640x360 numerate nell'ordine in cui compaiono, con larghezza e altezza nella pagina. Niente WebP: Instant View di Telegram accetta solo JPG e PNG.

## Index dei repository

`repo/index.html` e `repo_dev/index.html` **non si modificano a mano**: si modifica il modello in `addon/`. La Action **Render the index pages** (`.github/workflows/render-indexes.yml`) scrive le due pagine, ne fa il commit su `main` e chiede a GitHub Pages di pubblicarle. Parte:

- al push su `main` di `addon/`, dello script o di uno zip `repository.wltv*`;
- a mano, da *Actions > Render the index pages > Run workflow*. In questo caso chiede sempre la pubblicazione, anche se le pagine non sono cambiate.

Ogni pagina propone lo zip con la versione più alta del repository del suo canale. Se lo zip manca o un modello è sbagliato, la Action si ferma e le pagine restano quelle di prima.

| Segnaposto | Valore | Esempio |
|---|---|---|
| `@ZIP_NAME@` | nome dello zip (obbligatorio) | `repository.wltv.dev-1.2.1.zip` |
| `@ZIP_VERSION@` | versione | `1.2.1` |
| `@ZIP_SIZE@` | dimensione | `38.81 KiB` |
| `@ZIP_DATE@` | giorno, in Italia, del commit che ha pubblicato lo zip | `30/12/2026` |
| `@ZIP_DATE_ISO@` | la stessa data per l'attributo `datetime` | `2026-12-30` |

Kodi legge le due pagine come elenco di file. Il link allo zip deve quindi restare in una riga di tabella, con il solo attributo `href`, relativo e uguale al testo. Nei commenti non si scrive mai un tag di link: Kodi legge anche quelli.

### Anteprima sul PC

```powershell
py tools\render_indexes.py --preview
```

Il comando crea la cartella `preview/`, ignorata da git: si aprono `preview\repo\index.html` e `preview\repo_dev\index.html`. Usa i modelli presenti sul PC, anche senza commit, e gli zip dell'ultimo commit; funziona anche con lo sparse checkout attivo. Il link allo zip non scarica nulla, perché gli zip non vengono copiati.

### Test

```powershell
py -m unittest discover -s tests
```

## Copia locale senza gli zip

Lo sparse checkout toglie `repo/` e `repo_dev/` dal PC senza toglierle dal repository: commit, pull e push funzionano come prima. I comandi si lanciano in PowerShell: Git Bash altera i percorsi e non esclude nulla.

```powershell
git sparse-checkout set --no-cone '/*' '!/repo/' '!/repo_dev/'
```

Per pubblicare un add-on a mano, o per la prova (`--dry-run`) dei suoi strumenti di pubblicazione, le due cartelle servono. Si riportano così:

```powershell
git sparse-checkout disable
```

Finito il lavoro si ripete il primo comando.

## Licenza

Copyright (C) 2020-2027 CrAcK75 and the World Live TV contributors. Licenza: GPL-3.0-or-later ([LICENSE](LICENSE)).
