import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver import ActionChains
import time

# === BACA EXCEL ===
df = pd.read_excel("logbook-magang-updated.xlsx")

driver = webdriver.Chrome()
driver.maximize_window()
driver.get("https://studentportal.ipb.ac.id/")
wait = WebDriverWait(driver, 20)

# === LOGIN ===
username_input = wait.until(EC.presence_of_element_located((By.ID, "Username")))
password_input = wait.until(EC.presence_of_element_located((By.ID, "Password")))

username_input.send_keys("username-ipb")
password_input.send_keys("password-ipb")

login_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='submit']")))
login_button.click()

# === MASUK KE AKTIVITAS ===
kemahasiswaan_menu = wait.until(
    EC.element_to_be_clickable((By.XPATH, "//p[contains(text(), 'Kemahasiswaan')]"))
)
driver.execute_script("arguments[0].click();", kemahasiswaan_menu)
time.sleep(1)

aktivitas_menu = wait.until(
    EC.element_to_be_clickable((By.XPATH, "//a[@href='/Kegiatan/AktivitasKampusMerdeka']"))
)
driver.execute_script("arguments[0].click();", aktivitas_menu)

# === PILIH KEGIATAN UTAMA (UBAH STRING DISINI YA GENGG) ===
target_tr = wait.until(EC.presence_of_element_located((
    By.XPATH,
    "//tr[td[contains(text(), 'GANTI JUDUL KEGIATAN NYA')]]"
)))
log_button = target_tr.find_element(By.XPATH, ".//a[@title='Log']")
driver.execute_script("arguments[0].scrollIntoView(true);", log_button)
time.sleep(1)
driver.execute_script("arguments[0].click();", log_button)

time.sleep(3)

