STATE_IDLE     = "IDLE"
STATE_AKTIF    = "AKTIF"
STATE_ADA_ITEM = "ADA_ITEM"
STATE_SELESAI  = "SELESAI"
STATE_TUTUP    = "TUTUP"

BATAS_BAYAR_MIN = 1
BATAS_BAYAR_MAX = 1_000_000


class KasirToko:
    def __init__(self):
        self.state    = STATE_IDLE
        self.keranjang = []   
        self.total    = 0


# AKSI STATE

    def buka_kasir(self):
        if self.state != STATE_IDLE:
            return self.state, "ERROR: Kasir sudah terbuka."
        self.state     = STATE_AKTIF
        self.keranjang = []
        self.total     = 0
        return self.state, "Kasir dibuka."

    def tambah_item(self, nama, harga, qty=1):
        if self.state not in (STATE_AKTIF, STATE_ADA_ITEM):
            return self.state, "ERROR: Kasir tidak aktif."
        if harga <= 0 or qty <= 0:
            return self.state, "ERROR: Harga dan qty harus positif."
        self.keranjang.append((nama, harga, qty))
        self.total  += harga * qty
        self.state   = STATE_ADA_ITEM
        return self.state, f"Item '{nama}' ditambahkan. Total: Rp{self.total:,}"

    def hapus_semua(self):
        if self.state != STATE_ADA_ITEM:
            return self.state, "ERROR: Keranjang sudah kosong."
        self.keranjang = []
        self.total     = 0
        self.state     = STATE_AKTIF
        return self.state, "Keranjang dikosongkan."

    def bayar(self, jumlah_bayar):
        """
        Fungsi utama BVA.
        Batas: 1 <= jumlah_bayar <= 1_000_000
        """
        if self.state != STATE_ADA_ITEM:
            return self.state, "ERROR: Tidak ada item untuk dibayar."

        if jumlah_bayar < BATAS_BAYAR_MIN:
            return self.state, "ERROR: Jumlah bayar tidak valid (terlalu kecil)."

        if jumlah_bayar > BATAS_BAYAR_MAX:
            return self.state, "ERROR: Jumlah bayar tidak valid (terlalu besar)."

        if jumlah_bayar < self.total:
            kurang = self.total - jumlah_bayar
            return self.state, f"KURANG: Uang kurang Rp{kurang:,}."

        kembalian  = jumlah_bayar - self.total
        self.state = STATE_SELESAI
        if kembalian == 0:
            return self.state, f"PAS: Transaksi selesai. Kembalian Rp0."
        else:
            return self.state, f"KEMBALIAN: Transaksi selesai. Kembalian Rp{kembalian:,}."

    def transaksi_baru(self):
        if self.state != STATE_SELESAI:
            return self.state, "ERROR: Transaksi belum selesai."
        self.keranjang = []
        self.total     = 0
        self.state     = STATE_AKTIF
        return self.state, "Siap transaksi baru."

    def tutup_kasir(self):
        if self.state == STATE_IDLE:
            return self.state, "ERROR: Kasir sudah tertutup."
        if self.state == STATE_ADA_ITEM:
            return self.state, "ERROR: Selesaikan transaksi dulu sebelum tutup."
        self.state = STATE_TUTUP
        return self.state, "Kasir ditutup."



# JALANKAN INTERAKTIF

if __name__ == "__main__":
    kasir = KasirToko()
    print("=" * 50)
    print("  KASIR TOKO SEDERHANA - NIM 178")
    print("=" * 50)

    kasir.buka_kasir()
    kasir.tambah_item("Beras 5kg", 65000)
    kasir.tambah_item("Minyak Goreng", 18000, 2)

    print(f"Total belanja: Rp{kasir.total:,}")
    state, msg = kasir.bayar(100000)
    print(f"Bayar Rp100.000 → {msg}")
