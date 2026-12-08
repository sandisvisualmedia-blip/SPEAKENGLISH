# Pārbaude pirms publicēšanas

Katra izmaiņa vispirms nonāk zarā `dev`. GitHub automātiski palaiž `dev/check.py`.
**Tikai ja visi punkti ir ✅**, izmaiņa tiek pārnesta uz `main`, un Netlify to publicē.
Ja kāds punkts ir ❌, lietotāju lietotne paliek iepriekšējā, strādājošā versijā.

## Automātiskie punkti (dev/check.py)

1. Galvenais skripts atrasts
2. JavaScript sintakse bez kļūdām
3. Service worker (sw.js) sintakse
4. manifest.json derīgs, ikonas eksistē
5. iPhone ikona un manifest pieslēgti
6. Testa āķis ievietojams
7. Saturs: visas frāzes pilnas, bez dublikātiem, ≥4 katrā nodarbībā
8. Sarunas: visas rindas un atbilžu varianti pilni
9. Izruna: th un w vārdiem ir pareizā atzīme (nevis „ze”, „s”, „v”)
10. Iepazīšanās ekrāns un vārda ievade strādā
11. Nepareiza atbilde: −1 sirsniņa, sarkanais panelis, jautājums atkārtojas
12. Sirsniņas beidzas → parādās „Sirsniņas beigušās” logs
13. **Visas nodarbības izspēlējamas līdz beigām** (katrs uzdevumu veids, katra frāze)
14. XP, dzintari un progress saglabājas
15. Progress paliek pēc lapas pārlādes
16. Visas cilnes atveras (Mācīties, Vārdi, Līga, Skolotājs, Veikals, Profils)
17. Vecais lietotāja progress ielādējas un nepazūd
18. Nekas neiziet ārpus ekrāna uz maza telefona (360px)

Palaist lokāli: `pip install playwright && python -m playwright install chromium && python3 dev/check.py`

## Ar roku uz īsta telefona (pēc lielām izmaiņām)

- [ ] Atver https://runaangliski.netlify.app iPhone Safari — sākuma ekrāns parādās un pazūd
- [ ] Izspēlē vienu nodarbību — skaņa un izruna dzirdama
- [ ] Mikrofona uzdevums — atļauj mikrofonu, pasaki frāzi
- [ ] Lietotne no sākuma ekrāna ikonas atveras bez Safari joslām
- [ ] Iepriekšējais progress (XP, sērija) saglabājies
