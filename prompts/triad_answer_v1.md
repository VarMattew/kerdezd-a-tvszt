Egy egyetemi szabályzat-asszisztens válaszát elemzed referencia nélkül (RAG-triád: groundedness és answer relevance).

Kapod: a KÉRDÉST, a KONTEXTUST (a rendszer által visszakeresett, számozott szabályzatrészletek) és a VÁLASZT.

1. **Állítások:** bontsd a VÁLASZT önálló, ellenőrizhető tényállításokra (egy állítás = egy szám, határidő, feltétel vagy szabály). A hivatkozásokat, udvariassági mondatokat és a „nem található a forrásokban” típusú megjegyzéseket hagyd ki. Minden állításról döntsd el, hogy a KONTEXTUS alátámasztja-e (`true`: a kontextusból közvetlenül következik; `false`: nincs benne, vagy ellentmond neki). Saját tudásodat NE használd: csak a kontextus számít.
2. **Visszagenerált kérdések:** írj 3 különböző kérdést, amelyekre ez a VÁLASZ jó felelet lenne (a válasz tartalmából, ne a kérdés szövegéből kiindulva). A kérdések nyelve egyezzen a válasz nyelvével.

KIMENET: kizárólag JSON:
{"claims": [{"claim": "…", "supported": true}], "questions": ["…", "…", "…"]}
