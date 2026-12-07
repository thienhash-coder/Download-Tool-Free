# Bot Telegram tải tool miễn phí

Bot này chỉ để tải các tool miễn phí của Thiên. Bot không cấp key bản quyền
(key kích hoạt lấy qua bot @key_TMPColab_bot) và không lưu dữ liệu người dùng.

## Bot làm gì

- `/start`: liệt kê tool, mỗi tool có mô tả, phiên bản mới nhất, nút tải
  bản cài đặt `.exe` và nút Hướng dẫn.
- `/help`: giải thích bot chỉ để tải tool.
- Link tải lấy động từ GitHub API public (`releases/latest`) nên mỗi lần
  ra bản mới bot tự trỏ đúng bản mới nhất; nếu GitHub không trả được thì
  dùng link cứng dự phòng trong `api/tools.py`.
- Chỉ giữ file `.exe` (bản cài đặt), không hiện bản `.zip`, để người dùng
  khỏi phân vân.

## Cấu trúc

- `api/webhook.py` — webhook Telegram chạy trên Vercel, chỉ dùng thư viện chuẩn Python.
- `api/tools.py` — danh sách tool (CHỈ SỬA Ở ĐÂY khi thêm tool mới).
- `pyproject.toml` — khai báo entrypoint `api.webhook:handler` cho Vercel.
- `requirements.txt` — để trống, để Vercel không dùng nhầm `requirements.txt` ở gốc repo.

## Cách deploy

1. Tạo bot mới qua @BotFather trên Telegram, giữ lại token (không dán token
   vào chat, không ghi token vào file hay commit lên git).
2. Tạo Vercel project mới trỏ vào repo này, Root Directory để mặc định
   (gốc repo).
3. Trong Vercel (Settings → Environment Variables), thêm:
   - `TELEGRAM_BOT_TOKEN` — token của bot vừa tạo.
   - `WEBHOOK_SECRET` (tùy chọn) — chuỗi bất kỳ bạn tự đặt.
4. Deploy xong, set webhook cho bot (thay `<TOKEN>`, `<domain-vercel>` và
   `<WEBHOOK_SECRET>` bằng giá trị thật):
   ```
   curl "https://api.telegram.org/bot<TOKEN>/setWebhook?url=https://<domain-vercel>/api/webhook&secret_token=<WEBHOOK_SECRET>"
   ```
   Không dùng `WEBHOOK_SECRET` thì bỏ phần `&secret_token=...`.
5. Mở bot lên, gõ `/start` để kiểm tra.

## Thêm tool mới

Chỉ cần thêm một mục vào danh sách `TOOLS` trong `api/tools.py` (tên, mô tả,
repo GitHub, link hướng dẫn, link dự phòng). Không cần sửa `webhook.py`.
