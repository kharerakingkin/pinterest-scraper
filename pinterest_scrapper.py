from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import os, time, requests
from concurrent.futures import ThreadPoolExecutor

query_url = "https://id.pinterest.com/search/pins/?q=cowok%20aesthetic&rs=ac&len=4&source_id=ac_gKidjINS&eq=cowo&etslf=6342"

save_folder = "pinterest_images/foto cowo"
min_width = 100
min_height = 100
max_images = 20
max_threads = 5

if not os.path.exists(save_folder):
    os.makedirs(save_folder)

# Selenium setup
options = Options()
options.add_argument("--headless")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
driver = webdriver.Chrome(options=options)
driver.get(query_url)
time.sleep(3)

image_urls = set()
last_height = driver.execute_script("return document.body.scrollHeight")

# Scroll otomatis
while len(image_urls) < max_images:
    driver.execute_script("window.scrollBy(0, 2000);")
    time.sleep(1)
    imgs = driver.find_elements(By.TAG_NAME, "img")
    for img in imgs:
        try:
            url = img.get_attribute("src")
            width = img.get_attribute("naturalWidth")
            height = img.get_attribute("naturalHeight")
            if url and int(width) >= min_width and int(height) >= min_height:
                image_urls.add(url)
            if len(image_urls) >= max_images:
                break
        except:
            continue
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        break
    last_height = new_height

driver.quit()
print(f"Total gambar valid: {len(image_urls)}")

# Download paralel
headers = {"User-Agent": "Mozilla/5.0"}


def download_image(idx_url):
    idx, url = idx_url
    try:
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        file_name = os.path.join(save_folder, f"pinterest_{idx+1}.jpg")
        with open(file_name, "wb") as f:
            f.write(r.content)
        print(f"✓ Download {file_name}")
    except Exception as e:
        print(f"✗ Gagal download {url}: {e}")


from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=max_threads) as executor:
    executor.map(download_image, enumerate(list(image_urls)[:max_images]))

print("Selesai!")
