# PENGUJIAN KASIR TOKO - NIM 178
# Metode: Boundary Value Analysis (BVA) + State Transition Testing (STT)
# File  : test_kasir.py

from toko_kasir import KasirToko, STATE_IDLE, STATE_AKTIF, STATE_ADA_ITEM, STATE_SELESAI, STATE_TUTUP


# HELPER

def separator(char="=", n=70):
    print(char * n)

def print_row(cols, widths):
    row = ""
    for col, w in zip(cols, widths):
        row += str(col).ljust(w)
    print(row)

def check(actual, expected_state, expected_keyword):
    state_ok   = (actual[0] == expected_state)
    msg_ok     = (expected_keyword.lower() in actual[1].lower())
    return state_ok and msg_ok


# BOUNDARY VALUE ANALYSIS (BVA)

TOTAL_BELANJA = 101_000  
def setup_kasir_dengan_item():
    """Buat kasir baru + tambah item siap bayar."""
    k = KasirToko()
    k.buka_kasir()
    k.tambah_item("Beras 5kg", 65_000)
    k.tambah_item("Minyak Goreng", 18_000, 2)
    return k

def run_bva():
    separator()
    print("  BOUNDARY VALUE ANALYSIS (BVA) - Kasir Toko")
    print(f"  Total Belanja: Rp{TOTAL_BELANJA:,}  |  NIM: 178")
    separator()

    widths = [5, 14, 14, 14, 22, 9]
    print_row(["No", "Input (Rp)", "Expected", "Actual", "Deskripsi", "Status"], widths)
    separator("-")

    test_cases = [
        (1,  0,           STATE_ADA_ITEM, "ERROR",      "Di bawah batas minimum (0)"),
        (2,  1,           STATE_ADA_ITEM, "KURANG",     "Tepat batas minimum valid (1)"),
        (3,  2,           STATE_ADA_ITEM, "KURANG",     "Satu di atas batas minimum"),
        (4,  100_999,     STATE_ADA_ITEM, "KURANG",     "Satu di bawah total (kurang Rp1)"),
        (5,  101_000,     STATE_SELESAI,  "PAS",        "Tepat sama dengan total"),
        (6,  101_001,     STATE_SELESAI,  "KEMBALIAN",  "Satu di atas total (kembalian Rp1)"),
        (7,  999_999,     STATE_SELESAI,  "KEMBALIAN",  "Satu di bawah batas maksimum"),
        (8,  1_000_000,   STATE_SELESAI,  "KEMBALIAN",  "Tepat batas maksimum valid"),
        (9,  1_000_001,   STATE_ADA_ITEM, "ERROR",      "Di atas batas maksimum"),
    ]

    passed = 0
    failed = 0

    for no, bayar, exp_state, exp_kw, desc in test_cases:
        kasir  = setup_kasir_dengan_item() 
        result = kasir.bayar(bayar)
        ok     = check(result, exp_state, exp_kw)

        actual_kw = exp_kw if ok else result[1].split(":")[0]
        status    = "PASS ✓" if ok else "FAIL ✗"
        if ok: passed += 1
        else:  failed += 1

        print_row([no, f"Rp{bayar:,}", exp_kw, actual_kw, desc, status], widths)

    separator("-")
    print(f"\n  Total : {passed + failed}  |  PASS : {passed}  |  FAIL : {failed}  |  Rate : {passed/(passed+failed)*100:.1f}%")
    separator()
    return passed, failed


# STATE TRANSITION TESTING (STT)

def run_stt():
    separator()
    print("  STATE TRANSITION TESTING (STT) - Kasir Toko")
    print("  NIM: 178")
    separator()

    widths = [7, 24, 14, 12, 12, 9]
    print_row(["TC-ID", "Skenario", "State Awal", "Expected", "Actual", "Status"], widths)
    separator("-")

    kasir = KasirToko() 

    test_cases = [
        ("TC-01", "Buka kasir dari IDLE",
         lambda k: k.buka_kasir(),
         STATE_AKTIF, "dibuka"),

        ("TC-02", "Tambah item ke keranjang",
         lambda k: k.tambah_item("Beras 5kg", 65_000),
         STATE_ADA_ITEM, "ditambahkan"),

        ("TC-03", "Tambah item kedua",
         lambda k: k.tambah_item("Minyak Goreng", 18_000, 2),
         STATE_ADA_ITEM, "ditambahkan"),

        ("TC-04", "Bayar tepat total (PAS)",
         lambda k: k.bayar(101_000),
         STATE_SELESAI, "PAS"),

        ("TC-05", "Transaksi baru setelah selesai",
         lambda k: k.transaksi_baru(),
         STATE_AKTIF, "transaksi baru"),

        ("TC-06", "Tambah item lalu batalkan (hapus semua)",
         lambda k: (k.tambah_item("Snack", 5_000), k.hapus_semua())[1],
         STATE_AKTIF, "dikosongkan"),

        ("TC-07", "Tutup kasir dari AKTIF",
         lambda k: k.tutup_kasir(),
         STATE_TUTUP, "ditutup"),

        ("TC-08", "Buka kasir saat sudah TUTUP (reset manual)",
         lambda k: (setattr(k, 'state', 'IDLE') or k.buka_kasir()),
         STATE_AKTIF, "dibuka"),

        ("TC-09", "Tutup kasir saat ada item (harus ERROR)",
         lambda k: (k.tambah_item("Gula", 12_000), k.tutup_kasir())[1],
         STATE_ADA_ITEM, "ERROR"),

        ("TC-10", "Bayar saat keranjang kosong (harus ERROR)",
         lambda k: (k.hapus_semua(), k.bayar(50_000))[1],
         STATE_AKTIF, "ERROR"),
    ]

    passed = 0
    failed = 0
    prev_state = kasir.state

    for tc_id, skenario, aksi, exp_state, exp_kw in test_cases:
        state_awal = kasir.state
        result     = aksi(kasir)

        if isinstance(result, tuple):
            actual_state, msg = result
        else:
            actual_state = kasir.state
            msg = str(result)

        ok     = (actual_state == exp_state) and (exp_kw.lower() in msg.lower())
        status = "PASS ✓" if ok else "FAIL ✗"
        if ok: passed += 1
        else:  failed += 1

        print_row([tc_id, skenario, state_awal, exp_state, actual_state, status], widths)
        if not ok:
            print(f"       → MSG: {msg}")

    separator("-")
    print(f"\n  Total : {passed + failed}  |  PASS : {passed}  |  FAIL : {failed}  |  Rate : {passed/(passed+failed)*100:.1f}%")
    separator()
    return passed, failed


# MAIN

if __name__ == "__main__":
    p1, f1 = run_bva()
    print()
    p2, f2 = run_stt()
    print()
    separator()
    total_p = p1 + p2
    total_f = f1 + f2
    total   = total_p + total_f
    print(f"  REKAP KESELURUHAN")
    print(f"  BVA  : {p1}/{p1+f1} PASS")
    print(f"  STT  : {p2}/{p2+f2} PASS")
    print(f"  TOTAL: {total_p}/{total} PASS  ({total_p/total*100:.1f}%)")
    separator()
