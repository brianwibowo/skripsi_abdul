# Panduan Deployment ke VPS (DigitalOcean/AWS/Google Cloud/Biznet)

Berikut langkah mudah deploy aplikasi klasifikasi sel darah ke VPS.

## Prasyarat
1.  Punya akun VPS (Ubuntu 20.04/22.04 recommended).
2.  Sudah install `docker` di laptop & di VPS.

---

## Langkah 0: Install Docker di VPS (KONEKSI SSH DULU)
Masuk ke VPS kamu via SSH dari terminal laptop:
```bash
ssh root@123.45.67.89  # Ganti dengan IP VPS kamu
```

Setelah masuk, jalankan perintah ini (satu per satu):
```bash
# 1. Update sistem
apt-get update

# 2. Download Skript Install Docker Otomatis
curl -fsSL https://get.docker.com -o get-docker.sh

# 3. Jalankan Installasi
sh get-docker.sh
```
Tunggu sampai selesai. Cek dengan `docker --version`. Jika muncul versi, berarti sukses.

### ⚠️ Jika Error (AlmaLinux / CentOS / RockyLinux)
Jika muncul `Unsupported distribution 'almalinux'`, gunakan cara manual ini:

```bash
# 1. Update & Install Yum Utils
sudo dnf check-update
sudo dnf install -y yum-utils

# 2. Tambahkan Repo Docker (Pakai versi CentOS, kompatibel)
sudo yum-config-manager --add-repo https://download.docker.com/linux/centos/docker-ce.repo

# 3. Install Docker
sudo dnf install -y docker-ce docker-ce-cli containerd.io

# 4. Jalankan Docker
sudo systemctl start docker
sudo systemctl enable docker

# 5. Cek Versi
docker --version
```

## Langkah 1: Siapkan File di Laptop
Pastikan folder `web_uji` berisi:
*   `app.py`
*   `requirements.txt`
*   `Dockerfile`
*   `mobilevit_skripsi.onnx`
*   Folder `templates/`

## Langkah 2: Upload File ke VPS
Cara paling mudah pakai `scp` (Secure Copy) dari terminal laptop.
Ganti `root` dengan username VPS kamu, dan `123.45.67.89` dengan IP Address VPS.

```bash
# Upload satu folder 'web_uji' ke VPS (Path tujuan: /root/my_skripsi)
scp -r /Users/mymac/Documents/Codes/skripsi/web_uji root@123.45.67.89:/root/my_skripsi
```

*(Masukkan password VPS saat diminta)*

## Langkah 3: Eksekusi di VPS
Login ke VPS via SSH:
```bash
ssh root@123.45.67.89
```

Masuk ke folder yang baru diupload:
```bash
cd /root/my_skripsi
```

Build Docker Image:
```bash
docker build -t mobilevit-app .
```
*(Proses ini agak lama karena download Python & Library. Tunggu saja)*

Jalankan Aplikasi:
```bash
docker run -d -p 80:5000 --name skripsi-web mobilevit-app
```
*   `-d`: Detached (Jalan di background)
*   `-p 80:5000`: Port 80 (Web standar) diarahkan ke Port 5000 (Aplikasi kita).

## Langkah 4: Cek Website
Buka browser dan ketik IP VPS kamu: `http://123.45.67.89`

Selesai! Aplikasi sudah online. 🌐

---
**Troubleshooting:**
*   Kalau error, cek log: `docker logs skripsi-web`
*   Stop aplikasi: `docker stop skripsi-web`
*   Hapus aplikasi: `docker rm skripsi-web`
