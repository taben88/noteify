Felelősségkizáró nyilatkozat
============================

Ez a szoftver kizárólag oktatási és tanulmányi célból készült egyetemi projektmunka keretében. A program *as-is* alapon kerül rendelkezésre bocsátásra, bármilyen kifejezett vagy hallgatólagos garancia nélkül. A szerző(k) nem vállalnak felelősséget a szoftver használatából vagy hibás működéséből eredő esetleges közvetlen vagy közvetett károkért, adatvesztésért. Kereskedelmi célú felhasználásra nem alkalmas.

Noteify
=======

Egy egyszerű MI pipeline-on alapuló leiratozó, kulcsszavazó, összefoglaló applikáció. A program hangfájlt vesz át, amit faster-whisper könyvtár segítségével leiratoz, majd a szövegből LLM segítségével kulcsszavakat, illetve kulcsszavak alapján összefoglalót készít. Az egyes lépések között a program felhasználói módosításra lehetőséget biztosít.

Készítők
--------
- Mészáros Márton Bence (KUS0K8):
    - összefoglaló modul és vonatkozó dokumentáció
    - konfigurációs modul
    - \_\_main\_\_.py
- Tamás Bence (BT39LS):
    - leiratozó modul és vonatkozó dokumentáció
    - kulcsszavazó modul és vonatkozó dokumentáció
    - \_\_main\_\_.py és vonatkozó dokumentáció
    - GUI és vonatkozó dokumentáció
    - konfigurációs modul
    - parancssori argumentum feldolgozó

Futtatási feltételek
--------------------

- tkinter könyvtár a GUI-hoz (bizonyos Linux disztribúciókon hiányzik a Python stdlib-ből)
- ollama helyi LLM-futtató környezet telepítve van, és fut a gépen
- 8GB tárhely a leiratozó (whisper-large-v3-turbo) és nagy nyelvi modelleknek (llama:3.2:3b és gemma3:4b)
- legalább 8GB RAM CPU-n történő az elfogadható futtatáshoz, vagy minimum 4GB VRAM dedikált GPU esetén
- requirements.txt-ben található könyvtárak és dependenciáik telepítése

Megkötések
----------

Az applikációnak átadott hanganyaokra a következő megkötések vonatkoznak:  
- tiszta, háttérzajoktól mentes  
- a hanganyag magyar nyelvű  
- 10-15 perces (kb. 3000 szó)  
- egy beszélő hallható rajta  
- a támogatott formátumok megegyeznek a faster-whisper által támogatott formátumokkal

Futtatás
--------
```
python -m noteify <leiratozni-kivant-hangfajl-eleresi-utja> [-o <kimeneti-json-eleresi-utja>]
```

Az összefoglaló modul önmagában is futtatható.

```
python -m noteify.summer leirat.txt -k "kulcsszó1, kulcsszó2" [-m modellnév]
```
