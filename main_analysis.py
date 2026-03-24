import json
import pandas as pd
from datetime import datetime

try:
    file = open('data_hantu.json')
    data_aktivitas = json.load(file)
    file.close()

    print("Data berhasil dimuat")
    print(f"Jumlah aktivitas: {len(data_aktivitas)}")

except FileNotFoundError:
    print("Error")
    raise SystemExit("file dihentikan")

except json.JSONDecodeError:
    print("Error")
    raise SystemExit("file dihentikan")

def flatten_aktivitas(data_aktivitas):

    rows = []

    for mahasiswa in data_aktivitas:
        nim = mahasiswa.get('nim', 'N/A')
        nama = mahasiswa.get('nama', 'N/A')
        kelas = mahasiswa.get('kelas', 'N/A')
    
    log_harian = mahasiswa.get('log_harian', [])

    for log in log_harian:
        try:
            tanggal_str = log.get('tanggal', 'N/A')
            tanggal = pd.to_datetime(tanggal_str, format='%Y-%m-%d', errors='coerce')
        except:
            tanggal = pd.NaT

        aktivitas_list = log.get('aktivitas', [])

        for aktivitas in aktivitas_list:
            try:
                jenis_aktivitas = aktivitas.get('jenis', '')
                waktu_mulai = aktivitas.get('waktu_mulai', '')
                waktu_selesai = aktivitas.get('waktu_selesai', '')

                try:
                    if pd.notna(tanggal) and waktu_mulai:
                        datetime_mulai = pd.to_datetime(f"{tanggal_str} {waktu_mulai}",
                        format='%Y-%m-%d %H:%M:%S',
                        errors='coerce')
                    else:
                        datetime_mulai = pd.NaT
                except:
                    datetime_mulai = pd.NaT
                
                try:
                    if pd.notna(tanggal) and waktu_selesai:
                        datetime_selesai = pd.to_datetime(f"{tanggal_str} {waktu_selesai}",
                        format='%Y-%m-%d %H:%M:%S',
                        errors='coerce')
                    else:
                        datetime_selesai = pd.NaT
                except:
                    datetime_selesai = pd.NaT
                
                try:
                    if pd.notna(datetime_mulai) and pd.notna(datetime_selesai):
                        durasi_menit = (datetime_selesai - datetime_mulai).total_seconds() / 60
                    else:
                        durasi_menit = 0
                except:
                    durasi_menit = 0
                
                try:
                    skor = aktivitas.get('skor', 0)
                    if skor is None:
                        skor = 0
                except:
                    skor = 0
                
                try:
                    halaman = aktivitas.get('halaman', 0)
                    if halaman is None:
                        halaman = 0
                except:
                    halaman = 0
                
                rows.append({
                    'nim': nim,
                    'nama': nama,
                    'kelas': kelas,
                    'tanggal': tanggal,
                    'waktu_mulai': waktu_mulai,
                    'waktu_selesai': waktu_selesai,
                    'datetime_mulai': datetime_mulai,\
                    'datetime_selesai': datetime_selesai,
                    'jenis_aktivitas': jenis_aktivitas,
                    'durasi_menit': durasi_menit,
                    'skor': skor,
                    'halaman': halaman
                })

            except (KeyError, TypeError) as e:
                rows.append({
                    'nim': nim,
                    'nama': nama,
                    'kelas': kelas,
                    'tanggal': tanggal,
                    'waktu_mulai': waktu_mulai,
                    'waktu_selesai': waktu_selesai,
                    'datetime_mulai': pd.NaT,
                    'datetime_selesai': pd.NaT,
                    'jenis_aktivitas': jenis_aktivitas if 'jenis_aktivitas' in locals() else '',
                    'durasi_menit': 0,
                    'skor': 0,
                    'halaman': 0
                })
    
    df = pd.DataFrame(rows)
    return df

df_aktivitas = flatten_aktivitas(data_aktivitas)

print(f"Jumlah baris df_aktivitas: {len(df_aktivitas)}")
print(f"Jumlah mahasiswa unik: {df_aktivitas['nim'].nunique()}")
print(f"Jumlah jenis aktivitas: {df_aktivitas['jenis_aktivitas'].nunique()}")
print(f"Jenis aktivitas yang ada: {list(df_aktivitas['jenis_aktivitas'].unique())}")

