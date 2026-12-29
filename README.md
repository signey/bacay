# Ba Cây

Game 3 cây online cho nhóm bạn: mỗi người một máy, có nhà cái. Chạy trên GitHub Pages và dùng Firebase Realtime Database gói Spark (miễn phí), chung project `tlmb-a1a4a` với Tiến Lên.

## File

| File | Việc |
|---|---|
| `index.html` | Toàn bộ giao diện + kết nối Firebase + chế độ mô phỏng |
| `engine.mjs` | Luật chơi và máy trạng thái phòng (không phụ thuộc trình duyệt) |
| `room-core.mjs` | Transaction, nén dữ liệu, online/offline (cùng cách làm với Tiến Lên) |
| `stats.html`, `stats-core.mjs` | Trang Thống kê (không có đường vào từ trong game) và phần tính số liệu |
| `firebase-rules-bacay.json` | Khối Rules của nhánh `bacay` để dán vào Firebase |
| `firebase-config.js` | Cấu hình web app Firebase (giống Tiến Lên) |
| `test/engine.test.mjs` | Test luật: `node test/engine.test.mjs` |
| `test/shots.py` | Chụp màn hình cả luồng chơi bằng Playwright (khung 390×844) |
| `test/chat.py` | Kiểm tra chat: bong bóng, tin dài, chưa đọc, khung chat không mất chữ đang gõ |
| `test/session.py` | Kiểm tra Phiên mới / Mời vào phòng |
| `test/smooth.py` | Đo độ mượt: bấm nút / người khác thao tác không được thay khối lớn hay chạy lại hiệu ứng |
| `test/partial.py` | Điểm cộng dồn khi lật một phần bài |
| `test/squeeze.py` | Nặn ngay trên lá ở tay: chạm 1 lần không lật, chạm 2 lần lật, nhấc góc rồi thả (rơi về), kéo sâu (lật hẳn), kéo lá đã nặn lên chiếu, hết giờ giữa lúc nặn |
| `test/layout.py` | Đo bố cục: bàn, chiếu, khối dưới và từng ô người chơi không đổi cỡ qua các giai đoạn (3 cỡ máy, 4 và 7 người, có lời gạ kèo đang chờ) |
| `test/steal.mjs` | Mô phỏng các ván nhiều nhà 10 đỏ: tiền và người cướp cái |
| `test/stats.test.mjs` | Số liệu trang Thống kê (gộp ván cũ + biên bản, tổng tiền khớp sổ phòng) |
| `test/fbmock/` | Firebase giả: game ghi biên bản, trang Thống kê đọc lại |

## Đưa lên

1. Tạo repo `signey/bacay`, đẩy toàn bộ thư mục này lên nhánh `main`.
2. Settings → Pages → Deploy from branch → `main` / `(root)`.
3. Firebase Console → Realtime Database → Rules: trong Rules đang chạy, **thay riêng khối `"bacay": { … }`** bằng nội dung trong
   `firebase-rules-bacay.json` (giữ nguyên mọi phần khác của Tiến Lên), rồi bấm **Publish**.
   Rules đầy đủ không lưu trong repo này vì phần Tiến Lên thay đổi thường xuyên.

4. Authentication → Settings → Authorized domains: `signey.github.io` đã có từ Tiến Lên, không cần thêm.

## Dùng

- Mở `https://signey.github.io/bacay/` → nhập tên → Sẵn sàng.
- Phòng khác: `?room=ten-phong`. Thử nhiều người trên một máy: mỗi tab thêm `?p=1`, `?p=2`…
- Chơi thử không cần mạng: `?sim` (người khác là máy tự chơi; thanh trên cùng để đổi góc nhìn, thêm người).

## Phòng và phiên

