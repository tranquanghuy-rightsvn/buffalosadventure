# GAS.md — Guideline trang quản trị Buffalo's Adventures (buffalosadventures.com)

Nguồn chân lý cho mọi quyết định nghiệp vụ của CMS. Đọc TOÀN BỘ trước khi sửa bất kỳ file nào
trong `gas/`, `html/assets/js/cms-edit.js`, `scripts/cms_tag.py`. Sửa code xong phải cập nhật
ngược file này trong CÙNG 1 lượt sửa. Dựng theo skill `free-cms-static-site-pipeline`: soạn trực
quan theo mẫu dinhnguyenbiker, Tour/Blog sinh HTML thẳng trong GAS theo mẫu casaa, TinyMCE +
nút "Chèn ảnh" theo mẫu xevip (chốt với chủ dự án 20/12/2026).

## 0. Kiến trúc

```
/admin/ (html/admin/index.html, iframe) ──► GAS web app (gas/, đẩy bằng clasp)
   GAS ── GitHub Git Data API ──► repo tranquanghuy-rightsvn/buffalosadventure, nhánh master (html/**)
                                     └─► Cloudflare tự deploy thư mục html/ khi có commit (~1–2 phút)
```

- **File HTML trong `html/` trên GitHub LÀ nguồn chân lý.** Không có data/*.json, không có bước
  build, không có GitHub Actions. CMS đọc HTML, sửa/sinh đúng vùng, commit lại.
- Mỗi lần Lưu/Xoá = **1 commit** (blob → tree → commit → cập nhật ref), kể cả nhiều file + ảnh.
- `gas/` và `.clasp.json` gitignore, không track git. Project Apps Script: scriptId
  `1riF5JXREiTGgtuejOMl5Ag_2eIOV2eyL140wcVd1MKc18T1q5hxzKGim`, deployment `/exec`:
  `AKfycbyjkfSDF1VQ8rk2_synO0laQpGM7hGcyMr7555AwQozAFTLrUTD49VvG1RdkI6PsdQ5`.

Phạm vi CMS (đúng 5 mục):
1. **Giao diện website** — sửa chữ + đổi ảnh trực tiếp trên các trang tĩnh có sẵn (mục III).
2. **Tour** — thêm / sửa / xoá tour (mục IV).
3. **Blog** — viết / sửa / xoá bài (mục V).
4. **Liên hệ** — yêu cầu khách gửi từ form "Plan your trip" (mục V-b).
5. **Quản trị viên** (mục II).

Không làm: title/meta SEO của
trang tĩnh, menu/header, link liên hệ (WhatsApp, email).

## I. Đăng nhập

1. OTP qua email (MailApp) → token UUID lưu Script Properties (`tok_<uuid>`), sống 30 ngày, client
   giữ ở localStorage (`bfa_cms_token`). Dọn token hết hạn mỗi lần verifyOtp; Đăng xuất thu hồi
   token trên server rồi mới reload.
2. Chỉ email có trong sheet `Admins` (hoặc chủ script) mới được gửi OTP.
3. Chủ script (`Session.getEffectiveUser()`) là **root đặc biệt**: luôn toàn quyền, không nằm trong
   sheet, không hiện trong danh sách Quản trị viên, không ai thêm/sửa/xoá được.
4. OTP sống 10 phút, cooldown 60 giây/email, sai 5 lần phải xin mã mới.
5. Server tự `requireRole_` ở MỌI hàm — ẩn mục trên UI không phải bảo mật.

## II. Phân quyền

`ROLE_RANK = { editor: 1, admin: 2, root: 3 }`

| Quyền | root (kể cả chủ script) | admin | editor |
|---|---|---|---|
| Blog — viết / sửa / xoá | ✅ | ✅ | ✅ |
| Tour — thêm / sửa / xoá | ✅ | ✅ | — |
| Giao diện website (chữ, ảnh, footer) | ✅ | ✅ | — |
| Liên hệ — xem / đánh dấu đã xử lý / xoá | ✅ | ✅ | — |
| Quản trị viên — xem / thêm / đổi vai trò / xoá | mọi vai trò (root/admin/editor) | — | — |

Không ai tự đổi vai trò / xoá chính mình; không ai đụng được chủ script.

## III. Giao diện website (soạn trực quan)

- Trang sửa được (`PAGES` trong `gas/Code.js`): Trang chủ, About us, Our team, Testimonials, Photos,
  Contact us, Our bicycle, Bike hire, Family cycling, Hoi An e-bike, 4 trang Tour options.
  Trang trùng nội dung được ghi CÙNG LÚC (cùng số mốc): `/` ↔ `/home/`, `/about-us/` ↔
  `/tin-30/about-us/`, `/contact-us/` ↔ `/tin-34/contact-us/` (trường `files` của PAGES).
- KHÔNG sửa trực quan: trang tour (`/tour-xem-*`) và blog — sửa qua mục Tour / Blog.
- Iframe nạp trang thật `SITE_BASE_URL + url + ?cms=1`. Trang có đoạn `<script>` nhỏ trước
  `</body>`: chỉ khi nằm trong iframe + có `?cms=1` mới nạp `/assets/js/cms-edit.js`.
- Mốc do `scripts/cms_tag.py` gắn (chạy lại an toàn, số cũ giữ nguyên):
  - Trong `<main>`: `data-cms-t="N"` chữ thuần · `data-cms-h="N"` chữ có định dạng nội tuyến ·
    `data-cms-img="N"` ảnh.
  - Trong `<footer>`: `data-cms-g="fN"` — chữ dùng chung, **lưu vào MỌI file .html có footer**
    (danh sách lấy từ cây git lúc Lưu, gồm cả trang tour/blog do CMS sinh).
  - Ảnh album Photos nằm trong `<button class="album__item" data-full>` vẫn được gắn mốc.
  - KHÔNG gắn: thẻ tour `<article class="tour">` (do mục Tour quản lý, chép ở nhiều trang), form,
    nút, link ra ngoài/tel/mailto/WhatsApp, svg, phần aria-hidden, lightbox.
  - **Thêm trang tĩnh mới → thêm vào PAGES của cms_tag.py + Code.js rồi chạy
    `python3 scripts/cms_tag.py`.**
  Đường dẫn tour cũ (vd `hoi-an-countryside--island-discovery`) giữ nguyên — server luôn dùng slug cũ.
- Thanh B / I / U / Xoá định dạng; ô `data-cms-t` được in đậm thì `saveContent` đổi thành `data-cms-h`.
  HTML gửi lên được lọc (`sanitizeInline_`).
- Đổi ảnh: nén trình duyệt (≤ 2000px, WebP 0.82, không hỗ trợ thì JPEG 0.85), lưu
  `html/assets/img/cms/<page>-<N>-<yyyyMMdd-HHmmss>.<ext>`; ảnh album Photos (nút có `data-full`)
  đổi luôn `data-full`. Ảnh cũ không bị xoá.

## IV. Tour

- 1 tour = trang `/tour-xem-<id>/<slug>/` + **thẻ tour** (`<article class="tour">`) ở trang chủ
  (`/` và `/home/`, khối `#tourGrid`) và ở mọi trang khác đang chép thẻ đó (tour-options, family
  cycling…) + 1 dòng `<option value="<id>">` trong ô "Tour" của form liên hệ (2 file contact) +
  1 mục sitemap + 1 dòng llms.txt (mục `## Tours`).
- Danh sách tour trong CMS = thẻ trong `#tourGrid` của `html/index.html` (thứ tự trên trang chủ).
- Ô nhập: **Tên tour** · **Đường dẫn** (slug, tự sinh, bất biến sau lần Lưu đầu; `id` = id lớn nhất
  + 1, bất biến) · **Thời lượng** (chữ hiển thị, vd "1/2 day") · **Nhóm lọc** (`half` | `1` | `multi`
  — nút lọc 1/2 Day / 1 Day / Multi-Day trang chủ) · **Điểm đến** (`data-dest`, chọn từ danh sách
  có sẵn hoặc gõ mới) · **Giá** (chữ, vd "From 36 USD/person") · **Mô tả ngắn** (thẻ tour + đoạn
  mở đầu trang tour) · **Tiêu đề SEO** (`<title>` = "<Tiêu đề SEO> | Buffalo's Adventures"; trống =
  tên tour — giữ được tiêu đề SEO đã tối ưu của 12 tour cũ) · **Mô tả SEO** (meta description; trống = lấy mô tả ngắn, cắt 158 ký tự) ·
  **Ảnh đại diện** (bắt buộc với tour mới; dùng cho thẻ + ảnh đầu trang + og:image) ·
  **Ảnh Brief Itinerary** (tuỳ chọn) · **Lịch trình** (TinyMCE, nằm trong khối thu gọn) ·
  **Thông tin tour** (TinyMCE: Availability, What's included, What to bring, giá…).
- Bố cục trang tour (chốt 20/12/2026, theo kiểu trang Biker/dinhnguyenbiker): đoạn mở đầu
  `<p class="prose__lead">` = Mô tả ngắn → khối `<!-- BRIEF:BEGIN -->` gồm ảnh `.brief__img` + `<details
  class="brief__more">` "Brief Itinerary" (đóng sẵn, bấm "+" mới mở; lịch trình nằm giữa
  `<!-- ITIN:BEGIN/END -->`) `<!-- BRIEF:END -->` → phần Thông tin tour. Khung này sinh bởi
  `briefHtml_`/`tourMainHtml_` trong Code.js và khớp `scripts/tour_brief.py` (script đã chạy 1 lần để
  chuyển 12 tour cũ; ảnh brief ban đầu lấy từ ảnh có sẵn trên site, đổi trong CMS).
- Trong ô Lịch trình, "Tiêu đề ngày" = `<h2 class="prose__day">`; trong ô Thông tin, "Tiêu đề mục" =
  `<h2 class="prose__h">`.
- Nội dung TinyMCE: danh sách gạch đầu dòng tự có class `ticks`. **CÓ chèn ảnh trong nội dung** (nút "Chèn ảnh", bọc
  `<figure>` + `<figcaption>`; alt = caption, trống thì = tên tour).
- Tự sinh, không có ô nhập: khối SEO (canonical,
  OG, JSON-LD TouristTrip — giá lấy số đầu tiên đứng trước "USD"), breadcrumb, nút "Book This Trip"
  `/contact-us/?tour=<id>`.
- Tour mới: thêm thẻ vào CUỐI `#tourGrid` trang chủ (không tự thêm vào các trang tour-options).
- Trang tour mới chép khung (head/header/footer) từ trang tour đầu tiên trong `#tourGrid`.
- **Xoá**: xoá trang, bỏ thẻ ở MỌI trang, bỏ option form liên hệ, sitemap, llms.txt. Không xoá ảnh.
  Bắt buộc xác nhận. Không xoá được tour cuối cùng.

## V. Blog

- Trang danh sách `/blog/` (`html/blog/index.html`, thẻ nằm giữa `<!-- BLOG:LIST:BEGIN -->` và
  `<!-- BLOG:LIST:END -->`, mới nhất trước) + mỗi bài `/blog/<slug>/`. Menu "Blog" ở header + footer.
- Danh sách bài trong CMS = thẻ `<article class="tour post" data-slug data-date>` trên `/blog/`.
- Ô nhập: **Tiêu đề** · **Đường dẫn** (slug tự sinh, bất biến sau lần Lưu đầu, không trùng) ·
  **Mô tả** (meta description + thẻ bài) · **Ảnh đại diện** (bắt buộc với bài mới) · **Nội dung**
  (TinyMCE: đoạn văn, H2/H3, đậm/nghiêng/gạch chân, danh sách, link, bảng, mã HTML; **CÓ chèn ảnh**
  — như mục IV).
- Tự sinh: ngày đăng (`data-date`, lần Lưu đầu, giữ nguyên), `<title>`, khối SEO (JSON-LD
  BlogPosting), sitemap.
- **Xoá**: xoá trang bài + thẻ ở `/blog/` + sitemap. Không xoá ảnh. Bắt buộc xác nhận.

## V-b. Form liên hệ (chốt 20/12/2026)

- Form `#contactForm` ở `/contact-us/` (+ bản trùng `/tin-34/contact-us/`). `html/assets/js/main.js` gửi
  `fetch(CMS_URL, POST, body = JSON chuỗi)` — Content-Type text/plain, né CORS preflight. `CMS_URL` trong
  main.js = URL `/exec` của web app này.
- Dữ liệu gửi: `name`, `email` (bắt buộc), `type`, `tour` (gửi CHỮ hiển thị của lựa chọn, không gửi id),
  `date`, `people`, `message`, `page`.
- `doPost` lưu 1 dòng vào sheet `Leads` (LockService) rồi gửi mail (MailApp) tới Script Property
  `EMAIL_NOTIFY` (1 hoặc nhiều email, cách nhau dấu phẩy), replyTo = email khách. Chưa có EMAIL_NOTIFY
  thì vẫn lưu, không gửi mail; mail lỗi cũng không làm hỏng việc lưu. Dùng chung quota MailApp
  (~100/ngày) với mã đăng nhập.
- KHÔNG có chống spam (chủ dự án chốt: không cần honeypot / giới hạn tần suất).
- Khách thấy thông báo xanh khi gửi được; lỗi thì thông báo đỏ kèm WhatsApp.
- CMS mục **Liên hệ**: lọc Chưa xử lý / Đã xử lý / Tất cả, tìm kiếm, nút Đã xử lý / Mở lại, Xoá
  (có xác nhận). Mới nhất lên đầu.

## VI. Ảnh (Tour + Blog)

- Nén trình duyệt: cạnh dài ≤ 1600px, JPEG 0.85. Ảnh CHƯA tải lên lúc chọn — nằm tạm trong form
  (data URL) và được gửi kèm lúc **Lưu** → cùng 1 commit với trang (không có ảnh mồ côi khi huỷ).
- Đường dẫn: `html/assets/img/cms/tours/<id>/cover-<ts>.jpg`, `brief-<ts>.jpg`, `.../content-<ts>-<n>.jpg`;
  `html/assets/img/cms/blog/<slug>/...` tương tự. Trong HTML lưu dạng tuyệt đối `/assets/...`.
- Trong TinyMCE, ảnh `/...` hiển thị qua `raw.githubusercontent.com/<owner>/<repo>/<branch>/html/...`
  (editor chạy ở origin Google), đổi ngược về `/...` lúc Lưu.
- Ảnh cũ KHÔNG bị xoá khỏi repo (ảnh tour cũ dùng URL ngoài, ảnh có thể dùng lại).

## VII. UX chung

- Sidebar (Giao diện website · Tour · Blog · Liên hệ · Quản trị viên · Xem website · Đăng xuất); mục không
  thuộc quyền bị ẩn. < 760px sidebar lên trên.
- Modal xác nhận (Huỷ/Đồng ý) + modal thông báo (Đóng), không alert()/confirm() native.
- Mọi nút async: disable + spinner, tự phục hồi khi lỗi. Mở tour/bài để sửa: loading giữa màn hình
  tới khi nội dung đã vào editor.
- Sau Lưu/Xoá: danh sách tự cập nhật, thông báo "Cần khoảng 1–2 phút để website cập nhật".
- Chưa lưu mà đổi trang / đóng tab → hỏi xác nhận.
- Không boot-cache localStorage (chỉ token + email) → không dính gotcha #23. Bản deploy mới được
  nhận ra qua `CLIENT_BUILD` (hash js + app) → tab đang mở tự tải lại.
- TinyMCE 6.8.5 TỰ HOST ở `html/vendor/tinymce/` (nạp từ `https://buffalosadventures.com/vendor/...`),
  khởi tạo khi mở form lần đầu (không init lúc tab đang ẩn).

## VIII. Lưu trữ

- Spreadsheet `Buffalo's Adventures — CMS Data` (tự tạo lần đầu, id ở `SPREADSHEET_ID`):
  sheet `Admins`: cột `email | role | added_by | added_at`, role ∈ `root|admin|editor`.
  sheet `Leads`: cột `id | created_at | name | email | tour | type | date | people | message | page | done | handled_by`.
- GitHub: `html/**/*.html`, `html/sitemap.xml`, `html/llms.txt`, `html/assets/img/cms/**`.
- Độ trễ từ lúc Lưu tới lúc thấy trên site: ~1–2 phút.

## IX. Bug đã gặp ở dự án này

(chưa có)

## X. Script Properties (tên CỐ ĐỊNH)

| Key | Bắt buộc | Giá trị |
|---|---|---|
| `GITHUB_TOKEN` | ✅ | PAT ghi được repo `tranquanghuy-rightsvn/buffalosadventure` (fine-grained: Contents read & write) |
| `GITHUB_OWNER` / `GITHUB_REPO` / `GITHUB_BRANCH` | — | mặc định `tranquanghuy-rightsvn` / `buffalosadventure` / `master` |
| `SITE_BASE_URL` | — | mặc định `https://buffalosadventures.com` |
| `EMAIL_NOTIFY` | nên có | email nhận báo khi khách gửi form liên hệ (nhiều email: cách nhau dấu phẩy) |
| `SPREADSHEET_ID` | tự sinh | |

## XI. Cài đặt / deploy

1. `cd gas && npx @google/clasp@3 push -f && npx @google/clasp@3 deploy -i AKfycbyjkfSDF1VQ8rk2_synO0laQpGM7hGcyMr7555AwQozAFTLrUTD49VvG1RdkI6PsdQ5 -d "<mô tả>"`
   (giữ nguyên URL `/exec`).
2. Lần đầu: chủ script mở trình soạn thảo Apps Script → chọn hàm `setup` → Run → cấp quyền; xem log.
3. Project Settings → Script Properties → thêm `GITHUB_TOKEN`.
4. Kiểm tra client trước khi push: `node scripts/check_gas_client.mjs` (hook trong
   `.claude/settings.json` tự chạy khi sửa `gas/*.html`).
5. Trang quản trị: `https://buffalosadventures.com/admin/` (nhúng iframe, nút mở tab riêng nếu 12
   giây không tải được). Có `noindex` (meta + `_headers`), cố ý KHÔNG khai trong `robots.txt`.
6. `scripts/seo.py` chạy lại được (bỏ qua `admin/`, `vendor/`), nhưng sẽ ghi đè khối SEO mà CMS
   sinh cho tour/blog bằng bản tự suy — chỉ chạy khi thật cần.