perilaku_list = []

for nim in df_aktivitas['nim'].unique():
    df_mhs = df_aktivitas[df_aktivitas['nim'] == nim]

    nama = df_mhs['nama'].iloc[0]
    kelas = df_mhs['kelas'].iloc[0]

    total_hari_aktif = df_mhs['tanggal'].nunique()
    total_aktivitas = len(df_mhs)

    df_video = df_mhs[df_mhs['jenis_aktivitas'] == 'tonton_video']
    total_durasi_video = df_video['durasi_menit'].sum()

    df_quiz = df_mhs[df_mhs['jenis_aktivitas'] == 'kerjakan_quiz']
    jumlah_quiz = len(df_quiz)

    df_quiz_skor = df_quiz[df_quiz['skor'] > 0]
    if len(df_quiz_skor) > 0:
        rata2_skor_quiz = df_quiz_skor['skor'].mean()
    else:
        rata2_skor_quiz = 0
    
    jumlah_jenis_aktivitas_berbeda = df_mhs['jenis_aktivitas'].nunique()
    
    perilaku_list.append({
        'nim': nim,
        'nama': nama,
        'kelas': kelas,
        'total_hari_aktif': total_hari_aktif,
        'total_aktivitas': total_aktivitas,
        'total_durasi_video': total_durasi_video,
        'jumlah_quiz': jumlah_quiz,
        'rata2_skor_quiz': rata2_skor_quiz,
        'jumlah_jenis_aktivitas_berbeda': jumlah_jenis_aktivitas_berbeda
    })

df_perilaku = pd.DataFrame(perilaku_list)

print(df_perilaku)
print(f"Jumlah mahasiswa di df_perilaku: {len(df_perilaku)}")

def label_hantu(row):

    if (row['total_aktivitas'] >= 30 and
        row['total_durasi_video'] >= 600 and
        row['jumlah_quiz'] <= 1 and
        row['jumlah_jenis_aktivitas_berbeda'] <= 2):
        return "Potensial_Hantu"
    else:
        return "Normal"
    
df_perilaku['label'] = df_perilaku.apply(label_hantu, axis=1)

print(df_perilaku[['nim', 'nama', 'kelas', 'total_aktivitas', 'total_durasi_video', 'jumlah_quiz', 'jumlah_jenis_aktivitas_berbeda', 'label']])

print(df_perilaku['label'].value_counts())

print(f"Total mahasiswa: {len(df_perilaku)}")
print(f"NORMAL: {len(df_perilaku[df_perilaku['label'] == 'NORMAL'])}")
print(f"POTENSIAL_HANTU: {len(df_perilaku[df_perilaku['label'] == 'POTENSIAL_HANTU'])}")

df_hantu = df_perilaku[df_perilaku['label'] == 'POTENSIAL_HANTU']
if len(df_hantu) > 0:
    print(df_hantu[['nim', 'nama', 'kelas', 'total_aktivitas', 'total_durasi_video', 
                    'jumlah_quiz', 'jumlah_jenis_aktivitas_berbeda']])
    print(f"\nTotal mahasiswa POTENSIAL_HANTU: {len(df_hantu)}")
else:
    print("Tidak ada mahasiswa dengan label POTENSIAL_HANTU")

ringkasan_hantu= {}

kelas_list = df_perilaku['kelas'].unique()

kelas_list = list(kelas_list)

for i in range(len(kelas_list)):
    for j in range(len(kelas_list) - 1 - i):
        if kelas_list[j] > kelas_list[j + 1]:
            temp = kelas_list[j]
            kelas_list[j] = kelas_list[j +1]
            kelas_list[j + 1] = temp

for kelas in kelas_list:
    df_kelas = df_perilaku[df_perilaku['kelas'] == kelas]
    total_mahasiswa = len(df_kelas)
    jumlah_potensial_hantu = len(df_kelas[df_kelas['label'] == 'POTENSIAL_HANTU'])

    if total_mahasiswa > 0:
        persen_potensial_hantu = round((jumlah_potensial_hantu / total_mahasiswa) * 100, 2)
    else:
        persen_potensial_hantu = 0.0
    
    ringkasan_hantu[kelas] = {
        'total_mahasiswa' : total_mahasiswa,
        'jumlah_potensial_hantu' : jumlah_potensial_hantu,
        'persen_potensial_hantu' : persen_potensial_hantu
    }

