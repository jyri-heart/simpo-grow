# Arkkitehtuuri

## Kokonaiskuva

```mermaid
flowchart LR
    subgraph Paikka["Tuotantopaikka (datakeskuksen vieressä)"]
        DC[Datakeskus] -- hukkalämpö --> KY
        KY["Kasvatusyksiköt<br/>anturit, valot, pumput, ilmastointi"]
        RB["Robotit<br/>hoito, sadonkorjuu"]
        KT["Keittiö<br/>ruoanvalmistus"]
        JK["Jätteenkäsittely<br/>kompostointi ravinteiksi"]
        KY --> RB --> KT
        KT -- biojäte --> JK -- ravinteet --> KY
    end

    MQ{{MQTT-välittäjä}}
    KY <--> MQ
    RB <--> MQ

    subgraph Palvelut["Taustapalvelut (Python)"]
        OH[Ohjaus]
        TI[Tilaukset]
        LO[Tilikirja ja lompakot]
        DB[(PostgreSQL + TimescaleDB)]
        OH --- DB
        TI --- DB
        LO --- DB
    end
    MQ <--> OH

    AS["Asukkaan sovellus"] --> TI
    AS --> LO
    HN[Hallintanäkymä] --> OH
    TI --> KT
    KT --> KR["Kuljetusrobotit"] --> Koti[Asukkaan koti]
```

## Osat

- **Kasvatusyksikkö.** ESP32-mikrokontrolleri (MicroPython) lukee anturit ja ohjaa valoja,
  pumppuja, lämpöventtiiliä ja puhaltimia. Se lähettää mittaukset ja vastaanottaa komennot
  MQTT:llä. Yhteyden katketessa yksikkö jatkaa viimeisimmällä turvallisella asetuksella.
- **Ohjaus** (`services/controller`). Päättää mittausten ja kasvatusreseptin perusteella,
  missä tilassa toimilaitteiden pitää olla. Logiikka on puhdasta Pythonia ilman I/O:ta,
  joten sama koodi ajetaan simulaattoria ja oikeita laitteita vasten.
- **Simulaattori** (`sim`). Virtuaalinen kasvatusyksikkö, jolla ohjausta kehitetään ja
  testataan ilman rautaa.
- **Tilikirja** (`services/ledger`). Asukkaiden virtuaaliraha kahdenkertaisena kirjanpitona
  tietokannassa. Ei lohkoketjua.
- **Tilaukset** (`services/orders`). Ruokalista varaston mukaan, tilaus, maksu tilikirjasta,
  valmistus ja toimitus.
- **Robotit** (`robotics`). ROS 2 (Python). Hoito- ja sadonkorjuurobotit tuotantotilassa,
  kuljetusrobotit kotiinkuljetukseen.
- **Sovellukset** (`apps`). Asukkaan lompakko- ja tilaussovellus sekä operaattorin
  hallintanäkymä. Selaimessa toimivia web-sovelluksia (TypeScript).
- **Laitteisto** (`hardware`). 3D-mallit kirjoitetaan koodina CadQuerylla.

## Viestit

MQTT-aiheet ovat muotoa `simpo/<paikka>/<yksikkö>/<laji>`:

| Aihe | Suunta | Sisältö |
|---|---|---|
| `…/telemetry` | yksikkö → ohjaus | `Telemetry`: mittaukset ja toimilaitteiden nykytila |
| `…/command` | ohjaus → yksikkö | `Command`: toimilaitteiden haluttu tila |

Viestit ovat JSON-muodossa ja määritelty tiedostossa `core/src/simpo_core/models.py`.

## Etenemissuunnitelma

1. **Repon runko ja arkkitehtuuri.** Tehty.
2. **Simuloitu kasvatusyksikkö.** Aloitettu: lämpö- ja vesimalli sekä ohjaus toimivat.
   Seuraavaksi MQTT-yhteys, mittausten tallennus ja hallintanäkymä.
3. **Lompakko ja tilaus.** Tilikirja, saldon kertyminen, tilaus sovelluksella.
4. **Ensimmäinen fyysinen prototyyppi.** Yksi kasvatushylly ESP32:lla.
5. **Robotit, jätteiden kierrätys, hukkalämmön kytkentä ja ruoanvalmistus.**

## Avoimet kysymykset

- Mitä kasveja ja mitä ruokia ensimmäisessä vaiheessa tuotetaan?
- Kasvatusmenetelmä: vesiviljely (NFT, DWC), aeroponia vai jokin muu?
- Millä perusteella asukkaille kertyy virtuaalirahaa, ja mitä sääntelyä siihen liittyy?
- Elintarviketurvallisuuden vaatimukset automaattiselle ruoanvalmistukselle.
- Kuljetusrobottien luvat yleisillä kulkuväylillä.
