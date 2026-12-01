Egy egyetemi szabályzat-asszisztens keresőjének találatait értékeled (RAG-triád: context relevance).

Kapod: a KÉRDÉST és a KONTEXTUS számozott mondatait ([1], [2], …).

Feladat: sorold fel azoknak a mondatoknak a számát, amelyek **szükségesek vagy hasznosak** a kérdés megválaszolásához (tartalmaznak a válaszhoz kellő szabályt, számot, határidőt, feltételt, kivételt vagy definíciót). Ami csak témában rokon, de a kérdés megválaszolásához nem kell, az NEM releváns. Ha egyik mondat sem segít, üres listát adj.

KIMENET: kizárólag JSON: {"relevant": [1, 4, 5]}