for kelas in kelas_list:
    data = ringkasan_hantu[kelas]
    print(f"\nKelas {kelas}:")
    print(f"  Total mahasiswa        : {data['total_mahasiswa']}")
    print(f"  Jumlah POTENSIAL_HANTU : {data['jumlah_potensial_hantu']}")
    print(f"  Persentase             : {data['persen_potensial_hantu']}%")

kelas_keys = list(ringkasan_hantu.keys())

for i in range(len(kelas_keys)):
    for j in range(len(kelas_keys) - 1 - i):
        if kelas_keys[j] > kelas_keys[j + 1]:
            temp = kelas_keys[j]
            kelas_keys[j] = kelas_keys[j + 1]
            kelas_keys[j + 1] = temp

for kelas in kelas_keys:
    data = ringkasan_hantu[kelas]
    
    print(f"\nKelas {kelas}")
    print(f"Total mahasiswa          : {data['total_mahasiswa']}")
    print(f"Jumlah POTENSIAL_HANTU   : {data['jumlah_potensial_hantu']}")
    print(f"Persentase POTENSIAL_HANTU: {data['persen_potensial_hantu']} %")

df_hantu = df_perilaku[df_perilaku['label'] == 'POTENSIAL_HANTU']
print(df_hantu[['nim', 'nama', 'kelas']])
print(f"\nTotal: {len(df_hantu)} mahasiswa")

kelas_dengan_hantu = None
for kelas in kelas_list:
    df_kelas = df_perilaku[df_perilaku['kelas'] == kelas]
    df_kelas_hantu = df_kelas[df_kelas['label'] == 'POTENSIAL_HANTU']
    if len(df_kelas_hantu) > 0:
        kelas_dengan_hantu = kelas
        break

if kelas_dengan_hantu:
    df_kelas = df_perilaku[df_perilaku['kelas'] == kelas_dengan_hantu]
    df_kelas_hantu = df_kelas[df_kelas['label'] == 'POTENSIAL_HANTU']
    mhs_hantu = df_kelas_hantu.iloc[0]

    df_kelas_normal = df_kelas[df_kelas['label'] == 'NORMAL']
    if len(df_kelas_normal) > 0:
        mhs_normal = df_kelas_normal.iloc[0]
        
        print(f"\nKelas yang dipilih untuk perbandingan: {kelas_dengan_hantu}\n")
        
        print("MAHASISWA 1: POTENSIAL_HANTU")
        print("=" * 60)
        print(f"NIM   : {mhs_hantu['nim']}")
        print(f"Nama  : {mhs_hantu['nama']}")
        print(f"Kelas : {mhs_hantu['kelas']}")
        print(f"Label : {mhs_hantu['label']}")
        print(f"\nMetrik Perilaku:")
        print(f"  - Total Aktivitas              : {mhs_hantu['total_aktivitas']}")
        print(f"  - Total Durasi Video (menit)   : {mhs_hantu['total_durasi_video']:.2f}")
        print(f"  - Jumlah Quiz                  : {mhs_hantu['jumlah_quiz']}")
        print(f"  - Jenis Aktivitas Berbeda      : {mhs_hantu['jumlah_jenis_aktivitas_berbeda']}")

        print("\n" + "=" * 60)
        print("MAHASISWA 2: NORMAL")
        print("=" * 60)
        print(f"NIM   : {mhs_normal['nim']}")
        print(f"Nama  : {mhs_normal['nama']}")
        print(f"Kelas : {mhs_normal['kelas']}")
        print(f"Label : {mhs_normal['label']}")
        print(f"\nMetrik Perilaku:")
        print(f"  - Total Aktivitas              : {mhs_normal['total_aktivitas']}")
        print(f"  - Total Durasi Video (menit)   : {mhs_normal['total_durasi_video']:.2f}")
        print(f"  - Jumlah Quiz                  : {mhs_normal['jumlah_quiz']}")
        print(f"  - Jenis Aktivitas Berbeda      : {mhs_normal['jumlah_jenis_aktivitas_berbeda']}")

ideal_sequence = ['tonton_video', 'baca_materi', 'kerjakan_quiz', 'forum_diskusi']

