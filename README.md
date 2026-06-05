# habit-tracker

Minimal CLI habit tracker yang menyimpan data secara lokal di SQLite.

> By IDYOGI

![Demo habit tracker](docs/assets/habit-demo.gif)

_Catatan: GIF di atas dibuat dari output CLI nyata pada database SQLite sementara._

## Fitur

- Tambah habit baru
- Lihat daftar habit aktif
- Lihat semua habit termasuk yang diarsipkan
- Check-in harian
- Archive/remove habit tanpa menghapus history
- Rename habit
- Lihat history per habit
- Lihat statistik sederhana
- Export ke Markdown atau CSV
- Data tersimpan lokal di SQLite

## Contoh penggunaan

```bash
habit add "read 10 pages"
habit list
habit list --all
habit done "read 10 pages"
habit stats
habit history "read 10 pages"
habit rename "read 10 pages" "read 20 pages"
habit remove "read 20 pages"
habit export --format markdown
habit export --format csv --output habits.csv
```

## Contoh output yang ringkas

### `habit stats`

```text
Habit Stats
Summary: active=2 total=3 recent=3 rate=5.0%

                    Streaks                     
┏━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━┓
┃ Habit         ┃ Streak ┃ Checks ┃ Last       ┃
┡━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━┩
│ read 10 pages │      2 │      2 │ 2026-06-02 │
│ drink water   │      1 │      1 │ 2026-06-01 │
└───────────────┴────────┴────────┴────────────┘
```

### `habit history "read 10 pages"`

```text
Habit History
Habit: read 10 pages
Summary: status=active streak=2 checks=2 last=2026-06-02

    Check-ins     
┏━━━┳━━━━━━━━━━━━┓
┃ # ┃ Date       ┃
┡━━━╇━━━━━━━━━━━━┩
│ 1 │ 2026-06-01 │
│ 2 │ 2026-06-02 │
└───┴────────────┘
```

### `habit list --all`

```text
Habits
┏━━━┳━━━━━━━━━━━━━━━┳━━━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━┓
┃ # ┃ Name          ┃ Status ┃ Created              ┃
┡━━━╇━━━━━━━━━━━━━━━╇━━━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━┩
│ 1 │ read 10 pages │ active │ 2026-06-05T21:05:24Z │
│ 2 │ drink water   │ active │ 2026-06-05T21:05:24Z │
└───┴───────────────┴────────┴──────────────────────┘
```

## Instalasi

### Dari source

```bash
git clone https://github.com/IDYOGI/habit-tracker.git
cd habit-tracker
python3 -m pip install -e ".[dev]"
```

### Prasyarat

- Python 3.11+

## Cara pakai

### Tambah habit

```bash
habit add "drink water"
```

Output:

```text
✓ Habit added: drink water
```

### Lihat habit aktif

```bash
habit list
```

### Lihat semua habit

```bash
habit list --all
```

### Tandai habit selesai hari ini

```bash
habit done "drink water"
```

### Rename habit

```bash
habit rename "drink water" "drink 8 glasses of water"
```

### Archive/remove habit tanpa menghapus history

```bash
habit remove "drink 8 glasses of water"
```

### Lihat history habit

```bash
habit history "drink water"
```

### Lihat statistik

```bash
habit stats
```

### Export data

Export ke Markdown:

```bash
habit export --format markdown
```

Export ke CSV:

```bash
habit export --format csv --output habits.csv
```

## Penyimpanan data

Secara default, database disimpan di:

```text
~/.habit-tracker/habit_tracker.db
```

Kalau ingin override untuk testing atau environment tertentu, gunakan:

```bash
export HABIT_TRACKER_DB_PATH=/path/to/custom.db
```

## Struktur proyek

```text
habit-tracker/
├─ pyproject.toml
├─ README.md
├─ LICENSE
├─ src/
│  └─ habit_tracker/
│     ├─ __main__.py
│     ├─ cli.py
│     ├─ core.py
│     ├─ db.py
│     ├─ config.py
│     └─ utils/
└─ tests/
```

## Roadmap

- [x] Add habit
- [x] List habit
- [x] Daily check-in
- [x] Export to Markdown/CSV
- [x] Archive/remove habit
- [x] Rename habit
- [x] History per habit
- [ ] Better streak calculations
- [x] GitHub Actions CI

## Testing

Jalankan test:

```bash
pytest -q
```

## Linting

```bash
ruff check .
```

## Kontribusi

Pull request dan issue sangat welcome.

Kalau ingin berkontribusi:

1. Fork repo ini
2. Buat branch baru
3. Tambahkan perubahan
4. Jalankan test
5. Kirim PR

## Author

IDYOGI

## License

MIT
