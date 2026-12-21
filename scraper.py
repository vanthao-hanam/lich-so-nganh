import json
import re
from datetime import datetime
from playwright.sync_api import sync_playwright

SOURCES = [
    {"don_vi": "Ban Quản lý khu Kinh tế", "code": "H20.19", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ban%20Qu%E1%BA%A3n%20l%C3%BD%20khu%20Kinh%20t%E1%BA%BF&code=H20.19"},
    {"don_vi": "Sở Công Thương", "code": "H20.3", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20C%C3%B4ng%20Th%C6%B0%C6%A1ng&code=H20.3"},
    {"don_vi": "Sở Giáo dục và Đào tạo", "code": "H20.4", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20Gi%C3%A1o%20d%E1%BB%A5c%20v%C3%A0%20%C4%90%C3%A0o%20t%E1%BA%A1o&code=H20.4"},
    {"don_vi": "Sở Khoa học và Công nghệ", "code": "H20.7", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20Khoa%20h%E1%BB%8Dc%20v%C3%A0%20C%C3%B4ng%20ngh%E1%BB%87&code=H20.7"},
    {"don_vi": "Sở Nông nghiệp và Môi trường", "code": "H20.42", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20N%C3%B4ng%20nghi%E1%BB%87p%20v%C3%A0%20M%C3%B4i%20tr%C6%B0%E1%BB%9Dng&code=H20.42"},
    {"don_vi": "Sở Nội vụ", "code": "H20.10", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20N%E1%BB%99i%20v%E1%BB%A5&code=H20.10"},
    {"don_vi": "Sở Tài chính", "code": "H20.12", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20T%C3%A0i%20ch%C3%ADnh&code=H20.12"},
    {"don_vi": "Sở Tư pháp", "code": "H20.15", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20T%C6%B0%20ph%C3%A1p&code=H20.15"},
    {"don_vi": "Sở Văn hoá, Thể thao và Du lịch", "code": "H20.16", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20V%C4%83n%20ho%C3%A1,%20Th%E1%BB%83%20thao%20v%C3%A0%20Du%20l%E1%BB%8Bch&code=H20.16"},
    {"don_vi": "Sở Xây dựng", "code": "H20.17", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20X%C3%A2y%20d%E1%BB%B1ng&code=H20.17"},
    {"don_vi": "Sở Y tế", "code": "H20.18", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=S%E1%BB%9F%20Y%20t%E1%BA%BF&code=H20.18"},
    {"don_vi": "Thanh tra Tỉnh", "code": "H20.2", "type": "nganh", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Thanh%20tra%20T%E1%BB%89nh&code=H20.2"},
    {"don_vi": "Phường An Bình", "code": "H20.110", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20An%20B%C3%ACnh&code=H20.110"},
    {"don_vi": "Phường Bình Xuân", "code": "H20.125", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20B%C3%ACnh%20Xu%C3%A2n&code=H20.125"},
    {"don_vi": "Phường Cai Lậy", "code": "H20.128", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Cai%20L%E1%BA%ADy&code=H20.128"},
    {"don_vi": "Phường Cao Lãnh", "code": "H20.113", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Cao%20L%C3%A3nh&code=H20.113"},
    {"don_vi": "Phường Đạo Thạnh", "code": "H20.118", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20%C4%90%E1%BA%A1o%20Th%E1%BA%A1nh&code=H20.118"},
    {"don_vi": "Phường Gò Công", "code": "H20.122", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20G%C3%B2%20C%C3%B4ng&code=H20.122"},
    {"don_vi": "Phường Hồng Ngự", "code": "H20.111", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20H%E1%BB%93ng%20Ng%E1%BB%B1&code=H20.111"},
    {"don_vi": "Phường Long Thuận", "code": "H20.123", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Long%20Thu%E1%BA%ADn&code=H20.123"},
    {"don_vi": "Phường Mỹ Ngãi", "code": "H20.114", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20M%E1%BB%B9%20Ng%C3%A3i&code=H20.114"},
    {"don_vi": "Phường Mỹ Phong", "code": "H20.119", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20M%E1%BB%B9%20Phong&code=H20.119"},
    {"don_vi": "Phường Mỹ Phước Tây", "code": "H20.126", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20M%E1%BB%B9%20Ph%C6%B0%E1%BB%9Bc%20T%C3%A2y&code=H20.126"},
    {"don_vi": "Phường Mỹ Tho", "code": "H20.117", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20M%E1%BB%B9%20Tho&code=H20.117"},
    {"don_vi": "Phường Mỹ Trà", "code": "H20.115", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20M%E1%BB%B9%20Tr%C3%A0&code=H20.115"},
    {"don_vi": "Phường Nhị Quý", "code": "H20.129", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Nh%E1%BB%8B%20Qu%C3%BD&code=H20.129"},
    {"don_vi": "Phường Sa Đéc", "code": "H20.116", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Sa%20%C4%90%C3%A9c&code=H20.116"},
    {"don_vi": "Phường Sơn Qui", "code": "H20.124", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20S%C6%A1n%20Qui&code=H20.124"},
    {"don_vi": "Phường Thanh Hòa", "code": "H20.127", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Thanh%20H%C3%B2a&code=H20.127"},
    {"don_vi": "Phường Thới Sơn", "code": "H20.120", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Th%E1%BB%9Bi%20S%C6%A1n&code=H20.120"},
    {"don_vi": "Phường Thường Lạc", "code": "H20.112", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Th%C6%B0%E1%BB%9Dng%20L%E1%BA%A1c&code=H20.112"},
    {"don_vi": "Phường Trung An", "code": "H20.121", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=Ph%C6%B0%E1%BB%9Dng%20Trung%20An&code=H20.121"},
    {"don_vi": "Xã An Hữu", "code": "H20.170", "type": "diaphuong", "url": "https://lichcongtac.dongthap.gov.vn/vi/public-schedule-view?name=X%C3%A3%20An%20H%E1%BB%AFu&code=H20.170"},
]

def extract_date(text):
    m = re.search(r"(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})", text)
    if not m:
        return "", ""
    dd, mm, yyyy = m.group(1).zfill(2), m.group(2).zfill(2), m.group(3)
    return f"{dd}/{mm}/{yyyy}", f"{yyyy}-{mm}-{dd}"

def extract_time(text):
    m = re.search(r"(\d{1,2}[:h]\d{2}(?:\s*-\s*\d{1,2}[:h]\d{2})?)", text, re.I)
    return m.group(1) if m else ""

def main():
    all_items = []
    status = {}
    origin = "https://lichcongtac.dongthap.gov.vn"

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(ignore_https_errors=True)
        page = context.new_page()

        for src in SOURCES:
            items = []
            try:
                page.goto(src["url"], wait_until="networkidle", timeout=35000)
                page.wait_for_timeout(2000)  # Chờ thêm 2s cho bảng lịch render xong

                rows = page.locator("table tr").all()
                last_date_str, last_iso = "Chưa rõ ngày", ""

                for row in rows:
                    cells = row.locator("td, th").all()
                    if len(cells) < 2:
                        continue
                    texts = [" ".join(c.inner_text().split()) for c in cells]
                    joined = " ".join(texts).lower()

                    if ("nội dung" in joined and "thời gian" in joined) or ("ngày" in joined and "địa điểm" in joined):
                        continue
                    if not any(texts):
                        continue

                    attachments = []
                    for a in row.locator("a[href]").all():
                        href = a.get_attribute("href") or ""
                        if not href or href.startswith("javascript:"):
                            continue
                        if href.startswith("/"):
                            href = origin + href
                        attachments.append({"label": a.inner_text().strip() or "Tài liệu", "href": href})

                    d_str, iso = extract_date(" ".join(texts))
                    if d_str:
                        last_date_str, last_iso = d_str, iso

                    thoi_gian = extract_time(texts[0] + " " + (texts[1] if len(texts) > 1 else "")) or texts[0]
                    if len(texts) >= 4:
                        noi_dung, dia_diem = texts[2] or texts[1], texts[3]
                    elif len(texts) == 3:
                        noi_dung, dia_diem = texts[1], texts[2]
                    else:
                        noi_dung, dia_diem = texts[1] if len(texts) > 1 else texts[0], ""

                    items.append({
                        "don_vi": src["don_vi"],
                        "code": src["code"],
                        "type": src["type"],
                        "source_url": src["url"],
                        "dateStr": d_str or last_date_str,
                        "isoDate": iso or last_iso,
                        "thoi_gian": thoi_gian,
                        "noi_dung": noi_dung,
                        "dia_diem": dia_diem,
                        "attachments": attachments,
                        "searchText": f"{src['don_vi']} {' '.join(texts)}".lower(),
                    })

                all_items.extend(items)
                status[src["code"]] = {"state": "ok", "count": len(items)}
                print(f"[OK] {src['don_vi']}: {len(items)} dòng")
            except Exception as e:
                status[src["code"]] = {"state": "error", "count": 0, "error": str(e)}
                print(f"[LOI] {src['don_vi']}: {e}")

        browser.close()

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump({
            "updated_at": datetime.now().strftime("%d/%m/%Y %H:%M"),
            "sources": SOURCES,
            "status": status,
            "items": all_items,
        }, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    main()