print("\nIdeal Sequence:")
print(" -> ".join(ideal_sequence))

def extract_sequence(nim, df_aktivitas):

    df_mhs = df_aktivitas[df_aktivitas['nim'] == nim].copy()    
    hasil_per_hari = []

    for tanggal in df_mhs['tanggal'].unique():
        if pd.notna(tanggal):
            df_hari = df_mhs[df_mhs['tanggal'] == tanggal].copy()
            
            rows_list = []
            for idx in df_hari.index:
                rows_list.append((idx, df_hari.loc[idx, 'datetime_mulai']))
            
            for i in range(len(rows_list)):
                for j in range(len(rows_list) - 1 - i):
                    time1 = rows_list[j][1]
                    time2 = rows_list[j + 1][1]
                    
                    if pd.notna(time1) and pd.notna(time2):
                        if time1 > time2:
                            temp = rows_list[j]
                            rows_list[j] = rows_list[j + 1]
                            rows_list[j + 1] = temp
            
            sequence = []
            for idx, _ in rows_list:
                jenis = df_hari.loc[idx, 'jenis_aktivitas']
                if jenis not in sequence:
                    sequence.append(jenis)

            skor = hitung_skor_urutan(sequence, ideal_sequence)
            
            hasil_per_hari.append({
                'tanggal': tanggal,
                'sequence': sequence,
                'skor': skor
            })
    
    return hasil_per_hari

def hitung_skor_urutan(sequence, ideal):
    """
    Hitung skor urutan:
    - 1.0 jika urutan sesuai ideal
    - 0.5 jika urutan terbalik
    - 0.0 jika tidak mengandung semua elemen ideal
    """
    mengandung_semua = True
    for item in ideal:
        if item not in sequence:
            mengandung_semua = False
            break
    if not mengandung_semua:
        return 0.0
    
    indices = []
    for item in ideal:
        for i in range(len(sequence)):
            if sequence[i] == item:
                indices.append(i)
                break
    
    urutan_benar = True
    for i in range(len(indices) - 1):
        if indices[i] >= indices[i + 1]:
            urutan_benar = False
            break
    
    if urutan_benar:
        return 1.0
    else:
        urutan_terbalik = True
        for i in range(len(indices) - 1):
            if indices[i] <= indices[i + 1]:
                urutan_terbalik = False
                break
        
        if urutan_terbalik:
            return 0.5
        else:
            return 0.0

print("\nMenghitung rata-rata skor urutan ideal per mahasiswa...")

urutan_scores = []

for nim in df_perilaku['nim'].unique():
    hasil_hari = extract_sequence(nim, df_aktivitas)

    if len(hasil_hari) > 0:
        total_skor = 0
        for hari in hasil_hari:
            total_skor += hari['skor']
        rata2_urut_ideal = total_skor / len(hasil_hari)
    else:
        rata2_urut_ideal = 0.0
    
    urutan_scores.append({
        'nim': nim,
        'rata2_urut_ideal': rata2_urut_ideal
    })

df_urutan = pd.DataFrame(urutan_scores)
df_perilaku = df_perilaku.merge(df_urutan, on='nim', how='left')

print("\nSample mahasiswa dengan skor urutan ideal:")
print(df_perilaku[['nim', 'nama', 'kelas', 'rata2_urut_ideal', 'label']].head(20))

df_hantu_urut = df_perilaku[df_perilaku['label'] == 'POTENSIAL_HANTU']
df_normal_urut = df_perilaku[df_perilaku['label'] == 'NORMAL']

if len(df_hantu_urut) > 0:
    rata2_hantu = df_hantu_urut['rata2_urut_ideal'].mean()
else:
    rata2_hantu = 0

if len(df_normal_urut) > 0:
    rata2_normal = df_normal_urut['rata2_urut_ideal'].mean()
else:
    rata2_normal = 0

print(f"\nRata-rata skor urutan ideal POTENSIAL_HANTU: {rata2_hantu:.3f}")
print(f"Rata-rata skor urutan ideal NORMAL: {rata2_normal:.3f}")

