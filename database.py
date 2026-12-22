"""Database SQLite, akun pengguna, dan penyimpanan data Anak Kos Hemat."""

from __future__ import annotations
import contextlib
import hashlib
import hmac
import json
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any

from perhitungan import (
    Transaksi,
)

DEFAULT_DATA_PATH = Path(__file__).resolve().parent / "data" / "pengeluaran.json"


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "anak_kos_hemat.db"


PBKDF2_ITERATIONS = 200_000


def pengaturan_default() -> dict[str, Any]:
    """Mengembalikan kamus pengaturan awal untuk setiap akun."""
    return {
        "tanggal_pengingat": 1,
        "bulan_terakhir_dicek": None,
        "batas_pengeluaran": 1_500_000,
        "jumlah_penghuni": 4,
    }


def _buka_koneksi(db_path: Path | str = DEFAULT_DB_PATH) -> sqlite3.Connection:
    """Membuka koneksi SQLite dengan dukungan foreign key."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def inisialisasi_database(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    """Membuat tabel pengguna, pengaturan akun, dan transaksi bila belum tersedia."""
    with contextlib.closing(_buka_koneksi(db_path)) as conn:
        with conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    nama_lengkap TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS pengaturan_user (
                    user_id INTEGER PRIMARY KEY,
                    tanggal_pengingat INTEGER NOT NULL DEFAULT 1,
                    bulan_terakhir_dicek TEXT,
                    batas_pengeluaran REAL NOT NULL DEFAULT 1500000,
                    jumlah_penghuni INTEGER NOT NULL DEFAULT 4,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS transaksi (
                    user_id INTEGER NOT NULL,
                    id TEXT NOT NULL,
                    tipe TEXT NOT NULL,
                    nama TEXT NOT NULL,
                    tanggal TEXT NOT NULL,
                    nominal REAL NOT NULL,
                    kategori TEXT NOT NULL,
                    frekuensi TEXT,
                    aktif INTEGER NOT NULL DEFAULT 1,
                    PRIMARY KEY (user_id, id),
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_transaksi_user_tanggal
                    ON transaksi (user_id, tanggal);
                """
            )


def validasi_username(username: Any) -> tuple[bool, str]:
    """Memvalidasi username (3-30 karakter huruf, angka, titik, garis bawah, atau strip)."""
    if not isinstance(username, str):
        return False, "Username harus berupa teks."
    bersih = username.strip()
    if not re.fullmatch(r"[A-Za-z0-9._-]{3,30}", bersih):
        return (
            False,
            "Username harus 3–30 karakter dan hanya boleh berisi huruf, angka, titik (.), garis bawah (_), atau strip (-).",
        )
    return True, "Username valid."


