# anonymousdev-1 source

**AltStore / SideStore / LiveContainer / Note's source** for the apps by **anonymousdev-1**:
**Note's**, **Calculatrice** and **calcul'ette**.

> Source **AltStore / SideStore / LiveContainer / Note's** des apps d'**anonymousdev-1** :
> **Note's**, **Calculatrice** et **calcul'ette**.

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/T6S12AUCBR)

---

## 🇬🇧 English

### What this is
A single source file (`apps.json`) that lists all three apps, read automatically by
AltStore, SideStore, LiveContainer and Note's. Add it once, and new releases appear
in your app's "Sources" tab with no extra steps.

### Add the source
Open this link on your device, in the app you want to add the source to
(AltStore, SideStore, LiveContainer or Note's):

**➡️ [Add anonymousdev-1 source](https://akaalias.github.io/?source=https://anonymousdev-1.github.io/source/apps.json)**

Or add it manually:

| App | Where | URL |
|---|---|---|
| AltStore / SideStore | Sources → + → URL | `https://anonymousdev-1.github.io/source/apps.json` |
| LiveContainer | Settings → Sources → + → URL | `https://anonymousdev-1.github.io/source/apps.json` |
| Note's | Sources → + → URL | `https://anonymousdev-1.github.io/source/apps.json` |

Works on iOS 15+ (AltStore 1.5+ / SideStore / LiveContainer 3.x / Note's).

### How it is kept up to date
`scripts/update.py` rebuilds `apps.json` from the GitHub releases of the three apps:
it downloads each `.ipa`, reads the **real** bundle ID, version, build, minimum iOS,
privacy strings and entitlements from inside the IPA, and writes them into the source.
A GitHub Action runs it on every release and every 6 hours — so the source always
matches what is actually in the IPA.

### Included apps
- **Note's** — run iOS apps (`.ipa`) without installing them, hidden behind a Notes app. ([repo](https://github.com/anonymousdev-1/Note-s))
- **Calculatrice** — a real iOS 26-style calculator that secretly launches one hidden app. ([repo](https://github.com/anonymousdev-1/calculette_vault))
- **calcul'ette** — 🔞 18+ native Pornhub player hidden behind a calculator. ([repo](https://github.com/anonymousdev-1/calcul-ette))

---

## 🇫🇷 Français

### Ce que c'est
Un seul fichier source (`apps.json`) qui liste les trois apps, lu automatiquement par
AltStore, SideStore, LiveContainer et Note's. Ajoutez-le une fois, et les nouvelles
versions apparaissent dans l'onglet « Sources » sans rien faire de plus.

### Ajouter la source
Ouvrez ce lien sur votre appareil, dans l'app où vous voulez ajouter la source
(AltStore, SideStore, LiveContainer ou Note's) :

**➡️ [Ajouter la source anonymousdev-1](https://akaalias.github.io/?source=https://anonymousdev-1.github.io/source/apps.json)**

Ou ajoutez-la manuellement :

| App | Où | URL |
|---|---|---|
| AltStore / SideStore | Sources → + → URL | `https://anonymousdev-1.github.io/source/apps.json` |
| LiveContainer | Réglages → Sources → + → URL | `https://anonymousdev-1.github.io/source/apps.json` |
| Note's | Sources → + → URL | `https://anonymousdev-1.github.io/source/apps.json` |

Fonctionne sur iOS 15+ (AltStore 1.5+ / SideStore / LiveContainer 3.x / Note's).

### Comment elle est tenue à jour
`scripts/update.py` régénère `apps.json` à partir des releases GitHub des trois apps :
il télécharge chaque `.ipa`, lit le **vrai** bundle ID, la version, le build, l'iOS
minimum, les textes de confidentialité et les entitlements directement dans l'IPA, et
les écrit dans la source. Une Action GitHub l'exécute à chaque release et toutes les 6
heures — donc la source correspond toujours à ce qu'il y a réellement dans l'IPA.

### Apps incluses
- **Note's** — lance des apps iOS (`.ipa`) sans les installer, cachées derrière une app Notes. ([dépôt](https://github.com/anonymousdev-1/Note-s))
- **Calculatrice** — une vraie calculatrice façon iOS 26 qui lance en secret une app cachée. ([dépôt](https://github.com/anonymousdev-1/calculette_vault))
- **calcul'ette** — 🔞 18+ lecteur Pornhub natif caché derrière une calculatrice. ([dépôt](https://github.com/anonymousdev-1/calcul-ette))

---

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/T6S12AUCBR)
