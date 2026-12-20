#!/usr/bin/env python3
"""Chuyển trang tour cũ sang bố cục có khối Brief Itinerary (ảnh + lịch trình thu gọn) — chạy 1 lần,
chạy lại an toàn (trang đã có <!-- BRIEF:BEGIN --> thì bỏ qua). Định dạng PHẢI khớp tourMainHtml_ trong
gas/Code.js (CMS sinh lại đúng khung này khi Lưu tour).

  <p class="prose__lead">mô tả ngắn (= thẻ tour)</p>
  <!-- BRIEF:BEGIN --><div class="brief">ảnh + <details> lịch trình (giữa ITIN:BEGIN/END)</div><!-- BRIEF:END -->
  phần thông tin (từ tiêu đề AVAILABILITY INFO trở xuống)

    python3 scripts/tour_brief.py
"""
import html as H
import re
from pathlib import Path

HTML = Path(__file__).resolve().parent.parent / "html"
# Ảnh cho khối Brief Itinerary (khác ảnh đại diện; đổi sau trong CMS > Tour).
IMG = {
    "7": "https://www.grasshopperadventures.com/sites/default/files/2025-07/gveva5-vietnam-rivers-rice-fields-bike-paddle-hero-image-1950x1100.jpg",
    "10": "https://vietnambybike.com/storage/app/media/Blog-Image/hai-van-pass-cycling.jpg",
    "30": "https://localvietnam.com/wp-content/uploads/2021/05/cycling-mekong-delta-2.jpg",
    "36": "https://images.squarespace-cdn.com/content/v1/6799fd7410107c314fa2b67d/a708a0ec-4c44-4077-8f35-786d3b84b08c/vietnamese-rice-farmer-water-buffalo-rural-vietnam-gerald-berghammer.jpg",
    "38": "https://static.vinwonders.com/2022/09/Lang-Co-Beach-banner.jpg",
    "40": "https://rxkizgskrvswklepikcc.supabase.co/storage/v1/object/public/blog-images/cycling-hoi-an-countryside-bike-e-bike.png",
    "41": "https://static.vinwonders.com/2022/08/my-son-sanctuary-2.jpg",
    "50": "https://static.vinwonders.com/production/lantern-boat-ride-hoi-an-banner.jpg",
    "66": "https://images.squarespace-cdn.com/content/v1/5ea8f9a6bd8ed72075ded745/a12908d7-e399-4d71-8ba6-80d2ef39e960/DSC09505-2.jpg",
    "67": "https://www.grasshopperadventures.com/sites/default/files/2025-07/gvsua5-vietnam-coastline-ancient-towns-self-guided-cycle-hero-image-1950x1100.jpg",
    "68": "https://hiddenhoian.com/wp-content/uploads/2019/08/Cam-Thanh-Coconut-Village-Travis2.jpg",
    "69": "https://epicroadrides.com/wp-content/uploads/2025/02/Vietnam_cycling_group_IMG_5701-Copyright-Intrepid-Travel.jpg",
}
ITIN_HEADS = {"itinerary", "itinnery"}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def esca(s):
    return esc(s).replace('"', "&quot;")


def brief_html(title, img, itin):
    alt = title + " – brief itinerary"
    return ('<!-- BRIEF:BEGIN --><div class="brief">\n'
            + (f'      <img class="brief__img" src="{esca(img)}" alt="{esca(alt)}" loading="lazy">\n' if img else "")
            + '      <details class="brief__more">\n'
            + '        <summary>Brief Itinerary</summary>\n'
            + '        <div class="brief__body">\n<!-- ITIN:BEGIN -->\n' + itin + '\n<!-- ITIN:END -->\n        </div>\n'
            + '      </details>\n'
            + '    </div><!-- BRIEF:END -->')


def main():
    home = (HTML / "index.html").read_text(encoding="utf-8")
    descs = {u: H.unescape(d)[1:-1] for u, d in re.findall(
        r'<a class="tour__media" href="([^"]+)">.*?<p class="tour__desc">(.*?)</p>', home, re.S)}
    for f in sorted(HTML.glob("tour-xem-*/*/index.html")):
        s = f.read_text(encoding="utf-8")
        if "<!-- BRIEF:BEGIN -->" in s:
            continue
        tid = re.match(r"tour-xem-(\d+)", f.relative_to(HTML).as_posix()).group(1)
        url = "/" + f.parent.relative_to(HTML).as_posix() + "/"
        desc = descs[url]
        title = H.unescape(re.search(r'<h1 class="phero__title">(.*?)</h1>', s).group(1))
        a = s.index('<p class="crumbs">')
        a = s.index("</p>", a) + 4
        b = s.index("  </article>", a)
        body = s[a:b]
        m = re.search(r'<h2 class="prose__h">AVAILABILITY INFO</h2>', body)
        itin, info = body[:m.start()], body[m.start():]
        itin = re.sub(r'\s*<p class="prose__lead">.*?</p>', "", itin, flags=re.S)
        itin = re.sub(r'\s*<h2 class="prose__h">([^<]*)</h2>',
                      lambda x: "" if x.group(1).strip().lower() in ITIN_HEADS else x.group(0), itin)
        # Đoạn trùng y hệt mô tả ngắn (đã thành đoạn mở đầu) thì bỏ.
        norm = lambda t: " ".join(H.unescape(t).split())
        itin = re.sub(r"\s*<p>(.*?)</p>", lambda x: "" if norm(x.group(1)) == norm(desc) else x.group(0), itin, flags=re.S)
        new = ("\n    <p class=\"prose__lead\">" + esc(desc) + "</p>\n    " + brief_html(title, IMG.get(tid, ""), itin.strip())
               + "\n" + info.strip() + "\n")
        s = s[:a] + new + s[b:]
        f.write_text(s, encoding="utf-8")
        print(f"{url}: lịch trình {len(itin.strip())} ký tự")


if __name__ == "__main__":
    main()
