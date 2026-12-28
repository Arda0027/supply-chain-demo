# Supply Chain Security & CI/CD Savunma Projesi (`supply-chain-demo`)

Bu proje, Python (Flask) tabanlı bir uygulamanın tedarik zinciri zehirlenmesi (supply chain poisoning) ve bilinen güvenlik açıklarına karşı **3 aşamalı CI/CD güvenlik kapısı** ile nasıl korunacağını gösteren minimalist bir referans yapıdır.

## Amaç

Yazılım tedarik zincirine sızan değiştirilmiş paketleri, güvensiz kod kalıplarını ve bilinen zafiyetleri (CVE) üretim ortamına ulaşmadan CI/CD sürecinde otomatik olarak tespit etmek ve engellemektir.

## Proje Mimarisi

```text
supply-chain-demo/
├── .github/
│   └── workflows/
│       └── security.yml   # 3 aşamalı GitHub Actions güvenlik hattı
├── app.py                 # Minimalist ve güvenli Flask uygulaması (debug=False)
├── requirements.in        # Üst düzey bağımlılık tanımı (flask)
├── requirements.txt       # SHA-256 hash'leriyle kilitlenmiş bağımlılık dosyası
└── README.md              # Dokümantasyon ve doğrulama testleri
```

### 3 Aşamalı Güvenlik Kapıları (Security Gates)

`main` dalına yapılan her `push` ve `pull_request` işleminde GitHub Actions (`ubuntu-latest`, Python `3.11`) sırasıyla şu adımları çalıştırır:

1. **Bağımlılık Hash Doğrulaması:** `pip install --require-hashes -r requirements.txt` komutuyla yalnızca `requirements.txt` içinde SHA-256 özeti eşleşen paketlerin kurulmasına izin verilir.
2. **Statik Kod Analizi (Bandit):** `bandit -r . -ll -x ./.venv` ile kaynak kod taranır; **Orta (Medium)** ve **Yüksek (High)** riskli güvenlik bulgularında pipeline kırılır (`exit code 1`).
3. **Zafiyet ve Envanter Taraması (Trivy):** `aquasecurity/trivy-action@0.28.0` dosya sistemini tarar; `CRITICAL` ve `HIGH` seviyeli bulgularda `exit-code: '1'` ile build durdurulur.

## Kurulum Adımları

```bash
# Sanal ortam oluşturun ve etkinleştirin (isteğe bağlı)
python3 -m venv .venv
source .venv/bin/activate

# pip-tools kurulumu ve hash'li bağımlılık dosyasının üretilmesi
pip install pip-tools
pip-compile --generate-hashes requirements.in

# Hash doğrulamalı bağımlılık kurulumu
pip install --require-hashes -r requirements.txt

# Uygulamayı yerel olarak çalıştırma
python app.py
```

Uygulama başlatıldığında `http://127.0.0.1:5000/` adresinde `Guvenli CI/CD hatti aktif.` yanıtı döner.

## Canlı Doğrulama Testleri

### 1. Hash Bozulma Testi (Supply Chain Tampering)

1. `requirements.txt` dosyasındaki herhangi bir `--hash=sha256:...` değerinin son karakterini değiştirin.
2. `pip install --require-hashes -r requirements.txt` komutunu çalıştırın veya değişikliği `main` branch'ine gönderin.
3. **Beklenen sonuç:** Hash eşleşmediği için kurulum ve CI/CD **Gate 1** adımı hata vererek durur (`THESE PACKAGES DO NOT MATCH THE HASHES`).
4. Test sonrası bozduğunuz karakteri geri alın veya `pip-compile --generate-hashes requirements.in` komutunu yeniden çalıştırın.

### 2. Bandit Riskli Kod Testi (SAST)

1. `app.py` dosyasına geçici olarak riskli bir kod ekleyin (örneğin `import subprocess` ve `subprocess.call("ls", shell=True)` veya sabit bir `password = "12345"`).
2. `bandit -r . -ll -x ./.venv` komutunu çalıştırın veya değişikliği `main` branch'ine gönderin.
3. **Beklenen sonuç:** Orta/yüksek riskli bulgu tespit edilir, komut sıfırdan farklı çıkış kodu döndürür ve CI/CD **Gate 2** adımı başarısız olur.
4. Test sonrası eklediğiniz riskli kodu temizleyin.