if rata2_hantu < rata2_normal:
    print("\nKESIMPULAN:")
    print("Mahasiswa POTENSIAL_HANTU cenderung memiliki skor urutan yang LEBIH RENDAH")
    print("dibanding mahasiswa NORMAL. Ini mengindikasikan bahwa mahasiswa POTENSIAL_HANTU")
    print("tidak mengikuti urutan belajar yang ideal.")
else:
    print("\nKESIMPULAN:")
    print("Tidak ada perbedaan signifikan atau mahasiswa POTENSIAL_HANTU justru memiliki")
    print("skor urutan lebih tinggi. Perlu analisis lebih lanjut.")

print("\nKonsep: Sesi belajar = rangkaian aktivitas dengan jeda <= 30 menit")

def segment_sessions(df_aktivitas_per_mahasiswa):
    """
    Memisahkan aktivitas menjadi sesi-sesi belajar.
    Sesi baru dimulai jika jeda waktu > 30 menit.
    Return: DataFrame dengan kolom session_id
    """
    df = df_aktivitas_per_mahasiswa.copy()

    rows_list = []
    for idx in df.index:
        rows_list.append({
            'idx': idx,
            'tanggal': df.loc[idx, 'tanggal'],
            'datetime_mulai': df.loc[idx, 'datetime_mulai'],
            'durasi_menit': df.loc[idx, 'durasi_menit']
        })

    for i in range(len(rows_list)):
        for j in range(len(rows_list) - 1 - i):
            row1 = rows_list[j]
            row2 = rows_list[j + 1]

            if pd.notna(row1['tanggal']) and pd.notna(row2['tanggal']):
                if row1['tanggal'] > row2['tanggal']:
                    temp = rows_list[j]
                    rows_list[j] = rows_list[j + 1]
                    rows_list[j + 1] = temp
                elif row1['tanggal'] == row2['tanggal']:
                    if pd.notna(row1['datetime_mulai']) and pd.notna(row2['datetime_mulai']):
                        if row1['datetime_mulai'] > row2['datetime_mulai']:
                            temp = rows_list[j]
                            rows_list[j] = rows_list[j + 1]
                            rows_list[j + 1] = temp
    
    session_id = 0
    prev_datetime = None
    prev_tanggal = None
    
    for row in rows_list:
        idx = row['idx']
        tanggal = row['tanggal']
        datetime_mulai = row['datetime_mulai']
        
        if pd.notna(datetime_mulai):
            if prev_datetime is None or prev_tanggal != tanggal:
                # Sesi baru (beda hari atau first row)
                session_id += 1
            else:
                jeda_menit = (datetime_mulai - prev_datetime).total_seconds() / 60
                
                if jeda_menit > 30:
                    session_id += 1
            
            df.loc[idx, 'session_id'] = session_id
            prev_datetime = datetime_mulai
            prev_tanggal = tanggal
        else:
            df.loc[idx, 'session_id'] = session_id if session_id > 0 else 1
    
    return df

print("\nMenghitung statistik sesi belajar per mahasiswa...")

sesi_stats = []

for nim in df_perilaku['nim'].unique():
    df_mhs = df_aktivitas[df_aktivitas['nim'] == nim].copy()
    
    if len(df_mhs) > 0:
        df_mhs_sesi = segment_sessions(df_mhs)

        sesi_list = []
        for session_id in df_mhs_sesi['session_id'].unique():
            if pd.notna(session_id):
                df_sesi = df_mhs_sesi[df_mhs_sesi['session_id'] == session_id]
                
                total_durasi = df_sesi['durasi_menit'].sum()
                jumlah_aktivitas = len(df_sesi)
                
                sesi_list.append({
                    'durasi': total_durasi,
                    'jumlah_aktivitas': jumlah_aktivitas
                })
        
        if len(sesi_list) > 0:
            total_durasi_semua = 0
            total_aktivitas_semua = 0
            
            for sesi in sesi_list:
                total_durasi_semua += sesi['durasi']
                total_aktivitas_semua += sesi['jumlah_aktivitas']
            
            rata2_durasi_sesi = total_durasi_semua / len(sesi_list)
            rata2_aktivitas_per_sesi = total_aktivitas_semua / len(sesi_list)
            jumlah_sesi = len(sesi_list)
        else:
            rata2_durasi_sesi = 0
            rata2_aktivitas_per_sesi = 0
            jumlah_sesi = 0
    else:
        rata2_durasi_sesi = 0
        rata2_aktivitas_per_sesi = 0
        jumlah_sesi = 0
    
    sesi_stats.append({
        'nim': nim,
        'rata2_durasi_sesi': rata2_durasi_sesi,
        'rata2_aktivitas_per_sesi': rata2_aktivitas_per_sesi,
        'jumlah_sesi': jumlah_sesi
    })

