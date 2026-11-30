# Simpo Grow

Täysin automaattinen ruoantuotantojärjestelmä: kasvit kasvatetaan, niistä valmistetaan ruokaa
ja jätteet kierrätetään ravinteiksi. Yksiköt sijoitetaan datakeskusten yhteyteen, jolloin
kasvatus lämpiää talvella hukkalämmöllä. Paikalliset asukkaat kerryttävät virtuaalirahaa,
tilaavat sillä ruokaa puhelimella, ja robotit toimittavat tilauksen kotiin.

Pääkieli on Python. Arkkitehtuuri ja etenemissuunnitelma: [docs/arkkitehtuuri.md](docs/arkkitehtuuri.md).

## Rakenne

| Kansio | Sisältö | Tila |
|---|---|---|
| `core/` | Jaetut tietomallit ja MQTT-aiheet (`simpo_core`) | Ensimmäinen versio |
| `services/controller/` | Kasvatusyksikön ohjauslogiikka (`simpo_controller`) | Ensimmäinen versio |
| `sim/` | Simuloitu kasvatusyksikkö (`simpo_sim`) | Ensimmäinen versio |
| `services/ledger/` | Virtuaalirahan tilikirja ja lompakot | Suunnitteilla |
| `services/orders/` | Ruokatilaukset ja toimitukset | Suunnitteilla |
| `firmware/` | Mikrokontrollerien koodi (MicroPython, ESP32) | Suunnitteilla |
| `robotics/` | Robottien ROS 2 -paketit | Suunnitteilla |
| `apps/` | Asukkaan sovellus ja hallintanäkymä | Suunnitteilla |
| `hardware/` | 3D-mallit (CadQuery), piirikaaviot, osaluettelot | Suunnitteilla |
| `infra/` | Docker, käyttöönotto | Suunnitteilla |

## Kehitys

Tarvitset [uv](https://docs.astral.sh/uv/)-työkalun.

```sh
uv sync               # asentaa riippuvuudet ja työtilan paketit
uv run pytest         # testit
uv run ruff check .   # lint
uv run ruff format .  # muotoilu
uv run simpo-sim      # simuloi yhden talvivuorokauden
```

Koodi, tunnisteet ja kommentit kirjoitetaan englanniksi, dokumentaatio suomeksi.
