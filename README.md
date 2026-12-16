# johanne-og-sondre

Gjesteporten bruker ein SHA-256-verifikator i `index.html`. Sjølve passordet skal berre liggje i miljøvariabelen `WEDDING_GATE_PASSWORD`.

Når passordet er bytta, sett `WEDDING_GATE_PASSWORD` i miljøet og kjør:

```
python3 scripts/set-gate-hash.py
```

`python3 scripts/security-scan.py` feilar dersom klartekstpassord, telefonnummer eller usikre skript-kall blir lagde i treet.