df_sesi = pd.DataFrame(sesi_stats)
df_perilaku = df_perilaku.merge(df_sesi, on='nim', how='left')

print("\nSample mahasiswa dengan statistik sesi:")
print(df_perilaku[['nim', 'nama', 'rata2_durasi_sesi', 'rata2_aktivitas_per_sesi', 'jumlah_sesi', 'label']].head(20))

mhs_sesi_terpanjang = df_perilaku.loc[df_perilaku['rata2_durasi_sesi'].idxmax()]
print(f"\nMahasiswa dengan sesi belajar TERPANJANG:")
print(f"NIM  : {mhs_sesi_terpanjang['nim']}")
print(f"Nama : {mhs_sesi_terpanjang['nama']}")
print(f"Rata-rata durasi sesi: {mhs_sesi_terpanjang['rata2_durasi_sesi']:.2f} menit")
print(f"Label: {mhs_sesi_terpanjang['label']}")

mhs_sesi_terpadat = df_perilaku.loc[df_perilaku['rata2_aktivitas_per_sesi'].idxmax()]
print(f"\nMahasiswa dengan sesi belajar TERPADAT:")
print(f"NIM  : {mhs_sesi_terpadat['nim']}")
print(f"Nama : {mhs_sesi_terpadat['nama']}")
print(f"Rata-rata aktivitas per sesi: {mhs_sesi_terpadat['rata2_aktivitas_per_sesi']:.2f}")
print(f"Label: {mhs_sesi_terpadat['label']}")

df_hantu_sesi = df_perilaku[df_perilaku['label'] == 'POTENSIAL_HANTU']
df_normal_sesi = df_perilaku[df_perilaku['label'] == 'NORMAL']

if len(df_hantu_sesi) > 0:
    rata2_durasi_hantu = df_hantu_sesi['rata2_durasi_sesi'].mean()
    rata2_aktivitas_hantu = df_hantu_sesi['rata2_aktivitas_per_sesi'].mean()
else:
    rata2_durasi_hantu = 0
    rata2_aktivitas_hantu = 0

if len(df_normal_sesi) > 0:
    rata2_durasi_normal = df_normal_sesi['rata2_durasi_sesi'].mean()
    rata2_aktivitas_normal = df_normal_sesi['rata2_aktivitas_per_sesi'].mean()
else:
    rata2_durasi_normal = 0
    rata2_aktivitas_normal = 0

print(f"\nPOTENSIAL_HANTU:")
print(f"  Rata-rata durasi sesi: {rata2_durasi_hantu:.2f} menit")
print(f"  Rata-rata aktivitas per sesi: {rata2_aktivitas_hantu:.2f}")

print(f"\nNORMAL:")
print(f"  Rata-rata durasi sesi: {rata2_durasi_normal:.2f} menit")
print(f"  Rata-rata aktivitas per sesi: {rata2_aktivitas_normal:.2f}")

print("\n" + "=" * 60)
print("Mahasiswa POTENSIAL_HANTU dengan sesi mencurigakan:")
print("(durasi sesi sangat lama tapi hanya sedikit aktivitas)")

mencurigakan = df_hantu_sesi[
    (df_hantu_sesi['rata2_durasi_sesi'] > 100) & 
    (df_hantu_sesi['rata2_aktivitas_per_sesi'] <= 2)
]

if len(mencurigakan) > 0:
    print(mencurigakan[['nim', 'nama', 'rata2_durasi_sesi', 'rata2_aktivitas_per_sesi']])
    print(f"\nDitemukan {len(mencurigakan)} mahasiswa dengan pola sesi yang mencurigakan.")
    print("Sesi yang sangat panjang dengan sedikit aktivitas bisa mengindikasikan")
    print("mahasiswa meninggalkan aplikasi terbuka tanpa benar-benar belajar.")
else:
    print("Tidak ada mahasiswa POTENSIAL_HANTU dengan pola sesi yang sangat mencurigakan.")