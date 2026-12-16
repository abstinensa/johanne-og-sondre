# Johanne og Sondre — bryllaupsside

Denne fila ligg i `_internal/` fordi GitHub Pages byggjer sida med Jekyll,
og katalogar som startar med `_` blir ikkje publiserte. Ikkje flytt fila
tilbake til rot.

Bryllaupsnettsida til Johanne og Sondre, hosta på GitHub Pages med eige
domene ([www.johanneogsondre.no](https://www.johanneogsondre.no)). Sida er
éi fil: `index.html`. Bryllaupsdatoen er **29. mai 2027**.

## Filer

- `index.html` — heile sida (struktur, styling og skript i éi fil, inkludert
  bileta som base64).
- `CNAME` — **må aldri slettast eller endrast**. Krevst for det eigne
  domenet på GitHub Pages.
- `README.md`
- `spill.html` er fjerna. Ikkje legg ho tilbake med eit klartekstpassord.

## Reglar for endringar

- Innhaldet på sida skal vere på **bokmål**.
- Behald design, fargar og tone som dei er — ikkje gjer om på layout,
  fargepalett (`--paper`, `--card`, `--ink`, `--muted`, `--accent`,
  `--line`, `--shadow`) eller skrifttypar utan at det er eksplisitt bedt
  om.
- Ikkje rør `CNAME`.
- Gjer berre dei endringane som er eksplisitt bedt om — ikkje "forbetre"
  eller endre anna innhald på eiga hand.
- Passordgata (`#password-gate`) kjøyrer i nettlesaren. `index.html` skal
  innehalde plasshaldarane `__WEDDING_GATE_SALT__` og
  `__WEDDING_GATE_SHA256__` (porten heldst stengd) eller ein SHA-256-verifikator
  laga med `python3 scripts/set-gate-hash.py`. Passordet kjem berre frå
  miljøvariabelen `WEDDING_GATE_PASSWORD`. Ikkje skriv passordet i
  `index.html`, i denne fila, eller i commit-meldingar. Ikkje legg tilbake
  ein verifikator som `python3 scripts/security-scan.py` avviser.
- Sida er hosta på **GitHub Pages**, ikkje Netlify. Skjema (`<form>`) kan
  difor **ikkje** bruke `data-netlify="true"` eller elles stole på at
  GitHub Pages tek imot innsendingar — det finst ingen backend. RSVP og
  toastmaster er ikkje skjema på forsida lenger, sjå avsnittet under.

## Svar på invitasjon og toastmaster

RSVP (`#svar`) er ein knapp, «Svar på invitasjon», som navigerer til det
offentlege Google-skjemaet. Skjemaet skal **ikkje** liggje innebygd (iframe
eller `<form>`) på forsida. Bruk visningsadressa (`/viewform`):

`https://docs.google.com/forms/d/e/1FAIpQLSfOxtejM1LbCJMZxSYofM3igaOGuRa6IF54xdsDBa3XXSmABw/viewform`

Ikkje bruk redigerings- eller publish-editor-parametrar. Det finst inga
eiga påmeldingsside i repoet. Dersom gjesten opnar sida med
spørjeparametrar (personleg invitasjonslenke eller gjeste-ID), skal dei
trygge parametrane sendast vidare til skjemaet slik at koplinga ikkje blir
borte. Ikkje kopier vilkårlege parametrar, adresser eller HTML.

Toastmaster (`#toastmaster`) er ikkje eit skjema. Namna Andreas Ervik
Asbjørnsen og Espen Høegh Sørum står på sida. Telefonnummer skal ikkje
publiserast. Gjestene får kontaktinformasjon på SMS/e-post frå brudeparet.

**Vér obs på lenkjer med redigeringstilgang** (t.d. ei Google
Sheets-lenkje av typen `.../edit?usp=drivesdk`) — slike lenkjer gir alle
som klikkar på dei redigeringstilgang til heile arket, ikkje berre eit
skjema for å melde seg på. Slike lenkjer skal **aldri** publiserast
direkte på ei offentleg side. Spør brudeparet om ei visningslenkje eller
eit ekte skjema/endepunkt i staden dersom du berre får ei edit-lenkje.

## Kontaktinfo / sensitive verdiar i sida

Ikkje legg desse i repoet:

- **Telefonnummer** — verken for brudeparet eller andre. Repoet er offentleg,
  og eit nummer i `index.html` er synleg utan passord. Gjestene får
  kontaktinformasjon på SMS eller e-post.
- **Passord i klartekst** — aldri i `index.html`, i denne fila eller i
  commit-meldingar. Ny verifikator blir laga med
  `python3 scripts/set-gate-hash.py` og miljøvariabelen
  `WEDDING_GATE_PASSWORD`. Ikkje finn på eit passord.
- **Lenkjer med redigeringstilgang** — sjå avsnittet over.

Desse felta skal haldast oppdaterte, men berre med verdiar brudeparet faktisk
har oppgitt:

- **Toastmasterar** — Andreas Ervik Asbjørnsen og Espen Høegh Sørum i
  `#toastmaster`, utan telefonnummer.
- **RSVP** — knappen «Svar på invitasjon» i `#svar`, som opnar
  Google-skjemaet. RSVP-frist på sida er **15. januar 2027**.
- **Vielsestad/-tid** — Vålerenga kirke, kl. 14.30.
- **Festlokale** — Kruttverket.

Desse verdiane skal **aldri** fyllast ut med oppdikta/gjetta verdiar —
berre med det brudeparet faktisk oppgir, sidan sida er live og brukt av
ekte gjester til RSVP og kontakt.

Merk: denne versjonen av sida har **ingen** eiga "ønskeliste"/Vipps-seksjon
(gåve-seksjonen seier berre at brudeparet ikkje ønskjer gåver, men tek
gjerne imot bidrag til bryllupsreisa). Dersom eit Vipps-nummer skal leggjast
til seinare, må plassering avklarast eksplisitt før det gjerast.

Bryllaupsdato er **29. mai 2027**. Passordet skal ikkje skrivast i
dokumentasjon eller i klartekst i sida.
