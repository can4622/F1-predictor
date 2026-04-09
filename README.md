# F1 Tahmin (PyQt6 + ML)

Bu proje, örnek Formula 1 verisi üzerinden:
- Yarış sonucu tahmini
- Pit stop süresi tahmini
- Sürücü performans analizi
- Genel analiz ve görselleştirme

özelliklerini **PyQt6 modern koyu tema** GUI ile sunar.

## Kurulum

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## Çalıştırma

```bash
python main.py
```

## Veri

Örnek veri: `data/f1_data.csv` (200+ satır)

## Proje yapısı

```
f1-tahmin/
├── data/
│   └── f1_data.csv
├── src/
│   ├── data_loader.py
│   ├── preprocessor.py
│   ├── models/
│   │   ├── race_model.py
│   │   ├── pitstop_model.py
│   │   └── driver_model.py
│   └── visualizer.py
├── gui/
│   ├── main_window.py
│   ├── race_tab.py
│   ├── pitstop_tab.py
│   ├── driver_tab.py
│   └── analysis_tab.py
├── outputs/
└── main.py
```