def validasi_password(password: Any) -> tuple[bool, str]:
    """Memvalidasi kata sandi agar minimal 6 karakter dan tidak kosong."""
    if not isinstance(password, str) or not password.strip():
        return False, "Kata sandi tidak boleh kosong."
    if len(password) < 6:
        return False, "Kata sandi minimal terdiri dari 6 karakter."
    return True, "Kata sandi valid."


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Menghasilkan hash PBKDF2-HMAC-SHA256 beserta salt acak."""
    salt_bytes = salt if salt is not None else os.urandom(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        PBKDF2_ITERATIONS,
    )
    return f"{salt_bytes.hex()}${digest.hex()}"


def verifikasi_password(password: str, stored_hash: str) -> bool:
    """Memeriksa kecocokan kata sandi dengan hash tersimpan secara aman."""
    if not isinstance(password, str) or not isinstance(stored_hash, str):
        return False
    bagian = stored_hash.split("$", 1)
    if len(bagian) != 2:
        return False
    try:
        salt_bytes = bytes.fromhex(bagian[0])
        expected_digest = bytes.fromhex(bagian[1])
    except ValueError:
        return False

    actual_digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt_bytes,
        PBKDF2_ITERATIONS,
    )
    return hmac.compare_digest(actual_digest, expected_digest)


def daftar_akun(
    username: str,
    nama_lengkap: str,
    password: str,
    konfirmasi_password: str,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> tuple[bool, str, dict[str, Any] | None]:
    """Mendaftarkan akun pengguna baru dan menginisialisasi pengaturan bawaannya."""
    ok_user, pesan_user = validasi_username(username)
    if not ok_user:
        return False, pesan_user, None

    if not isinstance(nama_lengkap, str) or not nama_lengkap.strip():
        return False, "Nama lengkap tidak boleh kosong.", None

    ok_pass, pesan_pass = validasi_password(password)
    if not ok_pass:
        return False, pesan_pass, None

    if password != konfirmasi_password:
        return False, "Konfirmasi kata sandi tidak cocok.", None

    username_norm = username.strip().lower()
    nama_bersih = nama_lengkap.strip()
    sandi_hash = hash_password(password)
    waktu_dibuat = datetime.now().isoformat(timespec="seconds")

    inisialisasi_database(db_path)
    try:
        with contextlib.closing(_buka_koneksi(db_path)) as conn:
            with conn:
                cursor = conn.execute(
                    """
                    INSERT INTO users (username, nama_lengkap, password_hash, created_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (username_norm, nama_bersih, sandi_hash, waktu_dibuat),
                )
                user_id = int(cursor.lastrowid)
                bawaan = pengaturan_default()
                conn.execute(
                    """
                    INSERT INTO pengaturan_user (
                        user_id, tanggal_pengingat, bulan_terakhir_dicek,
                        batas_pengeluaran, jumlah_penghuni
                    ) VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        user_id,
                        bawaan["tanggal_pengingat"],
                        bawaan["bulan_terakhir_dicek"],
                        bawaan["batas_pengeluaran"],
                        bawaan["jumlah_penghuni"],
                    ),
                )
    except sqlite3.IntegrityError:
        return False, f"Username '{username_norm}' sudah terdaftar. Gunakan username lain.", None

    user_info = {
        "id": user_id,
        "username": username_norm,
        "nama_lengkap": nama_bersih,
    }
    return True, f"Akun '{username_norm}' berhasil dibuat.", user_info


def login_akun(
    username: str,
    password: str,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> tuple[bool, str, dict[str, Any] | None]:
    """Memverifikasi kredensial login dan mengembalikan data pengguna jika valid."""
    if not isinstance(username, str) or not username.strip():
        return False, "Username wajib diisi.", None
    if not isinstance(password, str) or not password:
        return False, "Kata sandi wajib diisi.", None

    username_norm = username.strip().lower()
    inisialisasi_database(db_path)

    with contextlib.closing(_buka_koneksi(db_path)) as conn:
        baris = conn.execute(
            "SELECT id, username, nama_lengkap, password_hash FROM users WHERE username = ?",
            (username_norm,),
        ).fetchone()

    if baris is None or not verifikasi_password(password, baris["password_hash"]):
        return False, "Username atau kata sandi salah.", None

    user_info = {
        "id": int(baris["id"]),
        "username": str(baris["username"]),
        "nama_lengkap": str(baris["nama_lengkap"]),
    }
    return True, f"Selamat datang, {user_info['nama_lengkap']}!", user_info


def muat_data_pengguna(
    user_id: int,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Memuat seluruh catatan transaksi dan pengaturan milik satu user_id tertentu."""
    inisialisasi_database(db_path)
    pengaturan = pengaturan_default()
    daftar: list[Transaksi] = []

    with contextlib.closing(_buka_koneksi(db_path)) as conn:
        baris_pengaturan = conn.execute(
            """
            SELECT tanggal_pengingat, bulan_terakhir_dicek, batas_pengeluaran, jumlah_penghuni
            FROM pengaturan_user
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()
        if baris_pengaturan is not None:
            pengaturan = {
                "tanggal_pengingat": int(baris_pengaturan["tanggal_pengingat"]),
                "bulan_terakhir_dicek": baris_pengaturan["bulan_terakhir_dicek"],
                "batas_pengeluaran": float(baris_pengaturan["batas_pengeluaran"]),
                "jumlah_penghuni": int(baris_pengaturan["jumlah_penghuni"]),
            }

        baris_transaksi = conn.execute(
            """
            SELECT id, tipe, nama, tanggal, nominal, kategori, frekuensi, aktif
            FROM transaksi
            WHERE user_id = ?
            ORDER BY tanggal ASC, rowid ASC
            """,
            (user_id,),
        ).fetchall()

    for row in baris_transaksi:
        try:
            daftar.append(
                Transaksi.from_dict(
                    {
                        "id_transaksi": row["id"],
                        "tipe": row["tipe"],
                        "nama": row["nama"],
                        "tanggal": row["tanggal"],
                        "nominal": row["nominal"],
                        "kategori": row["kategori"],
                        "frekuensi": row["frekuensi"] or "Bulanan",
                        "aktif": bool(row["aktif"]),
                    }
                )
            )
        except (KeyError, ValueError, TypeError):
            continue

    return {"transaksi": daftar, "pengaturan": pengaturan}


def simpan_data_pengguna(
    user_id: int,
    daftar_pengeluaran: list[Transaksi],
    pengaturan: dict[str, Any] | None = None,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> bool:
    """Menyimpan daftar transaksi dan pengaturan akun ke database SQLite secara terisolasi."""
    inisialisasi_database(db_path)
    nilai_pengaturan = {**pengaturan_default(), **(pengaturan or {})}

    with contextlib.closing(_buka_koneksi(db_path)) as conn:
        with conn:
            conn.execute(
                """
                INSERT INTO pengaturan_user (
                    user_id, tanggal_pengingat, bulan_terakhir_dicek,
                    batas_pengeluaran, jumlah_penghuni
                ) VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    tanggal_pengingat = excluded.tanggal_pengingat,
                    bulan_terakhir_dicek = excluded.bulan_terakhir_dicek,
                    batas_pengeluaran = excluded.batas_pengeluaran,
                    jumlah_penghuni = excluded.jumlah_penghuni
                """,
                (
                    user_id,
                    int(nilai_pengaturan["tanggal_pengingat"]),
                    nilai_pengaturan.get("bulan_terakhir_dicek"),
                    float(nilai_pengaturan["batas_pengeluaran"]),
                    int(nilai_pengaturan["jumlah_penghuni"]),
                ),
            )
            conn.execute("DELETE FROM transaksi WHERE user_id = ?", (user_id,))
            baris_insert = []
            for item in daftar_pengeluaran:
                data = item.to_dict()
                baris_insert.append(
                    (
                        user_id,
                        data["id_transaksi"],
                        data["tipe"],
                        data["nama"],
                        data["tanggal"],
                        float(data["nominal"]),
                        data["kategori"],
                        data.get("frekuensi"),
                        1 if data.get("aktif", True) else 0,
                    )
                )
            if baris_insert:
                conn.executemany(
                    """
                    INSERT INTO transaksi (
                        user_id, id, tipe, nama, tanggal, nominal, kategori, frekuensi, aktif
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    baris_insert,
                )
    return True


def muat_data(path_file: Path | str = DEFAULT_DATA_PATH) -> dict[str, Any]:
    """Memuat daftar transaksi dan pengaturan dari berkas JSON."""
    path = Path(path_file)
    default_state: dict[str, Any] = {
        "transaksi": [],
        "pengaturan": pengaturan_default(),
    }
    if not path.exists():
        return default_state

    try:
        konten = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default_state

    daftar: list[Transaksi] = []
    for raw in konten.get("transaksi", []):
        try:
            daftar.append(Transaksi.from_dict(raw))
        except (KeyError, ValueError, TypeError):
            continue

    pengaturan_raw = konten.get("pengaturan", {})
    pengaturan = {**default_state["pengaturan"], **pengaturan_raw}
    return {"transaksi": daftar, "pengaturan": pengaturan}


def simpan_data(
    daftar_pengeluaran: list[Transaksi],
    pengaturan: dict[str, Any] | None = None,
    path_file: Path | str = DEFAULT_DATA_PATH,
) -> bool:
    """Menyimpan daftar transaksi dan pengaturan ke berkas JSON."""
    path = Path(path_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "transaksi": [item.to_dict() for item in daftar_pengeluaran],
        "pengaturan": pengaturan or {},
    }
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return True