- Link có `?room=…` là vào phòng đó; không có thì vào phòng mặc định `bacay-nha` (ai đọc code cũng biết tên này).
- Menu ⋯ → **Mời vào phòng**: mở khung chia sẻ của điện thoại (Zalo, Messenger…) hoặc chép link.
- Menu ⋯ → **Phiên mới**: tạo phòng `bacay-YYYYMMDD-xxxx` với bảng tiền riêng rồi chuyển sang. Phòng cũ giữ nguyên. Khoá lúc đang đặt cược / lật bài.

## Lịch sử & thống kê

- Mỗi ván, lúc hạ bài xong, game ghi một biên bản vào `bacay/games/{phòng}/{số ván}`: ai làm cái, mức cược, bài 3 lá, tiền cược, kèo phụ,
  tiền thắng thua, ai cướp cái. Ghi một lần, không sửa hay xoá được, không giới hạn số ván. Máy chơi không đọc nhánh này.
- Trang `stats.html` (không có đường vào từ trong game) dùng chung mã truy cập với trang Thống kê Tiến Lên:
  `https://signey.github.io/bacay/stats.html#k=<mã>`. Đã mở trang Thống kê Tiến Lên trên máy đó thì không cần `#k=`.
- Ván cũ trước bản 20261228a: trang đọc 60 ván gần nhất còn trong mỗi phòng (chỉ có cái và tiền, không có bài).
- Xem thử bằng dữ liệu giả: `stats.html?demo`.

## Chat

Giống Tiến Lên: nút chat trên thanh đầu (có số tin chưa đọc), 6 câu nói nhanh, gõ tin tối đa 120 ký tự, bong bóng hiện trên ô người gửi
khoảng 3 giây, tin chỉ có một emoji thì hiện to. Trong khung chat có dòng trạng thái ván: tới lúc mình phải cược / lật bài / chốt mức
thì sáng đỏ kèm nút "Về bàn". Lưu ở `bacay/chats/{phòng}`, tải 50 tin gần nhất khi vào phòng. Đổi câu nói nhanh: sửa `PHRASES` trong `index.html`.

## Luật (chế độ có cái)

- Bộ 36 lá A–9, A = 1. Điểm = hàng đơn vị của tổng, 0 tính là 10.
- Liêng x4 (3 lá liên tiếp đồng chất, A23…789, không vòng) > Sáp x3 (3 lá cùng số) > 10 đỏ x2 (10 điểm có lá Rô/Cơ) > thường x1. Bài đặc biệt luôn thắng bài điểm.
- Cùng loại: so điểm, rồi so lá chất cao nhất (Rô > Cơ > Tép > Bích; cùng chất thì A mạnh nhất, 2 yếu nhất). Không có hoà.
- Hệ số tính cả hai chiều theo bài người thắng.
- Cái chốt mức cược tối thiểu/tối đa đầu mỗi đợt (30 giây, quá giờ giữ mức cũ).
- Mỗi ván 15 giây chuẩn bị: đặt cược (chưa chọn = mức tối thiểu) và gạ kèo riêng (chỉ so điểm thuần, hoà điểm so chất).
- Chia úp cả làng; tự lật từng lá hoặc lật hết (điểm tự cộng tới lá đang thấy, cả của mình lẫn người khác); kéo lá lên chiếu cho cả làng xem; hết 10 giây hạ cả làng.
- Ai được 10 đỏ thì ván sau cướp cái. Nhiều nhà 10 đỏ (kể cả cái) thì 10 đỏ mạnh nhất làm cái; cái có 10 đỏ mạnh nhất mới giữ được cái.
- Ván đầu mỗi phiên bốc ngẫu nhiên cái. Cái rời bàn → bốc người khác. Còn dưới 2 người → về phòng chờ, giữ bảng tiền.

## Mỗi lần sửa

Tăng `APP_V` trong `engine.mjs` và chuỗi `?v=` trong `index.html` + `room-core.mjs` cùng một giá trị. Máy chạy bản cũ sẽ không ghi được vào phòng và tự tải lại.
