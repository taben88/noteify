NJE mérnökinfó L-LA01 MI projekt
================================

Egy egyszerű pipeline-on alapuló jegyzetkészítést segitő applikáció, ami:

1. rövid hangjegyzetet leiratoz, 
2. kulcsszavaz, 
3. illetve összefoglal jegyzetté, aminek címet ad.

A jegyzet készitésekor a folyamat a kiválasztott kulcsszavakat megkapja a promptban. Azzal az utasítással, hogy ezek alapján súlyozza, hogy a bemeneti tartalom mely részeire koncentrál a jegyzetben és címben.

Követelmények
=============

- az applikáció magyar nyelvet támogatja
- az applikációnak egy beszélővel, max. 3000 szavas/ 10-15 perces felvétellel kell számolnia
- HITL, a felhasznalónak minden lépés előtt lehetősége kell, hogy legyen az eredményt módosítani:
	1. leirat javitása
	2. kulcsszavak törlése, javitása, hozzáadása
	3. cím, összefoglaló jegyzet javitása

Működés
=======

|#  |Lépés                                 |
|---|--------------------------------------|
|1  |leiratozó modell                      |
|2  |user prompt                           |
|3  |(klasszikus NLP?) + kulcszavazó modell|
|4  |user prompt                           |
|5  |LLM                                   |
|6  |user prompt                           |