# === LOOP SEMUA DATA EXCEL ===
for idx, row in df.iterrows():
    try:
        # Baca tanggal terpisah
        tanggal = pd.to_datetime(row["Tanggal"], dayfirst=True)
        tanggal_str = tanggal.strftime("%d/%m/%Y")
        
        # Baca jam (string format HH:MM)
        jam_mulai_str = str(row["Jam Mulai"]).strip()
        jam_selesai_str = str(row["Jam Selesai"]).strip()
        
        # Pastikan format HH:MM (ambil 5 karakter pertama jika ada detik)
        if len(jam_mulai_str) > 5:
            jam_mulai_str = jam_mulai_str[:5]
        if len(jam_selesai_str) > 5:
            jam_selesai_str = jam_selesai_str[:5]
            
    except Exception as e:
        print(f"[{idx}] SKIP - Error: {e}")
        continue

    print(f"[{idx}] Input tanggal: {tanggal_str}")
    print(f"     Jam mulai: {jam_mulai_str}, Jam selesai: {jam_selesai_str}")

    # === KLIK TOMBOL TAMBAH ===
    tambah_button = wait.until(
        EC.element_to_be_clickable((By.XPATH, "//a[contains(@onclick, 'LogAktivitasKampusMerdeka/Tambah')]"))
    )
    driver.execute_script("arguments[0].scrollIntoView(true);", tambah_button)
    driver.execute_script("arguments[0].click();", tambah_button)

    # === TUNGGU MODAL ===
    modal = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "modal-content")))

    # === INPUT TANGGAL ===
    tanggal_input = wait.until(EC.presence_of_element_located((By.ID, "Waktu")))
    tanggal_input.clear()
    tanggal_input.send_keys(tanggal_str)
    driver.execute_script("arguments[0].value = arguments[1];", tanggal_input, tanggal_str)

    # === INPUT JAM MULAI ===
    jam_mulai_input = wait.until(EC.presence_of_element_located((By.ID, "Tmw")))
    # Clear dan set dengan JS langsung
    driver.execute_script("arguments[0].value = '';", jam_mulai_input)
    time.sleep(0.2)
    driver.execute_script("arguments[0].value = arguments[1];", jam_mulai_input, jam_mulai_str)
    # Trigger events
    driver.execute_script("arguments[0].dispatchEvent(new Event('input', {bubbles: true}));", jam_mulai_input)
    driver.execute_script("arguments[0].dispatchEvent(new Event('change', {bubbles: true}));", jam_mulai_input)
    time.sleep(0.2)

    # === INPUT JAM SELESAI ===
    jam_selesai_input = wait.until(EC.presence_of_element_located((By.ID, "Tsw")))
    # Clear dan set dengan JS langsung
    driver.execute_script("arguments[0].value = '';", jam_selesai_input)
    time.sleep(0.2)
    driver.execute_script("arguments[0].value = arguments[1];", jam_selesai_input, jam_selesai_str)
    # Trigger events
    driver.execute_script("arguments[0].dispatchEvent(new Event('input', {bubbles: true}));", jam_selesai_input)
    driver.execute_script("arguments[0].dispatchEvent(new Event('change', {bubbles: true}));", jam_selesai_input)
    time.sleep(0.2)

    print(f"     [DEBUG] Jam mulai final: {driver.execute_script('return arguments[0].value;', jam_mulai_input)}")
    print(f"     [DEBUG] Jam selesai final: {driver.execute_script('return arguments[0].value;', jam_selesai_input)}")

    # === PILIH JENIS LOGBOOK (robust select2 handler) ===
    option_text = "Berita Acara Kegiatan"  # ubah kalau mau baca dari Excel: row['Jenis Aktivitas']

    select_base_id = "JenisLogbookKegiatanKampusMerdekaId"  # id dasar yang tampak di HTML select2
    container_label_id = f"select2-{select_base_id}-container"
    results_ul_id = f"select2-{select_base_id}-results"

    sukses_dropdown = False

    try:
        js_set_select = """
        var selId = arguments[0];
        var text = arguments[1].trim();
        var sel = document.getElementById(selId);
        if(!sel){
            // coba cari select berdasarkan name yang mengandung selId
            var selects = document.querySelectorAll("select");
            for(var i=0;i<selects.length;i++){
                if(selects[i].id && selects[i].id.indexOf(selId) !== -1){
                    sel = selects[i];
                    break;
                }
                if(selects[i].name && selects[i].name.indexOf(selId) !== -1){
                    sel = selects[i];
                    break;
                }
            }
        }
        if(!sel) return {ok:false, msg:"select_not_found"};
        var found = null;
        for(var i=0;i<sel.options.length;i++){
            if(sel.options[i].text.trim() === text){
                found = sel.options[i];
                break;
            }
        }
        if(!found) return {ok:false, msg:"option_not_found"};
        sel.value = found.value;
        var ev = new Event('change', {bubbles:true});
        sel.dispatchEvent(ev);
        // try jQuery trigger if available
        try{ if(window.jQuery) jQuery(sel).trigger('change'); }catch(e){}
        // update select2 display if container exists
        var cont = document.getElementById('select2-' + sel.id + '-container');
        if(cont) cont.textContent = found.text;
        return {ok:true, value:found.value};
        """
        res = driver.execute_script(js_set_select, select_base_id, option_text)
        if isinstance(res, dict) and res.get("ok"):
            print(f"     [DEBUG] Fallback JS: set select.value = {res.get('value')}")
            sukses_dropdown = True
        else:
            print(f"     [WARN] Fallback JS gagal: {res}")
    except Exception as e:
        print(f"     [ERROR] Fallback JS exception: {e}")

    if not sukses_dropdown:
        # jika tetap gagal, keluarkan pengecualian agar jelas
        raise Exception("Gagal memilih opsi Select2: '{}'".format(option_text))

    # === CENTANG CHECKBOX DOSEN PEMBIMBING ===
    try:
        checkbox = wait.until(EC.presence_of_element_located((By.ID, "ListDosenPembimbing_0__Value")))
        if not checkbox.is_selected():
            driver.execute_script("arguments[0].click();", checkbox)
        print("     [DEBUG] Checkbox dosen pembimbing dicentang.")
    except Exception as e:
        print(f"     [WARN] Gagal centang checkbox: {e}")

    # === CENTANG RADIO BUTTON OFFLINE/ONLINE ===
    try:
        mode = str(row["Jenis aktivitas"]).strip().lower()  # Baca dari Excel: "Offline" atau "Online"
        
        if mode == "offline":
            radio_offline = wait.until(EC.presence_of_element_located((
                By.XPATH, "//input[@type='radio' and @name='IsLuring' and @value='true']"
            )))
            driver.execute_script("arguments[0].scrollIntoView(true);", radio_offline)
            if not radio_offline.is_selected():
                driver.execute_script("arguments[0].click();", radio_offline)
            print("     [DEBUG] Radio button 'Offline' dicentang.")
        else:  # Online
            radio_online = wait.until(EC.presence_of_element_located((
                By.XPATH, "//input[@type='radio' and @name='IsLuring' and @value='false']"
            )))
            driver.execute_script("arguments[0].scrollIntoView(true);", radio_online)
            if not radio_online.is_selected():
                driver.execute_script("arguments[0].click();", radio_online)
            print("     [DEBUG] Radio button 'Online' dicentang.")
    except Exception as e:
        print(f"     [WARN] Gagal centang radio button: {e}")

    # === INPUT LOKASI ===
    try:
        lokasi_str = str(row["Lokasi Kegiatan"]).strip()
        lokasi_input = wait.until(EC.presence_of_element_located((By.ID, "Lokasi")))
        lokasi_input.send_keys(Keys.CONTROL, "a")
        lokasi_input.send_keys(Keys.DELETE)
        lokasi_input.send_keys(lokasi_str)
        driver.execute_script("arguments[0].value = arguments[1];", lokasi_input, lokasi_str)
        print(f"     [DEBUG] Lokasi diisi: {lokasi_str}")
    except Exception as e:
        print(f"     [WARN] Gagal input lokasi: {e}")

    # === INPUT DESKRIPSI / KETERANGAN ===
    try:
        deskripsi_str = str(row["Deskripsi Kegiatan"]).strip()
        deskripsi_input = wait.until(EC.presence_of_element_located((By.ID, "Keterangan")))
        deskripsi_input.send_keys(Keys.CONTROL, "a")
        deskripsi_input.send_keys(Keys.DELETE)
        deskripsi_input.send_keys(deskripsi_str)
        driver.execute_script("arguments[0].value = arguments[1];", deskripsi_input, deskripsi_str)
        print(f"     [DEBUG] Deskripsi diisi: {deskripsi_str[:50]}...")  # biar log-nya nggak kepanjangan
    except Exception as e:
        print(f"     [WARN] Gagal input deskripsi: {e}")


    # === KLIK SIMPAN ===
    simpan_button = wait.until(EC.element_to_be_clickable(
        (By.XPATH, "//input[@type='submit' and @value='Simpan']")
    ))
    driver.execute_script("arguments[0].click();", simpan_button)

    # Tunggu modal tertutup
    wait.until(EC.invisibility_of_element_located((By.CLASS_NAME, "modal-content")))
    time.sleep(2)

print("=== Selesai input semua data dari Excel ===")
driver.quit()
